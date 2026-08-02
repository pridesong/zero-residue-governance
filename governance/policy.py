"""策略评估（G2 运行时）：声明 vs 实际评测请求 → 允许/拒绝。

启动时以请求（principal, eval_set, model, data_paths）评估声明：
- 身份：principal ∈ allowed_principals
- 范围：eval_set ∈ allowed_eval_sets 且 model ∈ allowed_models
- 数据边界：明文路径 ∈ plaintext、结果路径 ∈ result_dest
- 任一违规 → 拒绝（fail-closed）
"""
from __future__ import annotations

from dataclasses import dataclass

from .declaration import GovernanceDeclaration
from .schema import validate_schema


@dataclass
class EvalRequest:
    principal: str
    eval_set: str
    model: str
    plaintext_paths: list[str] = None  # noqa: N815
    result_paths: list[str] = None  # noqa: N815

    def __post_init__(self):
        if self.plaintext_paths is None:
            self.plaintext_paths = []
        if self.result_paths is None:
            self.result_paths = []


@dataclass
class PolicyDecision:
    allowed: bool
    reasons: list[str] = None  # noqa: N815

    def __post_init__(self):
        if self.reasons is None:
            self.reasons = []


def evaluate(decl: GovernanceDeclaration, req: EvalRequest) -> PolicyDecision:
    """声明 vs 请求 → 决策。任何违规即拒绝（fail-closed，默认拒绝）。"""
    reasons: list[str] = []

    # schema 前置：声明本身无效 → 拒绝
    schema_v = validate_schema(decl)
    if schema_v:
        return PolicyDecision(False, [f"schema: {v.dimension}: {v.reason}" for v in schema_v])

    # 身份
    if req.principal not in decl.identity.get("allowed_principals", []):
        reasons.append(f"identity: principal '{req.principal}' 未授权")

    # 范围
    if req.eval_set not in decl.scope.get("allowed_eval_sets", []):
        reasons.append(f"scope: eval_set '{req.eval_set}' 不在允许范围")
    if req.model not in decl.scope.get("allowed_models", []):
        reasons.append(f"scope: model '{req.model}' 未登记")

    # 数据边界
    allowed_plain = decl.data_boundary.get("plaintext", [])
    for p in req.plaintext_paths:
        if not any(p.startswith(a) for a in allowed_plain):
            reasons.append(f"data_boundary: 明文路径 '{p}' 越界")
    allowed_result = decl.data_boundary.get("result_dest", [])
    for p in req.result_paths:
        if not any(p.startswith(a) for a in allowed_result):
            reasons.append(f"data_boundary: 结果路径 '{p}' 越界")

    # 审计
    if decl.audit.get("chain") is not True:
        reasons.append("audit: 审计链未启用")

    return PolicyDecision(len(reasons) == 0, reasons)
