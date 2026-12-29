# 协议引用（PROTOCOLS）

本仓是 `frontier-watch` 协议体系的**被审计方**，不是协议定义方。协议正文与版本历史在
[frontier-watch](https://github.com/YIMENGLAOSHI/frontier-watch)，本文件只做两件事：声明本仓适用哪些协议、声明本仓对外数字在哪里。

## 1. 适用协议

| 协议 | 名称 | 对本仓的约束力 |
|---|---|---|
| [REPRO-004](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/40-repro-audit.md) | 复现双门 | **强制**。任何"复现/重现"结论须 `reproduced = numeric_match AND execution_audit_passed`；只对数字不对执行，记 `numeric_only`，不得称复现 |
| [STAT-006](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/60-stat-integrity.md) | 统计完整性 | **强制**。多指标对比须报校正方法（Bonferroni/Holm/FDR）；阴性结论须给 MDE；合并结果须报 `I²`；置信度须报 ECE 与分箱 |
| [EVAL-005](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/50-agent-eval.md) | Agent 评估 | **条件强制**。本仓若使用 LLM/Agent 做抽取、判定、评级，须同时报 `pass@k` 与 `pass^k` 及 95% CI |
| [FA-001](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/10-formal-acceptance.md) | 形式化接受 | **条件强制**。本仓若出现形式化验证/机器证明宣称，须给三证与 `trust_anchor` |
| [DATA-003](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/30-synthetic-data-admission.md) | 合成数据准入 | **条件强制**。本仓若引入合成数据，须过六件套准入，禁止未声明用途的合成样本混入评测 |
| [SIM-002](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/20-residual-attribution.md) | 残差三分解 | **条件强制**。本仓若做仿真/外推，须把误差拆为模型形式、参数、状态漂移三层 |

「条件强制」= 触发即强制，未触发须在 `protocols/claims.json` 里显式写 `not_applicable` 及理由；不写视为未声明。

## 2. 对外数字的声明入口

本仓所有对外宣称的量化结论登记在 [protocols/claims.json](protocols/claims.json)。未登记的数字按描述性信息处理，不构成结论。

字段定义见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)。

## 3. CI 门禁

`.github/workflows/protocols.yml` 在每次 push / PR 时调用 `frontier-watch/tools/protocol_check.py`
校验声明文件。退出码 0 通过、1 有警告、2 存在 unsupported。

本地复现：

```bash
python .frontier-watch/tools/protocol_check.py --claims protocols/claims.json --docs .
```

## 4. 反面证据

本仓若产出了被推翻的宣称，须同时登记到 [counter-evidence](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/70-counter-evidence.md) 的格式中：具体数字、可追溯来源、明确失效机制。三者缺一不入库。

## 5. 本仓专属条款

本仓 `claims` 为空，`zero_claim_reason` 写明是「empty by evidence, not by omission」。因此本节不写结果约束，只写「什么不能被当成结果」与「结果出现时怎么准入」——这是本仓唯一能对外声明的真实约束。

**5.1 预注册判据不得登记为结果。** `手术时间差 ≥20%` 是判定「是否构成定量揭示」的预注册阈值，`I²>75% 则改分层` 是预注册的分析计划，两者都不是观测。把它们写成"手术时间差达 20%"这类结论性表述属误读。凡本仓引用中出现这组数字，必须同时标明它来自 `external/PREREGISTRATION.md` 的判据，而非本仓结果。

**5.2 外协数据未到不得以空值或默认值填充。** C-SR2 的外协数据当前未获取。台账中该依赖的状态须保持显式的未获取状态，不得写成 `unknown`（会被误读为已检查但结论不明）、不得写 `passed`、不得留 `null` 让下游按零猜测。

**5.3 结果首次入库的准入条件。** 外协数据到达后，新登记 claim 必须同时具备：精确到日的 `source_date`、计量口径（手术时间的起止定义、样本量与合并模型）、以及 `can_be_quoted` 的显式取值。缺任一项不得进入 `claims`。

**5.4 分层调整须记为偏离。** 若分析在观察到结果后才启用 I²>75% 分层规则，必须在 `derivation` 记为该预注册计划的偏离并写原因；事后按数据选定的分层不得表述为预设分析。

**5.5 空台账不免除通用条款。** 本仓暂无 claim，仍受总表全部通用条款约束；不得以「本仓无声明」为由跳过检查或省略 `PROTOCOLS.md` 更新。
