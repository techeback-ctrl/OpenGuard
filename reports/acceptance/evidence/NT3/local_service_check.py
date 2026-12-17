from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from uuid import uuid4
from server.db import connect
from server.enrollment import Enrollment,BINDING_MIGRATION
from server.schema import MIGRATIONS
from server.auth_schema import ACCESS_MIGRATION
from server.command_schema import COMMAND_MIGRATION
from server.event_schema import EVENT_MIGRATION
from server.parent_auth_schema import PARENT_AUTH_MIGRATION
from server.lifecycle_schema import LIFECYCLE_MIGRATION
from server.private_schema import migrate_private
from server.consent_crypto import ConsentCipher
from server.device_auth import digest,REFRESH_US
from server.events import Events
from server.deletion import Deletions
from server.policy import Policies
from server.parent_policy import ParentPolicies
from server.commands import Commands
from server.requests import Requests
from shared.events import EVENT_TYPES

def configure(root):
    path=Path(root)/'synthetic.db'
    enroll=Enrollment(path,b'k'*32,ConsentCipher(b'c'*32))
    events=Events(path,b'v'*32,('game.test','school.test'),consent=enroll.has_consent)
    chain=MIGRATIONS+(ACCESS_MIGRATION,BINDING_MIGRATION,COMMAND_MIGRATION,EVENT_MIGRATION,PARENT_AUTH_MIGRATION,LIFECYCLE_MIGRATION)
    with closing(connect(path)) as db:
        migrate_private(db,chain,enroll.fields,Deletions(events,enroll).backfill)
        for owner in ('p1','p2'):
            child=owner+'-child'
            db.execute('INSERT INTO parent VALUES (?,?,?,?,?)',(owner,digest(owner),'$argon2id$fixture','parent',None))
            db.execute('INSERT INTO child VALUES (?,?,?,?,?)',(child,owner,bytes(29),enroll.fields.seal_band(child,'lab'),'UTC'))
            db.execute('INSERT INTO session VALUES (?,?,NULL,?,NULL)',(digest(owner+'-session'),owner,enroll.clock()+REFRESH_US))
    device=enroll.enroll(enroll.issue('p1-session',enroll.csrf('p1-session'),'p1-child',True)['pairing_code'],'a'*64)
    with closing(connect(path)) as db:
        h=digest('child-session');db.execute('INSERT INTO session VALUES (?,NULL,?,?,NULL)',(h,device['child_id'],enroll.clock()+REFRESH_US));db.execute('INSERT INTO child_web_binding VALUES (?,?,?,?)',(h,device['device_id'],device['child_id'],'p1'))
    editor=ParentPolicies(Policies(path,lambda _:b'p'*32,b's'*32,consent=enroll.has_consent),enroll)
    requests=Requests(events,enroll,Commands(path,enroll,b'm'*32),editor)
    return path,enroll,device,editor,requests

with TemporaryDirectory() as temp:
    path,enroll,device,editor,requests=configure(temp)
    parent='p1-session';csrf=enroll.csrf(parent);token=device['access_token'];dev=device['device_id']
    draft={'expected_version':0,'quota':{'weekday_sec':1800,'weekend_sec':3600},'schedule':'1'*336,'app_rules':[],'domain_rules':[{'domain':'example.com.vn','include_subdomains':False,'action':'block'}]}
    assert editor.write(parent,csrf,dev,draft,'127.0.0.1')[0]==201
    row={'request_id':str(uuid4()),'device_id':dev,'kind':'mistaken_block','subject_type':'domain','subject':'example.com.vn'}
    assert requests.create(row,token=token,device_auth=True)[0]==200
    assert requests.decide(parent,csrf,row['request_id'],{'decision':'grant','expected_version':1},'127.0.0.1')[0]==200
    result=requests.list('device',token)[1]['requests'][0]
    assert result['effect']['status']=='published' and result['subject']=='example.com.vn'
    with closing(connect(path)) as db:
        assert b'example.com.vn' not in db.execute('SELECT safe_subject FROM child_request').fetchone()[0]
        assert db.execute("SELECT subject FROM activity_event WHERE type='override_granted'").fetchone()==(None,)
        assert len(EVENT_TYPES)==9
    print('PASS: explicit real registered domain, exact policy grant, encrypted subject, no ActivityEvent allowlist expansion')
    for val in ['https://example.com.vn/private','child.example.com.vn','com.vn','192.0.2.12']:
        assert requests.create({**row,'request_id':str(uuid4()),'subject':val},token=token,device_auth=True)[0]==400
    print('PASS: URLs, subdomains, suffix-only values and IP rejected')
    ids={row['request_id']}
    for n in range(102):
        extra={'request_id':str(uuid4()),'device_id':dev,'kind':'extra_time','subject_type':None,'subject':None}
        ids.add(extra['request_id']);assert requests.create(extra,token=token,device_auth=True)[0]==200
        assert requests.decide(parent,csrf,extra['request_id'],{'decision':'deny','expected_version':None},'127.0.0.1')[0]==200
    for role,credential in [('device',token),('parent',parent),('child','child-session')]:
        first=requests.list(role,credential,1)[1];second=requests.list(role,credential,2)[1]
        assert len(first['requests'])==100 and len(second['requests'])==3 and first['truncated'] and not second['truncated']
        assert set(r['request_id'] for r in first['requests']+second['requests'])==ids
        assert len({r['request_id'] for r in first['requests']+second['requests']})==103
    assert requests.list('parent','p2-session',2)[1]['requests']==[]
    assert requests.list('parent','unknown',2)[0]==403
    print('PASS: 103 real committed request/decision rows, 100+3 for device, child and parent; other owner sees none')
    print('Scope: local Python+SQLite functional service only. No HTTP/TLS, WSS, Windows native or Client result claimed.')
