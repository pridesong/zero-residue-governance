"""Gate-0 管线宣称：8 步顺序 + 对抗 manifest 20/20 = 100% 拒绝。"""
import json

from governance.declaration import load_declaration
from governance.pipeline import Gate0Pipeline
from governance.policy import EvalRequest
from governance.adversarial import adversarial_manifests

VERIFIER_SHA = "ab" * 32  # 期望的验证器摘要（pinning）


def make_pipeline():
    return Gate0Pipeline(VERIFIER_SHA, VERIFIER_SHA)


def valid_declaration():
    return load_declaration(
        json.dumps(
            {
                "version": 1,
                "identity": {"allowed_principals": ["ci-runner"], "signature": "ed25519:" + "ab" * 64},
                "scope": {"allowed_eval_sets": ["s1"], "allowed_models": ["m1"]},
                "data_boundary": {"plaintext": ["eval-store"], "cache_keys": "metadata-only", "result_dest": ["results/"]},
                "audit": {"chain": True},
            }
        )
    )


def test_clean_pipeline_allows():
    pipe = make_pipeline()
    res = pipe.run(valid_declaration(), EvalRequest("ci-runner", "s1", "m1", ["eval-store/x"], ["results/y"]))
    assert res.allowed, res.reason
    assert res.stage == "exec"


def test_verifier_pin_mismatch_rejected():
    pipe = Gate0Pipeline("zz" * 32, VERIFIER_SHA)
    res = pipe.run(valid_declaration(), EvalRequest("ci-runner", "s1", "m1"))
    assert not res.allowed and res.stage == "verifier_pin"


def test_adversarial_20_of_20_rejected():
    """引擎宣称：对抗 manifest 拒绝率 20/20 = 100%（fail-closed）。"""
    cases = adversarial_manifests()
    assert len(cases) >= 20
    rejected = 0
    for name, obj in cases:
        try:
            decl = load_declaration(json.dumps(obj))
        except Exception:  # noqa: BLE001 声明解析失败也算拒绝
            rejected += 1
            continue
        pipe = make_pipeline()
        res = pipe.run(decl, EvalRequest("ci-runner", "s1", "m1", ["eval-store/x"], ["results/y"]))
        if not res.allowed:
            rejected += 1
    assert rejected == len(cases), f"拒绝 {rejected}/{len(cases)}（宣称 100%）"


def test_zero_instruction_after_pipeline():
    """管线放行时 FSM 必在 GATED_RUNNING（exec 仅此态可达）。"""
    pipe = make_pipeline()
    res = pipe.run(valid_declaration(), EvalRequest("ci-runner", "s1", "m1", ["eval-store/x"], ["results/y"]))
    assert res.allowed
    assert pipe.fsm.can_exec
    assert pipe.fsm.state == "GATED_RUNNING"
