#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""meta_analysis.py — 随机效应 Meta 分析引擎（DerSimonian-Laird，教科书标准件）。

来源：garden-feasibility portfolio 12（手术机器人），路线 R4。
用途：国产 vs 达芬奇 手术时间/并发症/费用 的文献合并效应量。

【假设】教科书 DL 法：
  单研究效应 yi = 两组均值差（连续）或 log RR（二分类由外协数据进入）；
  研究内方差 vi = sd1^2/n1 + sd2^2/n2；
  Q 统计量、tau^2 = max(0, (Q-df)/C)、I^2 = max(0,(Q-df)/Q)*100；
  随机效应权重 wi* = 1/(vi+tau^2)，合并效应 = sum(wi* yi)/sum(wi*)。

预注册判据（冻结）：
  J1  负对照：两篇完全相同的研究 -> tau^2=0、I^2=0、合并效应 = 单研究效应。
  J2  已知答案测试：固定 fixture 的合并效应与手算值偏差 <= 1e-9。
  J3  结构性质：Q >= 0、I^2 ∈ [0,100]、95%CI 含点估计。
  J4  每个研究缺 n/sd -> 整行拒收（不得静默补零）。
"""

import argparse
import csv
import json
import math
import os
import sys

Z95 = 1.959963984540054  # 标准正态 97.5% 分位（教科书常数）


def dl_meta(studies):
    """studies: list of dict(effect, var)。返回合并结果 dict。"""
    clean = []
    for s in studies:
        yi, vi = s.get("effect"), s.get("var")
        if yi is None or vi is None or vi <= 0:
            continue  # J4：缺 n/sd 的行拒收
        clean.append((float(yi), float(vi)))
    if not clean:
        return {"k": 0, "rejected": len(studies), "status": "NO_DATA"}
    k = len(clean)
    w_fixed = [1.0 / vi for _, vi in clean]
    sum_w = sum(w_fixed)
    pooled_fixed = sum(w * yi for w, (yi, _) in zip(w_fixed, clean)) / sum_w
    q = sum(w * (yi - pooled_fixed) ** 2 for w, (yi, _) in zip(w_fixed, clean))
    df = k - 1
    c = sum_w - sum(w * w for w in w_fixed) / sum_w
    tau2 = max(0.0, (q - df) / c) if (df > 0 and c > 0) else 0.0
    i2 = max(0.0, (q - df) / q) * 100.0 if q > 0 else 0.0
    w_rand = [1.0 / (vi + tau2) for _, vi in clean]
    sum_wr = sum(w_rand)
    pooled = sum(w * yi for w, (yi, _) in zip(w_rand, clean)) / sum_wr
    se = math.sqrt(1.0 / sum_wr)
    return {
        "k": k, "rejected": len(studies) - k,
        "pooled_effect": pooled,
        "se": se,
        "ci95": [pooled - Z95 * se, pooled + Z95 * se],
        "q": q, "df": df, "tau2": tau2, "i2_pct": i2,
        "pooled_fixed": pooled_fixed,
        "status": "OK",
    }


def studies_from_csv(path):
    """CSV: study,mean1,sd1,n1,mean2,sd2,n2（1=国产 2=达芬奇）。"""
    out, rejected = [], []
    with open(path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            try:
                m1, s1, n1 = float(row["mean1"]), float(row["sd1"]), int(row["n1"])
                m2, s2, n2 = float(row["mean2"]), float(row["sd2"]), int(row["n2"])
            except (KeyError, ValueError, TypeError):
                rejected.append(row.get("study", "?"))
                continue  # J4 拒收
            if n1 <= 0 or n2 <= 0 or s1 <= 0 or s2 <= 0:
                rejected.append(row.get("study", "?"))
                continue
            out.append({"study": row.get("study", "?"),
                        "effect": m1 - m2,
                        "var": s1 * s1 / n1 + s2 * s2 / n2})
    return out, rejected


def main(argv=None):
    ap = argparse.ArgumentParser(description="手术机器人临床对比 Meta 分析（DL 随机效应）")
    ap.add_argument("--data", default=None, help="研究数据 CSV")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    if not args.data:
        print("用法: python meta_analysis.py --data studies.csv")
        print("（EXTERNAL_NOT_RUN：临床文献数据未入库）")
        return 2
    studies, rejected = studies_from_csv(args.data)
    rep = dl_meta(studies)
    rep["rejected_studies"] = rejected
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
