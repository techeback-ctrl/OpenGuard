"""ASGI bootstrap; enrollment is enabled only with explicit lab configuration."""
from contextlib import closing

from server.device_channel import register_channel
from server.device_auth import DeviceAuth
from server.devices import Devices
from server.device_revocation import DeviceRevocation
from server.device_revocation_api import register_device_revocation
from server.device_api import register_devices, register_policy
from server.policy import Policies
from server.commands import Commands
from server.command_schema import COMMAND_MIGRATION
from server.command_api import register_command_api
from server.command_channel import register_command_channel
from server.event_schema import EVENT_MIGRATION
from server.events import Events
from server.event_api import register_events
from server.deletion import Deletions
from server.deletion_api import register_deletions
from server.reports import Reports
from server.retention_scheduler import retention_lifespan, server_retention
from server.enrollment import Enrollment, BINDING_MIGRATION
from server.auth_schema import ACCESS_MIGRATION
from server.schema import MIGRATIONS
from server.db import connect
from server.private_schema import migrate_private
from server.enrollment_api import register_enrollment
from server.privacy import create_private_app
from server.dashboard_ui import register_dashboard
from server.profile_ui import register_profiles
from server.profiles import Profiles
from server.parent_policy import ParentPolicies
from server.parent_policy_api import register_parent_policy
from server.nt6_admin import register_nt6_admin, valid_operator_token
from server.parent_auth_schema import PARENT_AUTH_MIGRATION
from server.lifecycle_schema import LIFECYCLE_MIGRATION
from server.requests import Requests
from server.request_api import register_requests
from server.request_ui import register_request_ui
from server.audit import AuditHistory
from server.audit_ui import register_audit
from shared.policy import valid_key


def create_app(device_lookup=None, *, db_path=None, enrollment_key=None, consent_cipher=None,
               policy_keys=None, policy_storage_key=None, command_storage_key=None,
               event_storage_key=None, event_domains=None, retention_interval=60, parent_auth_key=None,
               provision_policy_keys=False, nt6_operator_token=None):
    _validate_config(db_path, enrollment_key, policy_keys, policy_storage_key,
                     command_storage_key, event_storage_key, event_domains)
    if parent_auth_key is not None and (db_path is None or not isinstance(parent_auth_key,bytes)
            or len(parent_auth_key)!=32 or parent_auth_key in (enrollment_key,policy_storage_key,command_storage_key,event_storage_key)):
        raise ValueError("distinct explicit parent authentication key and database required")
    if type(provision_policy_keys) is not bool or (provision_policy_keys and policy_keys is None):
        raise ValueError("explicit policy provisioning configuration required")
    if nt6_operator_token is not None and (policy_keys is None or not valid_operator_token(nt6_operator_token)):
        raise ValueError("invalid NT6 operator configuration")
    commands = None
    app = create_private_app(docs_url=None, redoc_url=None, openapi_url=None,
                             lifespan=retention_lifespan)

    app.state.nt6_operator_token = nt6_operator_token

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    if db_path is not None:
        if device_lookup is not None:
            raise ValueError("external lookup cannot override database identity")
        device_lookup,commands = register_database(app,db_path,enrollment_key,consent_cipher,
            policy_keys,policy_storage_key,command_storage_key,event_storage_key,event_domains,retention_interval,parent_auth_key,
            provision_policy_keys)
    if commands is None:
        register_channel(app, device_lookup)
    else:
        register_command_channel(app, commands)
    return app


def register_database(app,db_path,enrollment_key,consent_cipher,policy_keys,policy_storage_key,
                      command_storage_key,event_storage_key,event_domains,retention_interval,parent_auth_key,
                      provision_policy_keys=False):
    enrollment = Enrollment(db_path, enrollment_key, consent_cipher)
    deletions = None
    if event_storage_key is not None:
        events = Events(db_path, event_storage_key, event_domains, consent=enrollment.has_consent)
        deletions = Deletions(events, enrollment)
        app.state.retention_scheduler = server_retention(events, retention_interval)
    with closing(connect(db_path)) as db:
        chain = MIGRATIONS + (ACCESS_MIGRATION,BINDING_MIGRATION,COMMAND_MIGRATION,EVENT_MIGRATION)
        if parent_auth_key is not None or event_storage_key is not None:
            chain+=(PARENT_AUTH_MIGRATION,)
        if event_storage_key is not None:
            chain+=(LIFECYCLE_MIGRATION,)
        migrate_private(db, chain, enrollment.fields, deletions.backfill if deletions else None)
    auth = DeviceAuth(db_path, consent=enrollment.has_consent)
    register_enrollment(app, enrollment, auth)
    fields = enrollment.fields if command_storage_key is not None else None
    register_devices(app, Devices(db_path, fields=fields, consent=enrollment.has_consent))
    register_dashboard(app,enrollment,reports_enabled=event_storage_key is not None,
                       policy_enabled=policy_keys is not None,commands_enabled=command_storage_key is not None,
                       auth_enabled=parent_auth_key is not None)
    if parent_auth_key is not None:
        from server.auth import ParentAuth
        from server.auth_ui import register_parent_auth
        app.state.parent_auth = ParentAuth(db_path,parent_auth_key)
        register_parent_auth(app,app.state.parent_auth,enrollment)
    commands = register_management(app,db_path,enrollment,policy_keys,policy_storage_key,
                                   command_storage_key,deletions,provision_policy_keys)
    if commands is not None and deletions is None:
        app.state.retention_scheduler = server_retention(commands, retention_interval)
    if parent_auth_key is not None and getattr(app.state, "audit_enabled", False):
        register_profiles(app, Profiles(enrollment, deletions.events))
        register_device_revocation(app, DeviceRevocation(enrollment, deletions.events))
    return auth.lookup,commands


def register_management(app,db_path,enrollment,policy_keys,policy_storage_key,
                        command_storage_key,deletions,provision_policy_keys=False):
    events,editor = None,None
    if deletions is not None:
        events = deletions.events
        register_events(app, events)
        register_deletions(app, deletions, Reports(events))
        from server.child_web import ChildWeb
        from server.child_web_ui import register_child_web
        app.state.child_web=ChildWeb(events,enrollment)
        register_child_web(app,app.state.child_web)
    if policy_keys is not None:
        policies = Policies(db_path, policy_keys, policy_storage_key, consent=enrollment.has_consent)
        register_policy(app,policies,provision_keys=provision_policy_keys)
        editor = ParentPolicies(policies,enrollment)
        register_parent_policy(app,editor)
        if app.state.nt6_operator_token is not None:
            register_nt6_admin(app,policies,app.state.nt6_operator_token)
    commands = None
    if command_storage_key is not None:
        commands = Commands(db_path, enrollment, command_storage_key)
        register_command_api(app, commands)
    if events is not None and editor is not None and commands is not None:
        requests = Requests(events,enrollment,commands,editor)
        app.state.child_requests_enabled = True
        register_requests(app,requests)
        register_request_ui(app,requests)
        register_audit(app,AuditHistory(events,policy_storage_key,command_storage_key,enrollment.fields))
        app.state.audit_enabled = True
    return commands


def _validate_config(db_path, enrollment_key, policy_keys, policy_storage_key,
                     command_storage_key, event_storage_key, event_domains):
    if (event_storage_key is None) != (event_domains is None) or (event_storage_key is not None and db_path is None):
        raise ValueError("complete event Lab configuration required")
    if event_storage_key is not None and event_storage_key in (enrollment_key, policy_storage_key, command_storage_key):
        raise ValueError("distinct event storage key required")
    if (policy_keys is None) != (policy_storage_key is None) or (db_path is None and policy_keys is not None):
        raise ValueError("complete database policy configuration required")
    if command_storage_key is not None and db_path is None:
        raise ValueError("database required for lab commands")
    if policy_keys is not None and not callable(policy_keys):
        raise ValueError("device key provider required")
    supplied = [key for key in (policy_storage_key, command_storage_key, event_storage_key)
                if key is not None]
    if (not all(valid_key(key) for key in supplied) or len(set(supplied)) != len(supplied)
            or enrollment_key in supplied):
        raise ValueError("distinct 256-bit storage keys required")
