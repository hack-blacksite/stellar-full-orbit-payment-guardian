"""Paper-mode payment guardian for Stellar. Never signs, never moves funds."""
import re
from dataclasses import dataclass, field
_DEST=re.compile(r"^G[A-Z2-7]{55}$")  # Stellar StrKey public address format
@dataclass
class Policy:
    allowlist: set
    max_per_payment: float = 1000.0
    daily_limit: float = 2500.0
    assets: set = field(default_factory=lambda: {"XLM","USDC"})
    review_above: float = 500.0
@dataclass
class Guardian:
    policy: Policy
    spent_today: float = 0.0
    ledger: list = field(default_factory=list)
    def check(self, destination, amount, asset="XLM", memo=""):
        reasons=[]
        if not isinstance(destination,str) or not _DEST.match(destination):
            reasons.append("invalid_destination_format")
        elif destination not in self.policy.allowlist:
            reasons.append("destination_not_allowlisted")
        if not isinstance(amount,(int,float)) or isinstance(amount,bool) or amount!=amount or amount in (float("inf"),float("-inf")) or amount<=0:
            reasons.append("amount_must_be_positive")
        else:
            if amount>self.policy.max_per_payment: reasons.append("over_per_payment_limit")
            if self.spent_today+amount>self.policy.daily_limit: reasons.append("over_daily_limit")
        if asset not in self.policy.assets: reasons.append("asset_not_allowed")
        if memo and len(memo.encode("utf-8"))>28: reasons.append("memo_over_28_bytes")
        if reasons: verdict="BLOCK"
        elif amount>self.policy.review_above:
            verdict="REVIEW"; reasons.append("large_amount_needs_human_review")
        else: verdict="ALLOW"
        result={"verdict":verdict,"reasons":reasons,"destination":destination,
                "amount":amount,"asset":asset,"memo":memo,"mode":"paper","signed":False}
        if verdict=="ALLOW":
            self.spent_today+=amount; self.ledger.append(result)
        return result

# Human approval of REVIEW + auditable export (still never signs)
import json, math
def _approve(self,result,human):
    """Human approves a REVIEW result; only then it counts toward daily limit."""
    if result.get("verdict")!="REVIEW": raise ValueError("only REVIEW can be approved")
    if not str(human).strip(): raise ValueError("approving human required")
    if self.spent_today+result["amount"]>self.policy.daily_limit:
        return {**result,"verdict":"BLOCK","reasons":["over_daily_limit_at_approval"]}
    approved={**result,"verdict":"ALLOW","approved_by":human,"signed":False}
    self.spent_today+=result["amount"]; self.ledger.append(approved); return approved
def _export(self,path):
    with open(path,"w",encoding="utf-8") as f:
        json.dump({"mode":"paper","signed":False,"spent_today":self.spent_today,"ledger":self.ledger},f,indent=2)
Guardian.approve_review=_approve; Guardian.export_ledger=_export
