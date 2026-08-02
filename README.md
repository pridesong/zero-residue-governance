# zero-residue-governance

**评测治理规范** —— 治理不是外部监督，是内建于评测环境的属性。

传统治理 = 事后审查（评测跑完，人工检查结果是否合规）。本规范翻转这一模型：**环境无法以未治理状态运行**——治理声明是评测环境清单（manifest）的组成部分，缺失即拒绝启动（fail-closed）。

"治理是环境属性"是 Berkeley 评测治理论述（"governance is an environmental property"）的工程化延伸：不是给评测附加规则，而是把治理编码进环境的**启动条件**——与 zero-residue 家族同哲学（write-gate 的漂移写入物理不可达，治理同样：未治理的评测物理不可启动）。

## 宣称（Claims）

| # | 宣称 | 可验证项 |
|---|---|---|
| G1 | 治理声明是环境清单的一部分——缺声明 = fail-closed 拒绝启动 | 无声明启动 → 拒绝 |
| G2 | 四维校验：身份（谁能评测）/ 范围（评测什么）/ 数据边界（数据流向）/ 审计（可追溯）——任一维不满足即拒绝 | 各维违规声明 → 拒绝 |
| G3 | 最小权限：未声明即拒绝（默认拒绝，不是默认允许） | 空声明 → 拒绝 |
| G4 | 审计哈希链：声明 → 运行 → 结果 链式可追溯，篡改即断链 | 链校验/篡改检测 |
| G5 | 家族配套：zero-residue-harness / zero-residue-cost 的治理声明可被校验器接受 | 示例声明校验通过 |

## 四维治理模型

| 维 | 问题 | 治理属性 |
|---|---|---|
| **身份**（who） | 谁能发起评测 | 发起者身份/授权级别（未授权无法启动） |
| **范围**（what） | 能评测什么 | 评测集/任务/模型的允许范围（范围外不可评测） |
| **数据边界**（where） | 数据流向哪里 | 明文/摘要/元数据的流向边界（零暴露） |
| **审计**（traceable） | 如何证明发生过什么 | 声明→运行→结果的哈希链（篡改即断链） |

## 快速验证

```bash
python -m pytest tests/ -v
python -m governance.gate examples/harness.governance.yaml   # 配套声明校验
```

## 结构

```
governance/
  declaration.py  治理声明加载/解析（YAML/JSON）
  schema.py       四维声明 schema 校验
  policy.py       策略评估：声明 vs 治理要求 → 允许/拒绝
  audit.py        审计哈希链（声明→运行→结果）
  gate.py         fail-closed 启动门禁
examples/
  harness.governance.yaml   zero-residue-harness 配套声明
  cost.governance.yaml      zero-residue-cost 配套声明
tests/            宣称 G1-G5 验证
```

## 与 zero-residue 家族的关系（配套定位）

- `zero-residue-harness`（隔离）：评测**物理隔离**
- `zero-residue-cost`（成本）：评测**成本治理**
- `zero-residue-governance`（治理）：**治理层**——harness/cost 各带治理声明，环境启动前校验

治理不是第三个产品，是前两个的**环境属性**——配套而非主打。

## 状态

灾变引擎（cataclysm-v3）方法论延伸 + Berkeley "治理是环境属性"命题的工程化。代码实现中——宣称 G1-G5 由 tests/ 逐一验证。
