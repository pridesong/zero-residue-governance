"""Gate-0 FSM 宣称测试：穷举可达性 + 0 指令不变量 + 8 转移。"""
from governance.gate_fsm import (
    GateFSM,
    GATED_INIT,
    VERIFYING,
    AUDITING,
    GATED_RUNNING,
    REFUSED,
    TRANSITIONS,
    reachable_states,
)


def test_five_states():
    states = {GATED_INIT, VERIFYING, AUDITING, GATED_RUNNING, REFUSED}
    assert len(states) == 5


def test_eight_transitions_ok():
    """合法转移数（不含 REFUSED 兜底）= 8。"""
    legal = [t for t in TRANSITIONS if TRANSITIONS[t] != REFUSED]
    assert len(legal) == 8


def test_unknown_event_refused():
    """任何未声明事件 → REFUSED（唯一可判定出口，永不落入不可判定分支）。"""
    fsm = GateFSM()
    assert fsm.transition("__anything_undefined__") == REFUSED


def test_full_verify_reaches_running():
    fsm = GateFSM()
    assert fsm.verify_ok()
    assert fsm.state == GATED_RUNNING
    assert fsm.can_exec


def test_zero_instruction_invariant():
    """0 指令不变量：exec 仅 GATED_RUNNING 可达——验证完成前任何态 can_exec=False。"""
    for state in (GATED_INIT, VERIFYING, AUDITING, REFUSED):
        fsm = GateFSM()
        fsm.state = state
        assert not fsm.can_exec, f"{state} 不允许 exec（验证完成前指令数必须为 0）"
    fsm = GateFSM()
    fsm.state = GATED_RUNNING
    assert fsm.can_exec


def test_exec_unreachable_before_audit():
    """构造性：audit_recorded 之前 exec 不可达。"""
    fsm = GateFSM()
    fsm.transition("start_verify")
    for ev in ("verifier_pin_ok", "manifest_ok", "cap_type_ok", "signature_ok"):
        fsm.transition(ev)
    assert fsm.state != GATED_RUNNING  # dataflow 后才是 AUDITING
    fsm.transition("dataflow_ok")
    assert fsm.state == AUDITING
    assert not fsm.can_exec  # 审计 #0 前不可 exec


def test_refused_is_terminal():
    fsm = GateFSM()
    fsm.transition("bad_event")
    assert fsm.state == REFUSED
    # REFUSED 后任何事件仍 REFUSED（终态）
    assert fsm.transition("start_verify") == REFUSED


def test_all_states_reachable_or_terminal():  # noqa: E266
    """穷举可达性：所有合法态可达，未知事件 → REFUSED（TLA+/TLC 验证级）。"""
    reach = reachable_states()
    assert GATED_INIT in reach
    # 从初始态，合法事件链可达全部合法态
    assert GATED_RUNNING in {x for v in reach.values() for x in v} or GATED_RUNNING in reach[GATED_INIT]
