"""宣称 G2：四维校验——任一维违规即拒绝。"""
from governance.declaration import load_declaration
from governance.schema import validate_schema

BASE = {
    "version": 1,
    "identity": {"allowed_principals": ["ci-runner"]},
    "scope": {"allowed_eval_sets": ["s1"], "allowed_models": ["m1"]},
    "data_boundary": {"plaintext": ["p"], "cache_keys": "metadata-only", "result_dest": ["r/"]},
    "audit": {"chain": True},
}


def decl(**overrides):
    d = {**BASE, **overrides}
    return load_declaration(__import__("json").dumps(d))


def test_valid_passes():
    assert validate_schema(decl()) == []


def test_identity_violation():
    v = validate_schema(decl(identity={}))
    assert any(x.dimension == "identity" for x in v)


def test_scope_violation():
    v = validate_schema(decl(scope={"allowed_eval_sets": []}))
    assert any(x.dimension == "scope" for x in v)


def test_data_boundary_zero_exposure():
    """缓存键必须 metadata-only（零暴露硬约束）。"""
    v = validate_schema(decl(data_boundary={**BASE["data_boundary"], "cache_keys": "content-addressed"}))
    assert any(x.dimension == "data_boundary" for x in v)


def test_audit_chain_required():
    v = validate_schema(decl(audit={"chain": False}))
    assert any(x.dimension == "audit" for x in v)
