#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_surgical_external.py — 外协文献数据一键 Meta 分析（E-J1/E-J3）。

用法: python analyze_surgical_external.py external/data.csv
EXTERNAL_NOT_RUN：数据未到时打印状态并退出码 2。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import meta_analysis as ma  # noqa: E402


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("（EXTERNAL_NOT_RUN：临床文献数据未入库）")
        return 2
    studies, rejected = ma.studies_from_csv(argv[0])
    rep = ma.dl_meta(studies)
    print("纳入 %d 篇，拒收 %d 篇 %s" % (rep.get("k", 0), len(rejected), rejected))
    if rep.get("status") != "OK":
        return 1
    pe = rep["pooled_effect"]
    rel = abs(pe) / 100.0  # 若以分钟为单位、基线约 100 分钟【假设】
    print("合并效应 %.3f (95%%CI %.3f..%.3f) tau2=%.4f I2=%.1f%%" % (
        pe, rep["ci95"][0], rep["ci95"][1], rep["tau2"], rep["i2_pct"]))
    if rep["i2_pct"] > 75:
        print("E-J3: I2>75%% -> 不做合并结论，改报分层")
    elif rel >= 0.20:
        print("E-J1: |合并差| >=20%% -> 定量揭示成立")
    else:
        print("E-J1: |合并差| <20%% -> 不支持差异主张")
    return 0


if __name__ == "__main__":
    sys.exit(main())
