# 外协方法 — C-SR2

1. **检索**：PubMed/CNKI/万方，关键词「手术机器人 AND (国产 OR 康多 OR 图迈 OR 天玑)
   AND (达芬奇 OR Da Vinci)」，时间窗 2018–2026。
2. **筛选**：PRISMA 四阶段（识别/筛查/合格/纳入），排除理由逐条登记。
3. **提取**：data_template.csv 口径（n/均值/SD），不可换算者排除（E-J2）。
4. **合并**：`tools/meta_analysis.py` 一键出 tau²/I²/森林图数据（E-J1/E-J3）。
5. **偏倚**：漏斗图 + Egger（E-J4）。双人独立提取（分差 >10% 仲裁）。
