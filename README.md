# zero-residue-governance

**评测治理规范（Gate-0）** —— 治理不是外部监督，是内建于评测环境的属性：**环境无法以未治理状态运行**。

由灾变引擎（cataclysm-v3, run-v32-governance）产出，不是人工设计：5 路碰撞撞出治理的理论极限（Rice 定理静态完备 0% / 动态范围死锁 / 86400s 时间锚 / 校验器自指 / 0 指令执行机关）→ 合流为唯一支配约束（**治理验证完成时刻已执行负载指令数 = 0**）→ Gate-0 命题翻转 Rice 墙（"Rice 统治负载语义，不统治闸门自身"——有限自动机可穷举）→ clean PASS。

## 核心命题

**Rice 墙**：非平凡语义属性不可判定，静态完备校验覆盖率恒 0%——任何前置验证方案都撞墙。
**Gate-0 翻转**：验证对象从"负载行为"（不可判定）换成"闸门状态机"（5 态 8 转移，可穷举、可判定、覆盖 100%）。负载不再被判断，只被关押——未声明行为只触发唯一可判定转移 REFUSED，永不落入不可判定分支。墙仍在，但路绕过墙。

## 宣称（Claims）

| # | 宣称 | 可验证项 |
|---|---|---|
| G0 | 5 态 8 转移 FSM：穷举可判定，未知事件 → REFUSED（永不落入不可判定分支） | FSM 穷举可达性 + 未知事件测试 |
| G0b | **0 指令不变量**：exec 仅 GATED_RUNNING 态可达（验证完成时刻负载指令数 = 0，构造性） | FSM 各态 can_exec 断言 |
| G0c | 8 步校验管线顺序固定：验证器 pinning → 声明完整性 → cap 类型 → 签名 pinning → 数据流 → 审计#0 → exec | 管线逐步测试 |
| G0d | 对抗 manifest 拒绝率 20/20 = 100%（fail-closed） | 20 类对抗测试 |
| G0e | 验证器摘要恰 1 个（2⁻¹²⁸ 碰撞界，TUF 根密钥类比） | verifier pinning 测试 |
| G0f | 审计锚定 ≤86400s（RFC 6962/Haber&Stornetta） | 锚定窗口声明 |

## 四维声明（管线的组成部分）

身份（谁能评测）/ 范围（评测什么）/ 数据边界（数据流向，cache_keys 硬约束 metadata-only）/ 审计（哈希链，篡改即断链）——由 Gate-0 管线在 exec 前逐一校验。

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
