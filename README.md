# Stellar Full Orbit — Payment Guardian

By HACK-BLACKSITE. MIT. Python 3.

A pre-signing payment guardian for Stellar: it validates a proposed payment
(destination format, allowlist, per-payment and daily limits, allowed assets,
28-byte memo limit) and returns **ALLOW / REVIEW / BLOCK** before any signing.
Only an ALLOW verdict may proceed to a signer the owner controls; REVIEW
requires explicit human approval. The guardian itself never signs.

## Run

```bash
python3 demo.py
python3 -m unittest discover -s tests -v   # 11 tests
```

## Testnet evidence (Stellar testnet, verified on Horizon)

Two testnet accounts were created locally and funded through the official
Friendbot (free, no card). Secret keys are stored only in a local,
git-ignored file with `0600` permissions and are never committed.

- Sender: `GBLGKMLJ6F42KAKLUVCNNCD7UKUTY6BNWJMJTNKNT5NZ7FJ5PSCGLGKZ`
  - Funding tx: `be0a51a58a946ed062522f7d024557b898bd82ecc96811e7bc44bb18ed805f52`
  - https://horizon-testnet.stellar.org/transactions/be0a51a58a946ed062522f7d024557b898bd82ecc96811e7bc44bb18ed805f52
- Receiver: `GCU5RHL6JQSYBKEPEK2FYGMZ7VFLP5IRIEBBDGJEB3HVJSWUKBOXSDZQ`
  - Funding tx: `3599ed23501bcf2d6fb3975c479e742c39fa646b0833a432606d9f5d8062185e`
  - https://horizon-testnet.stellar.org/transactions/3599ed23501bcf2d6fb3975c479e742c39fa646b0833a432606d9f5d8062185e
- Both accounts were funded with 10,000 testnet XLM each.
- Guardian gate verified for the payment: 1 XLM to the receiver with
  memo `full-orbit-guardian` → verdict `ALLOW`.
- Guardian-gated payment submitted and verified on Horizon (testnet only):
  - Payment tx: `414b9887184bd506c2e8551a8c2d65a243cb5032f8966da797225da83982b5f0`
  - https://horizon-testnet.stellar.org/transactions/414b9887184bd506c2e8551a8c2d65a243cb5032f8966da797225da83982b5f0
  - https://stellar.expert/explorer/testnet/tx/414b9887184bd506c2e8551a8c2d65a243cb5032f8966da797225da83982b5f0
  - Ledger 6443925, successful, 1.0000000 XLM sender → receiver.

## Reproduce the testnet payment

```bash
python3 -m venv .venv && .venv/bin/pip install stellar-sdk
.venv/bin/python testnet_payment.py
```

The script generates/funds testnet accounts via Friendbot, runs the guardian
check, submits the payment only on ALLOW, and verifies the transaction hash
against the public Horizon testnet API.
