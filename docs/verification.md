# 宣称验证

README 中的宣称 G1-G5 由 `tests/` 逐一验证。

## 验证结果（26/26 通过）

| 宣称 | 测试 | 结果 |
|---|---|---|
| G1 缺声明 fail-closed | test_gate | ✅ 清单缺 governance 字段 → 拒绝 |
| G2 四维校验 | test_schema + test_policy | ✅ 身份/范围/数据边界/审计逐维违规拒绝；运行时策略评估默认拒绝 |
| G3 最小权限 | test_gate + test_policy | ✅ 缺维声明无效；空请求拒绝 |
| G4 审计哈希链 | test_audit | ✅ 声明→运行→结果链式验证；三环篡改全部断链 |
| G5 家族配套 | test_examples | ✅ harness/cost 声明通过校验；未授权/越范围被拒（exit 47） |

## 设计要点

- **fail-closed 门禁**（exit 47）：环境缺治理声明 = 不可运行——与 zero-residue 家族同哲学（write-gate 的漂移写入物理不可达）
- **四维模型**：身份（谁能评测）/ 范围（评测什么）/ 数据边界（数据流向，cache_keys 硬约束 metadata-only）/ 审计（哈希链）
- **默认拒绝**：未声明即拒绝（最小权限），不是默认允许

## 未验证项（诚实声明）

- 真实运行环境的身份认证集成（K8s ServiceAccount / CI OIDC / 硬件信任根）——当前 principal 为字符串匹配
- 审计链与真实评测运行器的接入（当前为独立链实现，未挂载到 harness/cost 运行流）
- 合谋场景（恶意方同时篡改声明+运行+结果）——所有链式审计的共同边界，规范已声明
