#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""surgical-robot-audit 测试（零第三方依赖）。"""
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import claims_audit
import meta_analysis as ma


class TestMetaAnalysis(unittest.TestCase):
    def test_negative_control_j1(self):
        """J1：两篇相同研究 -> tau2=0、I2=0、合并=单研究。"""
        studies = [{"effect": 5.0, "var": 2.0}, {"effect": 5.0, "var": 2.0}]
        rep = ma.dl_meta(studies)
        self.assertAlmostEqual(rep["tau2"], 0.0, places=12)
        self.assertAlmostEqual(rep["i2_pct"], 0.0, places=12)
        self.assertAlmostEqual(rep["pooled_effect"], 5.0, places=12)

    def test_known_answer_j2(self):
        """J2：手算 fixture（effect 0/4, var 1/1）：
        Q=(0-2)^2+(4-2)^2=8, df=1, C=2-2/2=1 -> tau2=7, I2=87.5%, se=2。"""
        studies = [{"effect": 0.0, "var": 1.0}, {"effect": 4.0, "var": 1.0}]
        rep = ma.dl_meta(studies)
        self.assertAlmostEqual(rep["pooled_effect"], 2.0, places=9)
        self.assertAlmostEqual(rep["tau2"], 7.0, places=9)
        self.assertAlmostEqual(rep["i2_pct"], 87.5, places=9)
        se = 2.0
        self.assertAlmostEqual(rep["se"], se, places=9)
        self.assertAlmostEqual(rep["ci95"][0], 2.0 - ma.Z95 * se, places=9)

    def test_structure_j3(self):
        """J3：Q>=0、I2∈[0,100]、CI 含点估计。"""
        studies = [{"effect": 1.0, "var": 0.5}, {"effect": 3.0, "var": 1.5},
                   {"effect": -1.0, "var": 2.0}]
        rep = ma.dl_meta(studies)
        self.assertGreaterEqual(rep["q"], 0)
        self.assertGreaterEqual(rep["i2_pct"], 0)
        self.assertLessEqual(rep["i2_pct"], 100)
        self.assertLessEqual(rep["ci95"][0], rep["pooled_effect"])
        self.assertGreaterEqual(rep["ci95"][1], rep["pooled_effect"])

    def test_reject_missing_j4(self):
        """J4：缺 n/sd 的行拒收，不静默补零。"""
        studies = [{"effect": 1.0, "var": 1.0}, {"effect": None, "var": 1.0},
                   {"effect": 2.0, "var": 0.0}]
        rep = ma.dl_meta(studies)
        self.assertEqual(rep["k"], 1)
        self.assertEqual(rep["rejected"], 2)

    def test_studies_from_csv_rejects_bad_rows(self):
        import csv, tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                         encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["study", "mean1", "sd1", "n1", "mean2", "sd2", "n2"])
            w.writerow(["A", "10", "2", "25", "12", "3", "25"])
            w.writerow(["B", "10", "2", "0", "12", "3", "25"])   # n2=0 拒收
            w.writerow(["C", "10", "", "25", "12", "3", "25"])   # 缺 sd 拒收
            path = f.name
        try:
            studies, rejected = ma.studies_from_csv(path)
            self.assertEqual(len(studies), 1)
            self.assertEqual(sorted(rejected), ["B", "C"])
        finally:
            os.unlink(path)


class TestClaimsAudit(unittest.TestCase):
    def _row(self, **kw):
        base = {"id": "X", "vendor": "V", "claim": "c", "metric": "clinical",
                "value": "", "as_of": "2026-01", "evidence": "E1", "source": "s",
                "scope_declared": "n=10；alpha=0.05"}
        base.update(kw)
        return base

    def test_negative_control_j7(self):
        """J7：完整声明的临床主张 + 带 as_of 的装机主张判 PASS。"""
        r1 = claims_audit.audit_rows([self._row()])[0]
        self.assertEqual(r1["violations"], [])
        r2 = claims_audit.audit_rows([self._row(
            metric="installed_base", value="1000",
            claim="装机", scope_declared="全球装机")])[0]
        self.assertEqual(r2["violations"], [])
        self.assertFalse(r2["stale"])

    def test_clinical_missing_n_alpha_j6(self):
        r = claims_audit.audit_rows([self._row(scope_declared="未声明")])[0]
        self.assertEqual(len(r["violations"]), 2)

    def test_stale_installed_base_j5(self):
        rows = [self._row(metric="installed_base", value="9024", as_of="2024-12",
                          claim="装机 9024", scope_declared="全球"),
                self._row(id="Y", metric="installed_base", value="12100",
                          as_of="2026-04", claim="装机 12100",
                          scope_declared="全球")]
        res = claims_audit.audit_rows(rows)
        self.assertTrue(res[0]["stale"])
        self.assertFalse(res[1]["stale"])

    def test_price_needs_baseline(self):
        r = claims_audit.audit_rows([self._row(
            metric="price", claim="价格 1/3", scope_declared="")])[0]
        self.assertTrue(any("对比基线" in v for v in r["violations"]))

    def test_ledger_file(self):
        path = os.path.join(HERE, "..", "ledger", "claims.csv")
        res = claims_audit.audit_rows(claims_audit.load(path))
        by_id = {r["id"]: r for r in res}
        self.assertTrue(by_id["SR-01"]["stale"])          # 9024 -> 12100
        self.assertFalse(by_id["SR-02"]["stale"])
        self.assertEqual(by_id["SR-08"]["violations"], [])  # 负对照
        self.assertTrue(by_id["SR-06"]["excluded"])          # E0 价格差


if __name__ == "__main__":
    unittest.main()
