# surgical-robot-audit — 手术机器人临床主张审计 + Meta 分析引擎（garden-feasibility 12 号执行线）

> [!NOTE]
> **📌 仓库状态** · 🟢 活跃 · `Python` · 最近推送 2026-12-24 · 提交历史见 [commits](https://github.com/YIMENGLAOSHI/surgical-robot-audit/commits/main) · **research-os 方法与执行线**
> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

零第三方依赖（Python 3.8+）。DerSimonian-Laird 随机效应引擎（手算已知答案测试）+
公开主张口径审计（STALE 检测、n/α 强制声明、E0 排除）。

## 一键复现

```
python tools/claims_audit.py            # J5-J8
python -m unittest discover tests       # 10 tests
```

## 核心结论（docs/RESULTS.md）

- **达芬奇装机 9024 台已 STALE**（2026-04 年报口径 >12100 台）。
- **康多「手术时间显著更长 P<0.05」不可复核**：缺样本量 n 与 α 声明。
- **Hugo RAS「非劣效」同病** + 仅厂商自报（E1）。
- **价格差 1/3–1/2 E0 + 缺基线** → 排除出结论。
- Meta 引擎就绪（J1 负对照 / J2 手算已知答案 tau²=7、I²=87.5%）；
  真实文献合并（判据：手术时间差 ≥20%）待 C-SR2 外协数据。

## 目录

- `tools/meta_analysis.py` — DL 随机效应 Meta 分析引擎
- `tools/claims_audit.py` — 台账审计（STALE / n/α / E0）
- `ledger/claims.csv` — 9 条主张（含负对照 SR-08/SR-09）
- `external/` — C-SR2 外协五件套（PRISMA 流程，EXTERNAL_NOT_RUN）
- `tests/` — 10 项 unittest
