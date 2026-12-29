#!/usr/bin/env python3
"""Unit tests for parse_callink_export.py and audit_ledger.py."""

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "callink-finance" / "scripts"))
sys.path.insert(0, str(ROOT / "skills" / "budget-reconcile" / "scripts"))

import audit_ledger  # noqa: E402
import parse_callink_export as pce  # noqa: E402


class TestParseCallinkExport(unittest.TestCase):
    def test_parse_amount_variants(self):
        self.assertEqual(pce.parse_amount("$1,234.56"), 1234.56)
        self.assertEqual(pce.parse_amount("($500.00)"), -500.0)
        self.assertEqual(pce.parse_amount("-45.5"), -45.5)
        self.assertEqual(pce.parse_amount("+120.00"), 120.0)
        self.assertEqual(pce.parse_amount(".75"), 0.75)
        self.assertIsNone(pce.parse_amount(""))
        self.assertIsNone(pce.parse_amount("N/A"))
        self.assertIsNone(pce.parse_amount("--"))
        self.assertIsNone(pce.parse_amount("invalid"))

    def test_normalize_header(self):
        self.assertEqual(pce.normalize_header("Transaction Date"), "date")
        self.assertEqual(pce.normalize_header("Vendor/Payee"), "vendor")
        self.assertEqual(pce.normalize_header("Credit"), "money_in")
        self.assertEqual(pce.normalize_header("Debit"), "money_out")
        self.assertEqual(pce.normalize_header("Net Amount"), "amount")

    def test_detect_delimiter(self):
        self.assertEqual(pce.detect_delimiter("a\tb\tc\n1\t2\t3"), "\t")
        self.assertEqual(pce.detect_delimiter("a,b,c\n1,2,3"), ",")
        self.assertIsNone(pce.detect_delimiter("Vendor   $100.00"))
        self.assertIsNone(pce.detect_delimiter(""))

    def test_parse_delimited_signed_amount_and_embedded_ref(self):
        csv_text = (
            "Date,Payee,Description,Status,Amount\n"
            '2026-11-01,Stripe Payout,Gala tickets net of fees,Cleared,"$1,200.50"\n'
            "2026-11-05,Example Caterer,Deposit (CalLinks #1234567),Approved,-$500.00\n"
            ",,,,\n"
        )
        rows = pce.parse_delimited(csv_text, ",")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["money_in"], 1200.50)
        self.assertEqual(rows[0]["money_out"], 0.0)
        self.assertEqual(rows[1]["money_in"], 0.0)
        self.assertEqual(rows[1]["money_out"], 500.0)
        self.assertEqual(rows[1]["ref"], "CalLinks #1234567")

        summary = pce.summarize(rows)
        self.assertEqual(summary["total_money_in"], 1200.50)
        self.assertEqual(summary["total_money_out"], 500.00)
        self.assertEqual(summary["net_change"], 700.50)

    def test_parse_delimited_separate_credit_debit(self):
        tsv_text = (
            "Date\tVendor\tCredit\tDebit\n"
            "2026-10-01\tGrant Office\t$750.00\t\n"
            "2026-10-02\tPrint Shop\t\t$125.25\n"
        )
        rows = pce.parse_delimited(tsv_text, "\t")
        summary = pce.summarize(rows)
        self.assertEqual(summary["total_money_in"], 750.00)
        self.assertEqual(summary["total_money_out"], 125.25)
        self.assertEqual(summary["net_change"], 624.75)

    def test_parse_freeform_lines(self):
        text = (
            "| 2026-11-05 | CalLinks #987654 | Catering | ($250.00) |\n"
            "-----------------\n"
            "2026-11-06  Supplies  $40.00\n"
        )
        rows = pce.parse_freeform_lines(text)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["ref"], "CalLinks #987654")
        self.assertEqual(rows[0]["amount"], -250.0)
        self.assertEqual(rows[1]["amount"], 40.0)


class TestAuditLedger(unittest.TestCase):
    def setUp(self):
        self.tmpdir = Path(tempfile.mkdtemp())
        self.wb_path = self.tmpdir / "test_budget.xlsx"
        shutil.copy(audit_ledger.DEFAULT_WORKBOOK, self.wb_path)

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def _run_audit(self) -> tuple[int, str]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = audit_ledger.audit_workbook(self.wb_path)
        return rc, buf.getvalue()

    def test_sample_workbook_passes(self):
        rc, out = self._run_audit()
        self.assertEqual(rc, 0, out)
        self.assertIn("AUDIT PASSED", out)

    def test_invalid_status_fails(self):
        wb = openpyxl.load_workbook(self.wb_path)
        wb["Ledger"].cell(5, 12, "BogusStatus")
        wb.save(self.wb_path)

        rc, out = self._run_audit()
        self.assertEqual(rc, 1)
        self.assertIn("Invalid Status 'BogusStatus'", out)

    def test_unknown_category_fails(self):
        wb = openpyxl.load_workbook(self.wb_path)
        wb["Ledger"].cell(5, 3, "Nonexistent Category")
        wb.save(self.wb_path)

        rc, out = self._run_audit()
        self.assertEqual(rc, 1)
        self.assertIn("Unknown Budget Category", out)

    def test_duplicate_receipt_id_fails(self):
        wb = openpyxl.load_workbook(self.wb_path)
        first_id = wb["Ledger"].cell(5, 1).value
        wb["Ledger"].cell(6, 1, first_id)
        wb.save(self.wb_path)

        rc, out = self._run_audit()
        self.assertEqual(rc, 1)
        self.assertIn("Duplicate Receipt #", out)

    def test_bank_variance_fails(self):
        wb = openpyxl.load_workbook(self.wb_path)
        ws_bva = wb["Spending Dashboard"]
        ws_bva["B5"] = float(ws_bva["B5"].value or 0) + 10.0
        wb.save(self.wb_path)

        rc, out = self._run_audit()
        self.assertEqual(rc, 1)
        self.assertIn("Bank reconciliation variance detected", out)


class TestPluginManifests(unittest.TestCase):
    def test_manifests_exist_and_align(self):
        plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        mp = json.loads(
            (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        )
        gem = json.loads((ROOT / "gemini-extension.json").read_text(encoding="utf-8"))

        self.assertEqual(plugin["name"], "berkeley-callink")
        self.assertEqual(mp["name"], plugin["name"])
        self.assertEqual(mp["plugins"][0]["name"], plugin["name"])
        self.assertEqual(gem["name"], plugin["name"])
        self.assertEqual(plugin["version"], mp["metadata"]["version"])
        self.assertEqual(plugin["version"], mp["plugins"][0]["version"])
        self.assertEqual(plugin["version"], gem["version"])
        self.assertTrue((ROOT / plugin["logo"]).is_file())
        self.assertTrue((ROOT / gem["contextFileName"]).is_file())


if __name__ == "__main__":
    unittest.main()
