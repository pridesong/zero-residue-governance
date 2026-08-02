"""fail-closed 启动门禁（G1/G3/G5）：环境缺治理声明 = 不可运行。

启动流程：
  1. 环境清单必须含治理声明（缺 → 拒绝，G1）
  2. 声明必须通过四维 schema 校验（G2）
  3. 审计链初始化（G4）
  4. 请求必须通过策略评估（默认拒绝，G3）
"""
from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass

from .declaration import load_declaration_file, GovernanceDeclaration, DeclarationError
from .schema import schema_ok
from .policy import evaluate, EvalRequest, PolicyDecision
from .audit import AuditChain

EXIT_GOVERNANCE_DENIED = 47  # 治理拒绝退出码（fail-closed）


@dataclass
class GateResult:
    allowed: bool
    reasons: list[str]
    chain: AuditChain | None = None
    exit_code: int = 0


class GovernanceGate:
    """环境启动门禁：加载声明 → 校验 → 初始化审计链 → 评估请求。"""

    def __init__(self, declaration: GovernanceDeclaration):
        self.declaration = declaration

    @classmethod
    def from_file(cls, path: str) -> "GovernanceGate":
        return cls(load_declaration_file(path))

    def start(self, request: EvalRequest) -> GateResult:
        """完整启动流程。任何一步失败 → 拒绝（exit 47）。"""
        # G2：schema 校验
        ok, violations = schema_ok(self.declaration)
        if not ok:
            return GateResult(False, [f"schema: {v.dimension}: {v.reason}" for v in violations], exit_code=EXIT_GOVERNANCE_DENIED)

        # G4：审计链初始化
        chain = AuditChain.init(self.declaration.to_json())

        # 策略评估（G3 默认拒绝）
        decision = evaluate(self.declaration, request)
        if not decision.allowed:
            return GateResult(False, decision.reasons, chain=chain, exit_code=EXIT_GOVERNANCE_DENIED)

        return GateResult(True, [], chain=chain, exit_code=0)


def assert_manifest_has_governance(manifest: dict) -> bool:
    """G1：环境清单必须含 governance 声明字段。"""
    return "governance" in manifest and manifest["governance"] is not None


def main(argv=None):  # CLI：python -m governance.gate <declaration.json>
    import sys

    if len(sys.argv) < 2:
        print("usage: python -m governance.gate <declaration.json>", file=sys.stderr)
        return 2
    try:
        gate = GovernanceGate.from_file(sys.argv[1])
    except DeclarationError as e:
        print(f"declaration error: {e}", file=sys.stderr)
        return EXIT_GOVERNANCE_DENIED
    # 无请求时只验证声明本身（schema + 链初始化）
    ok, v = schema_ok(gate.declaration)
    if not ok:
        for x in v:
            print(f"  ✗ {x.dimension}: {x.reason}", file=sys.stderr)
        return EXIT_GOVERNANCE_DENIED
    chain = AuditChain.init(gate.declaration.to_json())
    print(f"✓ 声明有效（schema 通过，审计链首 {chain.genesis[:12]}…）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
