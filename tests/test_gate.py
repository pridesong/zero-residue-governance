"""宣称 G1/G3：缺声明 fail-closed、最小权限。"""
import pytest

from governance.declaration import load_declaration, DeclarationError
from governance.gate import assert_manifest_has_governance

VALID = """{"version":1,"identity":{"allowed_principals":["ci-runner"]},"scope":{"allowed_eval_sets":["s1"],"allowed_models":["m1"]},"data_boundary":{"plaintext":["p"],"cache_keys":"metadata-only","result_dest":["r/"]},"audit":{"chain":true}}"""


def test_missing_declaration_fails():
    """G1：环境清单缺 governance 字段 → 拒绝。"""
    manifest = {"runner": "x", "tasks": []}
    assert not assert_manifest_has_governance(manifest)


def test_present_declaration_passes():
    manifest = {"governance": {"version": 1}, "runner": "x"}
    assert assert_manifest_has_governance(manifest)


def test_missing_dimension_rejected():
    """G3：缺任一维（最小权限）→ 声明无效。"""
    with pytest.raises(DeclarationError):
        load_declaration('{"identity":{}}')  # 缺 scope/data_boundary/audit


def test_empty_declaration_rejected():
    with pytest.raises(DeclarationError):
        load_declaration("{}")


def test_valid_declaration_parses():
    d = load_declaration(VALID)
    assert d.identity["allowed_principals"] == ["ci-runner"]
    assert d.data_boundary["cache_keys"] == "metadata-only"
