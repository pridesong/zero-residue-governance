"""宣称 G5：家族配套声明可被校验器接受（end-to-end gate）。"""
from governance.gate import GovernanceGate, EXIT_GOVERNANCE_DENIED
from governance.policy import EvalRequest


def test_harness_declaration_accepted():
    gate = GovernanceGate.from_file("examples/harness.governance.json")
    ok, v = __import__("governance.schema", fromlist=["schema_ok"]).schema_ok(gate.declaration)
    assert ok, v
    res = gate.start(EvalRequest("ci-runner", "internal-v1", "deepseek-v3.2", ["eval-store/t"], ["results/"]))
    assert res.allowed and res.exit_code == 0


def test_cost_declaration_accepted():
    gate = GovernanceGate.from_file("examples/cost.governance.json")
    res = gate.start(EvalRequest("ci-runner", "internal-v1", "deepseek-v4-flash", ["eval-store/t"], ["store/x", "results/y"]))
    assert res.allowed


def test_harness_declaration_denies_unauthorized():
    gate = GovernanceGate.from_file("examples/harness.governance.json")
    res = gate.start(EvalRequest("anon", "internal-v1", "deepseek-v3.2"))
    assert not res.allowed
    assert res.exit_code == EXIT_GOVERNANCE_DENIED


def test_governance_denied_exit_code():
    gate = GovernanceGate.from_file("examples/harness.governance.json")
    res = gate.start(EvalRequest("ci-runner", "secret-bench", "deepseek-v3.2"))  # 评测集不在范围
    assert res.exit_code == EXIT_GOVERNANCE_DENIED == 47
