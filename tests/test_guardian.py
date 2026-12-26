import sys, unittest; sys.path.insert(0,"src")
from guardian import Guardian, Policy
DEMO="G"+"A"*55; OTHER="G"+"B"*55
class T(unittest.TestCase):
    def setUp(self): self.g=Guardian(Policy(allowlist={DEMO}))
    def test_allow(self): self.assertEqual(self.g.check(DEMO,25,memo="ok")["verdict"],"ALLOW")
    def test_review_large(self): self.assertEqual(self.g.check(DEMO,750)["verdict"],"REVIEW")
    def test_bad_destination(self): self.assertIn("invalid_destination_format",self.g.check("nope",10)["reasons"])
    def test_not_allowlisted(self): self.assertIn("destination_not_allowlisted",self.g.check(OTHER,10)["reasons"])
    def test_over_limit(self): self.assertIn("over_per_payment_limit",self.g.check(DEMO,5000)["reasons"])
    def test_memo_too_long(self): self.assertIn("memo_over_28_bytes",self.g.check(DEMO,10,memo="x"*29)["reasons"])
    def test_asset_blocked(self): self.assertIn("asset_not_allowed",self.g.check(DEMO,10,asset="DOGE")["reasons"])
    def test_daily_limit(self):
        g=Guardian(Policy(allowlist={DEMO},max_per_payment=2000,daily_limit=100,review_above=9999))
        self.assertEqual(g.check(DEMO,60)["verdict"],"ALLOW")
        self.assertIn("over_daily_limit",g.check(DEMO,60)["reasons"])
    def test_never_signed(self): self.assertFalse(self.g.check(DEMO,10)["signed"])
if __name__=="__main__": unittest.main()

# Review-approval tests
import json as _json, tempfile as _tf, os as _os
class TestReviewApproval(unittest.TestCase):
    def setUp(self): self.g=Guardian(Policy(allowlist={DEMO}))
    def test_review_approval_counts_and_exports(self):
        g=Guardian(Policy(allowlist={DEMO}))
        r=g.check(DEMO,750); self.assertEqual(g.spent_today,0)
        a=g.approve_review(r,"operator"); self.assertEqual(a["verdict"],"ALLOW"); self.assertEqual(g.spent_today,750)
        with self.assertRaises(ValueError): g.approve_review(a,"operator")
        with _tf.NamedTemporaryFile(suffix=".json",delete=False) as f: path=f.name
        try:
            g.export_ledger(path); d=_json.load(open(path)); self.assertFalse(d["signed"]); self.assertEqual(len(d["ledger"]),1)
        finally: _os.unlink(path)
    def test_nan_blocked(self):
        self.assertIn("amount_must_be_positive",self.g.check(DEMO,float("nan"))["reasons"])
