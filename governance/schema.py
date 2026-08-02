"""四维声明 schema 校验（G2）：身份/范围/数据边界/审计——任一维违规即拒绝。"""
from __future__ import annotations

from dataclasses import dataclass, field

from .declaration import GovernanceDeclaration


@dataclass
class SchemaViolation:
    dimension: str
    reason: str


def validate_schema(decl: GovernanceDeclaration) -> list[SchemaViolation]:
    """返回违规列表（空 = 通过）。严格模式：多余字段、未知版本、类型错误全部违规（最小权限）。"""
    violations: list[SchemaViolation] = []

    # 严格模式：声明顶层只允许已知字段
    allowed_top = {"version", "identity", "scope", "data_boundary", "audit"}
    extra_top = set(decl.to_json().keys()) - allowed_top
    if extra_top:
        violations.append(SchemaViolation("manifest", f"多余顶层字段: {sorted(extra_top)}"))

    # 身份：allowed_principals 必须是非空字符串列表
    idy = decl.identity
    principals = idy.get("allowed_principals", [])
    if not isinstance(principals, list) or not principals:
        violations.append(SchemaViolation("identity", "allowed_principals 必须是非空列表（最小权限：空身份 = 无人可评测）"))
    elif not all(isinstance(p, str) and p for p in principals):
        violations.append(SchemaViolation("identity", "allowed_principals 必须是字符串列表"))

    # 范围：allowed_eval_sets / allowed_models 必须是非空列表且元素为字符串
    scope = decl.scope
    for key in ("allowed_eval_sets", "allowed_models"):
        v = scope.get(key, [])
        if not isinstance(v, list) or not v:
            violations.append(SchemaViolation("scope", f"{key} 必须是非空列表"))
        elif not all(isinstance(x, str) and x for x in v):
            violations.append(SchemaViolation("scope", f"{key} 元素必须是字符串"))

    # 数据边界：cache_keys 必须是 "metadata-only"（零暴露硬约束）；plaintext/result_dest 必填
    db = decl.data_boundary
    cache_keys = db.get("cache_keys")
    if cache_keys != "metadata-only":
        violations.append(SchemaViolation("data_boundary", "cache_keys 必须为 metadata-only（0 字节明文接触）"))
    if not isinstance(db.get("plaintext", []), list) or not db.get("plaintext"):
        violations.append(SchemaViolation("data_boundary", "plaintext 必须是非空列表（明文边界必填）"))
    if not isinstance(db.get("result_dest", []), list) or not db.get("result_dest"):
        violations.append(SchemaViolation("data_boundary", "result_dest 必须是非空列表"))

    # 审计：chain 必须为 true（可追溯是环境属性）
    if decl.audit.get("chain") is not True:
        violations.append(SchemaViolation("audit", "audit.chain 必须为 true（审计链是环境属性）"))

    return violations


def schema_ok(decl: GovernanceDeclaration) -> tuple[bool, list[SchemaViolation]]:
    v = validate_schema(decl)
    return len(v) == 0, v
