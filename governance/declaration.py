"""治理声明加载/解析（G1 前提）：YAML/JSON 声明 → 结构化对象。

治理声明是环境清单（manifest）的组成部分——环境启动前必须存在且可解析。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field


class DeclarationError(Exception):
    pass


@dataclass
class GovernanceDeclaration:
    """四维治理声明。任何维缺失 = 无效声明（G3 最小权限）。"""

    identity: dict = field(default_factory=dict)       # who: allowed_principals
    scope: dict = field(default_factory=dict)          # what: allowed_eval_sets / allowed_models
    data_boundary: dict = field(default_factory=dict)  # where: plaintext / cache_keys / result_dest
    audit: dict = field(default_factory=dict)          # traceable: chain
    version: int = 1

    def to_json(self) -> dict:
        return {
            "version": self.version,
            "identity": self.identity,
            "scope": self.scope,
            "data_boundary": self.data_boundary,
            "audit": self.audit,
        }


def load_declaration(text: str) -> GovernanceDeclaration:
    """解析声明文本（YAML 子集或 JSON）。缺失必需维 → DeclarationError。"""
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        raise DeclarationError("declaration must be JSON (YAML 需预处理)")

    if not isinstance(obj, dict):
        raise DeclarationError("declaration must be an object")

    required = {"identity", "scope", "data_boundary", "audit"}
    missing = required - set(obj.keys())
    if missing:
        raise DeclarationError(f"missing dimension(s): {sorted(missing)} — 最小权限：未声明即拒绝")

    if obj.get("version", 1) != 1:
        raise DeclarationError(f"unknown version: {obj.get('version')}")

    return GovernanceDeclaration(
        version=obj.get("version", 1),
        identity=obj.get("identity", {}),
        scope=obj.get("scope", {}),
        data_boundary=obj.get("data_boundary", {}),
        audit=obj.get("audit", {}),
    )


def load_declaration_file(path: str) -> GovernanceDeclaration:
    import pathlib

    return load_declaration(pathlib.Path(path).read_text(encoding="utf-8"))
