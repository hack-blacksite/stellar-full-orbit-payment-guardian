import sys; sys.path.insert(0,"src")
from guardian import Guardian, Policy
DEMO="G"+"A"*55  # format example only: no account, no keys
g=Guardian(Policy(allowlist={DEMO}))
for dest,amt,memo in [(DEMO,25,"invoice-001"),(DEMO,750,"payroll"),("bad-address",10,""),(DEMO,5000,"too much")]:
    print(g.check(dest,amt,memo=memo))
print("paper ledger entries:",len(g.ledger),"spent_today:",g.spent_today)
print("No transaction was signed or submitted.")
