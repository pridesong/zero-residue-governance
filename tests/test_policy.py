"""宣称 G2 运行时：策略评估——默认拒绝，违规拒绝。"""
from governance.declaration import load_declaration
from governance.policy import evaluate, EvalRequest

DECL = load_declaration(
    """{"version":1,"identity":{"allowed_principals":["ci-runner"]},
    "scope":{"allowed_eval_sets":["s1"],"allowed_models":["m1"]},
    "data_boundary":{"plaintext":["eval-store"],"cache_keys":"metadata-only","result_dest":["results/"]},
    "audit":{"chain":true}}"""
)


def test_authorized_allowed():
    req = EvalRequest("ci-runner", "s1", "m1", ["eval-store/x"], ["results/y"])
    assert evaluate(DECL, req).allowed


def test_unauthorized_principal_rejected():
    req = EvalRequest("hacker", "s1", "m1")
    d = evaluate(DECL, req)
    assert not d.allowed and any("身份" in r or "identity" in r for r in d.reasons)


def test_out_of_scope_rejected():
    req = EvalRequest("ci-runner", "s2", "m1")  # eval_set 不在范围
    assert not evaluate(DECL, req).allowed


def test_unregistered_model_rejected():
    req = EvalRequest("ci-runner", "s1", "m-unknown")
    assert not evaluate(DECL, req).allowed


def test_plaintext_escape_rejected():
    """数据边界：明文路径越界 → 拒绝。"""
    req = EvalRequest("ci-runner", "s1", "m1", ["/etc/passwd"])
    assert not evaluate(DECL, req).allowed


def test_result_escape_rejected():
    req = EvalRequest("ci-runner", "s1", "m1", result_paths=["/tmp/leak"])
    assert not evaluate(DECL, req).allowed


def test_default_deny():
    """G3：默认拒绝（最小权限）。"""
    req = EvalRequest("", "", "")
    assert not evaluate(DECL, req).allowed
