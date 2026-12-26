"""Stellar Full Orbit: guardian-gated real testnet payment.
Secrets: generated locally, stored only in .secrets/ (chmod 600, gitignored).
Never printed. Only public keys + tx hash are output.
"""
import json, os, sys, urllib.request, urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from guardian import Guardian, Policy
from stellar_sdk import Keypair, Network, Server, TransactionBuilder, Asset

BASE = os.path.dirname(os.path.abspath(__file__))
SECRET_DIR = os.path.join(BASE, ".secrets")
SECRET_FILE = os.path.join(SECRET_DIR, "testnet-keys.json")
HORIZON = "https://horizon-testnet.stellar.org"

def load_or_create():
    if os.path.exists(SECRET_FILE):
        with open(SECRET_FILE) as f:
            d = json.load(f)
        return Keypair.from_secret(d["sender_secret"]), Keypair.from_secret(d["receiver_secret"])
    sender, receiver = Keypair.random(), Keypair.random()
    os.makedirs(SECRET_DIR, exist_ok=True)
    fd = os.open(SECRET_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"sender_secret": sender.secret,
                   "receiver_secret": receiver.secret,
                   "sender_public": sender.public_key,
                   "receiver_public": receiver.public_key}, f)
    os.chmod(SECRET_FILE, 0o600)
    return sender, receiver

def friendbot(pub):
    import requests
    r = requests.get("https://friendbot.stellar.org/", params={"addr": pub},
                     headers={"User-Agent": "stellar-full-orbit/1.0"}, timeout=60)
    if r.status_code == 200:
        body = r.json()
        print(f"friendbot {pub[:8]}... funded, tx={body.get('hash')}")
        return body.get("hash")
    print(f"friendbot {pub[:8]}... HTTP {r.status_code} (may already be funded)")
    return None

def main():
    sender, receiver = load_or_create()
    print("sender_public:", sender.public_key)
    print("receiver_public:", receiver.public_key)
    print("secret_file_mode:", oct(os.stat(SECRET_FILE).st_mode & 0o777))

    # 1) Guardian gate (paper check from the original package)
    g = Guardian(Policy(allowlist={receiver.public_key}))
    verdict = g.check(receiver.public_key, 1, asset="XLM", memo="full-orbit-guardian")
    print("guardian_verdict:", json.dumps(verdict))
    assert verdict["verdict"] == "ALLOW", verdict

    # 2) Fund both on testnet via official Friendbot (free, no card)
    friendbot(sender.public_key)
    friendbot(receiver.public_key)

    # 3) Real payment tx on testnet
    server = Server(HORIZON)
    account = server.load_account(sender.public_key)
    tx = (TransactionBuilder(account, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
          .append_payment_op(receiver.public_key, Asset.native(), "1")
          .add_text_memo("full-orbit-guardian")
          .set_timeout(60).build())
    tx.sign(sender)
    resp = server.submit_transaction(tx)
    print("tx_hash:", resp["hash"])
    print("tx_ledger:", resp.get("ledger"))
    print("tx_successful:", resp.get("successful"))

    # 4) Independent verification via Horizon public API
    with urllib.request.urlopen(f"{HORIZON}/transactions/{resp['hash']}", timeout=30) as r:
        v = json.loads(r.read())
    print("horizon_verify_successful:", v.get("successful"))
    print("horizon_verify_ledger:", v.get("ledger"))
    print("horizon_verify_source:", v.get("source_account"))
    print("horizon_verify_memo:", v.get("memo"))
    print("horizon_url:", f"{HORIZON}/transactions/{resp['hash']}")
    print("explorer_url:", f"https://stellar.expert/explorer/testnet/tx/{resp['hash']}")

    evidence = {
        "network": "stellar-testnet",
        "sender_public": sender.public_key,
        "receiver_public": receiver.public_key,
        "guardian_verdict": verdict,
        "tx_hash": resp["hash"], "ledger": resp.get("ledger"),
        "successful": resp.get("successful"),
        "horizon_url": f"{HORIZON}/transactions/{resp['hash']}",
        "explorer_url": f"https://stellar.expert/explorer/testnet/tx/{resp['hash']}",
    }
    with open(os.path.join(BASE, "evidence.json"), "w") as f:
        json.dump(evidence, f, indent=2)
    print("evidence_written: evidence.json")

if __name__ == "__main__":
    main()
