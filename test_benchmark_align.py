import unittest
import copy
from decimal import Decimal
from benchmark_align import analyze

class TestAudit(unittest.TestCase):
    def row(self,s,e,r):return {"start":s,"end":e,"return":r}
    def runit(self,p,b):return analyze({"portfolio":p,"benchmark":b})
    def test_compound(self):
        rows=[self.row("2026-01-01","2026-02-01",".1"),self.row("2026-02-01","2026-03-01","-.1")]
        a=self.runit(rows,rows)
        self.assertEqual(a["segments"][0]["portfolio_return"],Decimal("-.01"))
        self.assertTrue(a["fully_aligned"])
    def test_gap(self):
        r=[self.row("2026-01-01","2026-02-01",".1"),self.row("2026-03-01","2026-04-01",".1")]
        self.assertEqual(len(self.runit(r,r)["segments"]),2)
    def test_missing(self):
        p=[self.row("2026-01-01","2026-02-01",".1")];b=[self.row("2026-02-01","2026-03-01",".1")]
        a=self.runit(p,b)
        self.assertEqual(a["matched_periods"],0);self.assertEqual(len(a["unmatched_portfolio"]),1)
    def test_overlap(self):
        p=[self.row("2026-01-01","2026-03-01",".1"),self.row("2026-02-01","2026-04-01",".1")]
        with self.assertRaises(ValueError): self.runit(p,p)
    def test_total_loss(self):
        p=[self.row("2026-01-01","2026-02-01",-1)]
        self.assertIsNone(self.runit(p,p)["segments"][0]["relative_wealth_return"])
    def test_invalid_return(self):
        p=[self.row("2026-01-01","2026-02-01",-1.1)]
        with self.assertRaises(ValueError):self.runit(p,p)
    def test_duplicate(self):
        p=[self.row("2026-01-01","2026-02-01",".1")]*2
        with self.assertRaises(ValueError):self.runit(p,p)

if __name__ == "__main__":
    unittest.main()
