#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""claims_audit.py — 手术机器人公开主张台账审计器。

预注册判据（冻结）：
  J5  装机量/累计例数主张必须带 as_of 时点；同一指标存在更新数据时，
      旧主张标记 STALE（不得当作当前值引用）。
  J6  临床对比主张（含 P 值/显著性）必须声明样本量 n 与显著性水平 alpha，
      缺一 -> 不可复核（违规）。
  J7  负对照：带 as_of 的装机主张 + 声明 n/alpha 的临床主张必须判 PASS。
  J8  E0 主张显式 excluded，排除出结论。
"""

import argparse
import csv
import os
import sys
from collections import defaultdict

REQUIRED = ["id", "vendor", "claim", "metric", "value", "as_of",
            "evidence", "source", "scope_declared"]


def audit_rows(rows):
    """整体审计（需要全体行以做 STALE 检测）。"""
    parsed = []
    for row in rows:
        row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
        violations = []
        excluded = row.get("evidence", "E0") == "E0"
        metric = row.get("metric", "")
        claim = row.get("claim", "")
        scope = row.get("scope_declared", "")

        # J5：装机量/例数类必须带 as_of
        if metric in ("installed_base", "cumulative_cases"):
            if not row.get("as_of"):
                violations.append("装机量/例数缺 as_of -> 不可引用")
            # J6：临床类主张（或含显著性措辞）必须声明 n 与 alpha
        trigger = (metric == "clinical" or "P<" in claim or "P <" in claim
                   or "显著" in claim or "非劣效" in claim)
        if trigger:
            if "n=" not in scope and "样本" not in scope:
                violations.append("临床显著性主张缺样本量 n -> 不可复核")
            if "alpha" not in scope and "α" not in scope:
                violations.append("临床显著性主张缺显著性水平 -> 不可复核")
        if metric == "price" and "vs" not in scope:
            violations.append("价格差主张缺对比基线 -> 不可比")

        parsed.append({"id": row.get("id", "?"), "vendor": row.get("vendor", "?"),
                       "metric": metric, "value": row.get("value", ""),
                       "as_of": row.get("as_of", ""), "claim": claim,
                       "evidence": row.get("evidence", "E0"),
                       "excluded": excluded, "stale": False,
                       "violations": violations})

    # J5 STALE：同 metric 同 vendor 存在更晚 as_of 的更新值 -> 旧主张标 STALE
    groups = defaultdict(list)
    for r in parsed:
        if r["metric"] in ("installed_base", "cumulative_cases") and r["as_of"]:
            groups[(r["vendor"], r["metric"])].append(r)
    for _, rs in groups.items():
        rs.sort(key=lambda r: r["as_of"])
        for r in rs[:-1]:
            r["stale"] = True
            r["violations"].append("存在更新数据（%s）-> STALE 不得当当前值引用"
                                   % rs[-1]["as_of"])
    return parsed


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("空台账")
    missing = [c for c in REQUIRED if c not in rows[0].keys()]
    if missing:
        raise ValueError("缺列: %s" % missing)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description="手术机器人主张台账审计")
    ap.add_argument("--ledger", default=os.path.join(
        os.path.dirname(__file__), "..", "ledger", "claims.csv"))
    args = ap.parse_args(argv)
    results = audit_rows(load(args.ledger))
    n_viol = 0
    for r in results:
        flag = ("EXCLUDED" if r["excluded"] and not r["violations"] else
                "STALE" if r["stale"] else
                "VIOLATION" if r["violations"] else
                "EXCLUDED(E0)" if r["excluded"] else "OK")
        if r["violations"]:
            n_viol += 1
        print("%-5s %-12s %-12s %s" % (r["id"], r["vendor"], flag, r["value"]))
        for v in r["violations"]:
            print("      !", v)
    print("---")
    print("rows=%d violations=%d excluded=%d stale=%d" % (
        len(results), n_viol,
        sum(1 for r in results if r["excluded"]),
        sum(1 for r in results if r["stale"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
