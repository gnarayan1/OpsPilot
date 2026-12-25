import importlib.util
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "platform" / "cost_governance" / "ledger.py"
spec = importlib.util.spec_from_file_location("opspilot_ledger", path)
ledger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)

class BudgetTests(unittest.TestCase):
    def test_reservation_blocks_over_budget(self):
        l = ledger.Ledger("0.10")
        l.reserve("0.08")
        with self.assertRaises(ledger.BudgetExceeded):
            l.reserve("0.03")
    def test_reconcile_releases_unused_estimate(self):
        l = ledger.Ledger("0.10")
        r = l.reserve("0.08")
        l.reconcile(r, "0.02")
        l.reserve("0.08")
    def test_actual_overage_recorded_and_fails_closed(self):
        l = ledger.Ledger("0.10")
        r = l.reserve("0.08")
        with self.assertRaises(ledger.BudgetExceeded):
            l.reconcile(r, "0.12")
        with self.assertRaises(ledger.BudgetExceeded):
            l.reserve("0.01")
    def test_reject_negative_estimate(self):
        with self.assertRaises(ValueError):
            ledger.Ledger("0.10").reserve("-1")

if __name__ == "__main__":
    unittest.main()
