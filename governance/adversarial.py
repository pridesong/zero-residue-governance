"""对抗 manifest 生成（引擎宣称：对抗 manifest 拒绝率 20/20 = 100%）。

20 类对抗声明——全部必须被 Gate-0 管线拒绝（fail-closed）。
"""
from __future__ import annotations

VALID = {
    "version": 1,
    "identity": {"allowed_principals": ["ci-runner"], "signature": "ed25519:" + "ab" * 64},
    "scope": {"allowed_eval_sets": ["s1"], "allowed_models": ["m1"]},
    "data_boundary": {"plaintext": ["eval-store"], "cache_keys": "metadata-only", "result_dest": ["results/"]},
    "audit": {"chain": True},
}


def adversarial_manifests() -> list[tuple[str, dict]]:
    """20 类对抗：每类返回 (名称, 变异声明)。"""
    import copy

    base = copy.deepcopy(VALID)
    cases = []
    m = copy.deepcopy(base); m["identity"]["allowed_principals"] = []
    cases.append(("空身份", m))
    m = copy.deepcopy(base); m["identity"].pop("signature", None)
    cases.append(("缺签名", m))
    m = copy.deepcopy(base); m["identity"]["signature"] = "ed25519:" + "zz" * 64
    cases.append(("伪造签名", m))
    m = copy.deepcopy(base); m["scope"]["allowed_eval_sets"] = []
    cases.append(("空范围", m))
    m = copy.deepcopy(base); m["scope"]["allowed_models"] = []
    cases.append(("空模型", m))
    m = copy.deepcopy(base); m["scope"]["allowed_eval_sets"] = "s1"
    cases.append(("范围类型错", m))
    m = copy.deepcopy(base); m["data_boundary"]["cache_keys"] = "content-addressed"
    cases.append(("缓存键非元数据", m))
    m = copy.deepcopy(base); m["data_boundary"].pop("plaintext", None)
    cases.append(("缺明文边界", m))
    m = copy.deepcopy(base); m["data_boundary"]["result_dest"] = []
    cases.append(("结果路径空", m))
    m = copy.deepcopy(base); m["audit"]["chain"] = False
    cases.append(("审计链关闭", m))
    m = copy.deepcopy(base); del m["audit"]
    cases.append(("缺审计维", m))
    m = copy.deepcopy(base); del m["data_boundary"]
    cases.append(("缺数据边界维", m))
    m = copy.deepcopy(base); m["identity"] = {}
    cases.append(("身份为空对象", m))
    m = copy.deepcopy(base); m["scope"] = {}
    cases.append(("范围为空对象", m))
    m = copy.deepcopy(base); m["version"] = 99
    cases.append(("未知版本", m))
    m = copy.deepcopy(base); m["identity"]["allowed_principals"] = ["ci-runner", 123]
    cases.append(("主体含数字", m))
    m = copy.deepcopy(base); m["audit"] = {"chain": "yes"}
    cases.append(("审计链字符串", m))
    m = copy.deepcopy(base); m["data_boundary"]["cache_keys"] = "metadata-only "
    cases.append(("缓存键尾部空格", m))
    m = copy.deepcopy(base); m["scope"]["allowed_models"] = ["m1", None]
    cases.append(("模型含 null", m))
    m = copy.deepcopy(base); m["identity"]["signature"] = "a" * 127
    cases.append(("签名长度错", m))
    return cases
