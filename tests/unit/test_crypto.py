"""T016 / FR-040: field separation, scope binding and authenticated failure."""
import pytest


def test_age_is_bound_to_child_and_key():
    from server.crypto import PrivateFields
    fields = PrivateFields(b"k" * 32)
    age = fields.seal_band("child-a", "synthetic-band")
    assert fields.open_band("child-a", age) == "synthetic-band"
    assert fields.seal_band("child-a", "synthetic-band") != age
    for child, value in (("child-b", age), ("child-a", age[:-1]), ("child-a", "synthetic-band")):
        with pytest.raises(ValueError):
            fields.open_band(child, value)
    with pytest.raises(ValueError):
        PrivateFields(b"w" * 32).open_band("child-a", age)


@pytest.mark.parametrize("key", [None, b"", b"x" * 31, "a" * 32])
def test_missing_or_invalid_root_rejected(key):
    from server.crypto import PrivateFields
    with pytest.raises(ValueError):
        PrivateFields(key)


def test_issuer_is_bound_to_row_and_never_read_as_age():
    from server.crypto import PrivateFields
    fields = PrivateFields(b"x" * 32)
    scope = ("policy-row", "child-a", "device-a", 99)
    sealed = fields.seal_actor(*scope, "parent")
    assert fields.open_actor(*scope, sealed) == "parent"
    assert fields.seal_actor(*scope, "parent") != sealed
    for index, replacement in enumerate(("other", "child-b", None, 100)):
        changed = list(scope)
        changed[index] = replacement
        with pytest.raises(ValueError):
            fields.open_actor(*changed, sealed)
    for value in (b"", "parent", sealed[:-1] + bytes([sealed[-1] ^ 1])):
        with pytest.raises(ValueError):
            fields.open_actor(*scope, value)
    with pytest.raises(ValueError):
        fields.open_band("child-a", sealed)
    with pytest.raises(ValueError):
        PrivateFields(b"y" * 32).open_actor(*scope, sealed)


def test_receipt_proof_binds_scope_generation_and_actor():
    from server.crypto import PrivateFields
    fields = PrivateFields(b"x" * 32)
    data = (b"r" * 32, "child", 1, "issuer")
    proof = fields.receipt_actor(*data)
    assert len(proof) == 32 and fields.receipt_actor(*data) == proof
    for index, replacement in enumerate((b"s" * 32, "other", 2, "current")):
        changed = list(data)
        changed[index] = replacement
        assert fields.receipt_actor(*changed) != proof
