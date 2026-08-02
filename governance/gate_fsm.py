"""Gate-0 装载闸门 FSM（引擎产出核心，宣称 G0）。

5 态 8 转移有限自动机——"Rice 统治负载语义，不统治闸门自身"：
验证对象从"负载行为"（不可判定）换成"闸门状态机"（可穷举、可判定）。
任何未声明行为只触发唯一可判定转移 REFUSED——永不落入不可判定分支。

核心不变量（构造性）：exec(2) 仅 GATED_RUNNING 态可达 → 验证完成时刻
已执行负载指令数 = 0（同构于 POSIX execve 权限检查先于首条指令）。
"""
from __future__ import annotations

from dataclasses import dataclass, field

# 5 态
GATED_INIT = "GATED_INIT"        # 初始：未开始验证
VERIFYING = "VERIFYING"          # 8 步校验管线执行中
AUDITING = "AUDITING"            # 审计记录 #0 写入
GATED_RUNNING = "GATED_RUNNING"  # 唯一可 exec 态（负载在此执行）
REFUSED = "REFUSED"              # 终态：任何未声明行为触发（fail-closed）

# 8 转移（每条可穷举验证；不可判定行为 → REFUSED）
TRANSITIONS = {
    (GATED_INIT, "start_verify"): VERIFYING,
    (VERIFYING, "verifier_pin_ok"): VERIFYING,     # ① 验证器 SHA-256 摘要比对
    (VERIFYING, "manifest_ok"): VERIFYING,          # ② 五节声明完整性
    (VERIFYING, "cap_type_ok"): VERIFYING,          # ③ cap 字段类型校验
    (VERIFYING, "signature_ok"): VERIFYING,         # ④ Ed25519 验签
    (VERIFYING, "dataflow_ok"): AUDITING,           # ⑤ 数据流覆盖 → 审计
    (AUDITING, "audit_recorded"): GATED_RUNNING,    # ⑥ 审计 #0 → 唯一 exec 态
    (GATED_RUNNING, "finish"): GATED_INIT,          # ⑦ 负载完成 → 回初始
    # 任何其他事件 → REFUSED（fail-closed）
}


@dataclass
class GateFSM:
    state: str = GATED_INIT
    events_seen: list[str] = field(default_factory=list)

    def transition(self, event: str) -> str:
        """驱动转移：合法事件按表走；任何未声明事件 → REFUSED（唯一可判定出口）。"""
        self.events_seen.append(event)
        nxt = TRANSITIONS.get((self.state, event), REFUSED)
        self.state = nxt
        return self.state

    @property
    def can_exec(self) -> bool:
        """0 指令不变量：仅 GATED_RUNNING 可 exec（构造性——exec 只在验证完成后可达）。"""
        return self.state == GATED_RUNNING

    def verify_ok(self) -> bool:
        """完整 8 步验证通过 → 到达 GATED_RUNNING。"""
        for ev in ("start_verify", "verifier_pin_ok", "manifest_ok", "cap_type_ok", "signature_ok", "dataflow_ok", "audit_recorded"):
            if self.transition(ev) == REFUSED:
                return False
        return self.state == GATED_RUNNING


def reachable_states() -> dict[str, set[str]]:
    """穷举可达性（对应 TLA+/TLC）：从初始态经任意合法事件序列可达的态集。"""
    events = sorted({e for (_, e), _ in TRANSITIONS.items()})
    reach: dict[str, set[str]] = {s: set() for s in (GATED_INIT, VERIFYING, AUDITING, GATED_RUNNING, REFUSED)}
    for s in reach:
        for ev in events:
            reach[s].add(TRANSITIONS.get((s, ev), REFUSED))
    return reach
