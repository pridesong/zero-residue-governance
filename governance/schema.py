"""四维声明 schema 校验（G2）：身份/范围/数据边界/审计——任一维违规即拒绝。"""
from __future__ import annotations

from dataclasses import dataclass, field

from .declaration import GovernanceDeclaration


@dataclass
class SchemaViolation:
    dimension: str
    reason: str


def validate_schema(decl: GovernanceDeclaration) -> list[SchemaViolation]:
    """返回违规列表（空 = 通过）。"""
    violations: list[SchemaViolation] = []

    # 身份：allowed_principals 必须是非空字符串列表
    idy = decl.identity
    principals = idy.get("allowed_principals", [])
    if not isinstance(principals, list) or not principals:
        violations.append(SchemaViolation("identity", "allowed_principals 必须是非空列表（最小权限：空身份 = 无人可评测）"))
    elif not all(isinstance(p, str) and p for p in principals):
        violations.append(SchemaViolation("identity", "allowed_principals 必须是字符串列表"))

    # 范围：allowed_eval_sets / allowed_models 必须是非空列表
    scope = decl.scope
    for key in ("allowed_eval_sets", "allowed_models"):
        v = scope.get(key, [])
        if not isinstance(v, list) or not v:
            violations.append(SchemaViolation("scope", f"{key} 必须是非空列表"))

    # 数据边界：cache_keys 必须是 "metadata-only"（零暴露硬约束）
    db = decl.data_boundary
    cache_keys = db.get("cache_keys")
    if cache_keys != "metadata-only":
        violations.append(SchemaViolation("data_boundary", "cache_keys 必须为 metadata-only（0 字节明文接触）"))
    if not isinstance(db.get("result_dest", []), list):
        violations.append(SchemaViolation("data_boundary", "result_dest 必须是列表"))

    # 审计：chain 必须为 true（可追溯是环境属性）
    if decl.audit.get("chain") is not True:
        violations.append(SchemaViolation("audit", "audit.chain 必须为 true（审计链是环境属性）"))

    return violations


def schema_ok(decl: GovernanceDeclaration) -> tuple[bool, list[SchemaViolation]]:
    v = validate_schema(decl)
    return len(v) == 0, v
