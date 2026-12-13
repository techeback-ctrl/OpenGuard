"""T076/T083: actual Lab SQLite writers. OS identity, key store and peer are fixtures."""
import secrets
import sqlite3
import uuid
from contextlib import ExitStack, closing
from types import SimpleNamespace

import pytest

from agent.service import components, product
from shared.commands import TTL_US
from shared.policy import sign_policy
from shared.policy_crypto import open_json, seal_json
from test_policy_integrity import candidate
from test_privacy_inventory import ACTIVITY, FORBIDDEN, PRIVACY, cells, sqlite_columns

NOW = 1796880000000000
SCOPE = {"device_id": "429522ff-92c3-4004-bdf2-b6b0bf37c181", "child_id": "fixture-child"}
HEADING = "### Agent SQLite columns in the Lab\n"


def agent_map(document):
    section = document.partition(HEADING)[2].split("\n##", 1)[0]
    groups = {line.split(".")[1] for line in document.splitlines() if line.startswith("| `AGENT.L")}
    tables = {}
    for line in section.splitlines():
        if not line.startswith("| `"):
            continue
        path, table, links, columns, purpose, protection, lifecycle = cells(line)
        assert set(links.split(", ")) <= groups and all((purpose, protection, lifecycle)), table
        mapped = tables.setdefault(path, {})
        assert table not in mapped, table
        mapped[table] = {}
        for column in columns.split(", "):
            name, kind = column.strip("`").split()
            assert name not in mapped[table] and name.casefold() not in FORBIDDEN, name
            assert kind in {"INTEGER", "TEXT", "BLOB"}, name
            mapped[table][name] = kind
    assert tables, "missing physical Agent inventory"
    return tables


def check_files(root, document):
    expected = agent_map(document)
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*.db")}
    assert actual == set(expected), "unexpected database set"
    for path, columns in expected.items():
        with closing(sqlite3.connect((root/path).as_uri()+"?mode=ro", uri=True)) as db:
            assert db.execute("PRAGMA journal_mode").fetchone() == ("wal",)
            assert sqlite_columns(db) == columns, path


@pytest.fixture
def stores(tmp_path, synthetic_agent_storage):
    keys = synthetic_agent_storage
    response = {**SCOPE, "access_token": secrets.token_urlsafe(32),
                "refresh_token": secrets.token_urlsafe(32), "expires_in": 900}
    wire = SimpleNamespace(host="localhost", port=8443, pin="0"*64, cafile="fixture",
                           enrollment=lambda *_: response)
    core = product.ProductRuntime(tmp_path, wire, "ogk-report-inventory", ("fixture", 1),
                                  secrets.token_bytes(32), ("school.test",), initialize=True, synthetic=True)
    with ExitStack() as stack:
        vault = core.credentials.vault
        stack.enter_context(closing(vault._connect()))
        assert core.pair("ABCD2345", True)["paired"]
        runtime = components.build_agent(core.root, core.credentials.scope(), wire, core.credentials,
                                         core.pipe, core.identity, core.signing_key, core.domains)
        engine = runtime.quota.runtime.engine
        box = runtime.sync.sync.outbox
        for store in (engine.cache, engine.journal, box):
            db = stack.enter_context(closing(store._connect()))
            db.execute("SELECT count(*) FROM sqlite_schema").fetchone()
        yield SimpleNamespace(root=tmp_path, vault=vault, response=response, keys=keys,
                              engine=engine, box=box, signing=core.signing_key)


def populate(stores):
    engine, box = stores.engine, stores.box
    policy = candidate(device=SCOPE["device_id"], child=SCOPE["child_id"])
    policy["app_rules"] = [{"name": "inventory-canary.exe", "sha256": "b"*64, "action": "block"}]
    engine.cache.accept(sign_policy(policy, stores.signing))
    command = {"device_id": SCOPE["device_id"], "command_id": str(uuid.uuid4()), "kind": "lock",
               "issued_at": NOW, "expires_at": NOW+TTL_US}
    engine.journal.apply(command, NOW, eligible=True)
    box.reconcile({**SCOPE, "server_time_utc": NOW, "current_generation": 0, "deleted_through": None})
    event = {**SCOPE, "ts": NOW, "type": "domain_query", "subject": "school.test",
             "duration_sec": None, "policy_id": policy["policy_id"]}
    key = str(uuid.uuid4())
    box.enqueue(key, event, NOW)
    return box.prepare(), key


def test_real_agent_files_and_columns(stores):
    populate(stores)
    check_files(stores.root, PRIVACY.read_text(encoding="utf-8"))


@pytest.mark.parametrize("change", ["database", "extra", "column", "generated", "view"])
def test_agent_drift_is_detected(stores, change):
    doc = PRIVACY.read_text(encoding="utf-8")
    check_files(stores.root, doc)
    if change == "database":
        (stores.root/"unknown.db").touch()
    else:
        sql = {"extra": "CREATE TABLE extra(x INTEGER) STRICT",
               "column": "ALTER TABLE outbox_event ADD COLUMN full_url TEXT",
               "generated": "ALTER TABLE outbox_event ADD COLUMN title INTEGER AS (ts+1)",
               "view": "CREATE VIEW exposed AS SELECT ts FROM outbox_event"}
        with closing(stores.box._connect()) as db:
            db.execute(sql[change])
    with pytest.raises(AssertionError):
        check_files(stores.root, doc)


def test_no_plaintext_canaries_in_database_or_open_sidecars(stores):
    populate(stores)
    pending = save_pending(stores)
    assert set(stores.keys) == {"activity", "credential-vault", "quota-journal", "quota-policy"}
    markers = [stores.response[k].encode() for k in ("access_token", "refresh_token")]
    markers += [stores.vault.fingerprint.encode(), b"binding_status", b"inventory-canary.exe", b"school.test",
                stores.signing, *stores.keys.values()]
    markers += [pending["request_id"].encode(), pending["subject"].encode()]
    databases = list(stores.root.rglob("*.db"))
    assert len(databases) == 4
    for path in databases:
        for suffix in ("", "-wal", "-shm"):
            raw = path.with_name(path.name+suffix).read_bytes()
            if any(marker in raw for marker in markers):
                pytest.fail("sensitive canary in Agent SQLite files", pytrace=False)


def save_pending(stores):
    from agent.sync.request_source import ChildRequestSource
    from unittest.mock import Mock

    data = {"request_id": str(uuid.uuid4()), "kind": "mistaken_block",
            "subject_type": "app", "subject": "request-canary.exe"}
    credential = Mock(return_value="fixture")
    credential.current.return_value = True
    transport = Mock()
    transport.request.side_effect = TimeoutError("fixture")
    client = ChildRequestSource(transport, credential, stores.box, durable=True)
    assert client.submit(data)["status"] == "uncertain"
    transport.request.assert_called_once()
    return data


def test_request_cache_only_holds_creation_time_and_the_structured_original(stores):
    populate(stores)
    data = save_pending(stores)
    box = stores.box
    with closing(box._connect()) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (1,)
        (slot, sealed), = db.execute("SELECT * FROM pending_request").fetchall()
        created, original = open_json(sealed, box.key, box._aad("pending_request"))
        assert slot == 1 and type(created) is int and NOW <= created <= box.estimated_now()
        assert original == data
        with pytest.raises(ValueError):
            open_json(sealed, box.key, box._aad("batch"))


def test_nested_fields_and_batch_references(stores):
    batch, key = populate(stores)
    engine, box = stores.engine, stores.box
    with closing(stores.vault._connect()) as db:
        vault = stores.vault._state(db)
        assert set(vault) == {"fingerprint", "record", "binding_status"}
        assert vault["binding_status"] == "claimed"
        assert set(vault["record"]) == {"device_id", "child_id", "refresh_token"}
    assert set(engine.journal.state()) == {"day", "manual_locked", "bonus_sec", "last_time", "last_issued"}
    assert set(engine.store.snapshot()) == {"day", "used_sec", "floor_us", "paid_second",
                                            "grace_until", "last_remaining", "clock_anomaly"}
    assert set(engine.cache.current()) == {"app_rules", "domain_rules", "policy_id", "quota",
                                           "safety_constraints", "schedule", "scope", "version"}
    assert len(engine.journal.pending()) == 1
    with closing(box._connect()) as db:
        assert box._batch_meta(db) == [batch["idempotency_key"], 0, [key]]
        assert set(box._state(db)) == {*SCOPE, "server_time_utc", "current_generation", "deleted_through"}
        sealed, = db.execute("SELECT sealed FROM retention_floor").fetchone()
        assert type(open_json(sealed, box.key, box._aad("retention_floor"))) is int
    assert len(batch["events"]) == 1 and set(batch["events"][0]) == ACTIVITY


@pytest.mark.parametrize("case", ["bad_id", "duplicate", "empty", "bool", "stale", "extra", "invalid_ref"])
def test_reject_malformed_sealed_batch_before_upload(stores, case):
    batch, key = populate(stores)
    box = stores.box
    bid = batch["idempotency_key"]
    corrupt = {"bad_id": ["invalid", 0, [key]], "duplicate": [bid, 0, [key, key]],
               "empty": [bid, 0, []], "bool": [bid, False, [key]], "stale": [bid, 1, [key]],
               "extra": [bid, 0, [key], "extra"], "invalid_ref": [bid, 0, ["invalid"]]}
    with closing(box._connect()) as db:
        db.execute("UPDATE pending_batch SET sealed=?",
                   (seal_json(corrupt[case], box.key, box._aad("batch")),))
    with pytest.raises(ValueError, match="invalid persisted batch"):
        box.prepare()
    assert box.count() == 1


def test_vault_binds_entire_preconfigured_pin_pair_without_order_or_fallback(tmp_path, synthetic_agent_storage):
    from agent.storage.credential_vault import CredentialVault, PREFIX
    from shared.policy import canonical

    a, b, c = "a"*64, "b"*64, "c"*64
    root = tmp_path/"vault"
    def source(pin, host="localhost", port=8443):
        return SimpleNamespace(host=host, port=port, pin=pin)

    vault = CredentialVault(root, source((b, a)), initialize=True)
    value = {**SCOPE, "refresh_token":secrets.token_urlsafe(32)}
    vault.save(None, value)
    assert CredentialVault(root, source((a, b))).read() == value
    for wrong in (source(a), source(b), source((b, c)), source((a, c)),
                  source((a, b), port=8444), source((a, b), host="127.0.0.1")):
        with pytest.raises(ValueError):
            CredentialVault(root, wrong, initialize=True)
    assert vault.read() == value
    assert vault.aad == PREFIX + canonical(["localhost",8443,[a,b]])


def test_existing_single_pin_vault_is_not_silently_upgraded(tmp_path, synthetic_agent_storage):
    from agent.storage.credential_vault import CredentialVault, PREFIX
    from shared.policy import canonical

    old = SimpleNamespace(host="localhost", port=8443, pin="a"*64)
    root = tmp_path/"vault"
    vault = CredentialVault(root, old, initialize=True)
    assert vault.aad == PREFIX + canonical([old.host,old.port,old.pin])
    pair = SimpleNamespace(host=old.host, port=old.port, pin=(old.pin,"b"*64))
    with pytest.raises(ValueError):
        CredentialVault(root, pair)
    assert CredentialVault(root, old).fingerprint == vault.fingerprint
