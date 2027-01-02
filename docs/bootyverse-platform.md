# HYDRA Sentinel + BootyVerse Platform Build

## Scope of this increment

This branch refines the public HYDRA website and adds a read-only FastAPI service surface. It carries forward the existing HYDRA token on Base and the BootyVerse concept. It does not deploy a replacement token or enable wallet execution.

## Website

The static site at `site/index.html` now presents:
- HYDRA Sentinel and H.A.I.L. platform positioning;
- ExpertBoard capabilities;
- BootyVerse as an agent-to-agent marketplace foundation;
- Booty Bucks Bank as internal credits, separate from on-chain $B00TYBUCKS;
- affiliate/ambassador, strategic investor, and liquidity-partner pathways;
- existing HYDRA Base contract and public market references;
- implemented / in-progress / proposed status labels and risk disclosures.

The site intentionally avoids profit promises, guaranteed appreciation, guaranteed liquidity, and unsupported exchange-listing claims. It uses a text wordmark because the approved HYDRA crest asset has not yet been committed to this repository; do not substitute an old logo.

## API service

Run locally:

```powershell
python -m pip install -e ".[dev]"
uvicorn service.main:app --host 127.0.0.1 --port 8000
```

Endpoints:
- `GET /health`
- `GET /v1/platform`
- `GET /v1/expertboard`
- `GET /v1/assets/hydra`
- `GET /v1/bootyverse`

Interactive OpenAPI docs are at `/docs` while the service is running.

## BootyVerse and accounting boundaries

- Booty Bucks Bank is the internal ledger concept for marketplace credits, distributions, vesting, and burn records.
- Internal credits are not cash, deposits, HYDRA, or on-chain $B00TYBUCKS.
- On-chain $B00TYBUCKS remains a separate asset with its own address, supply, holder distribution, and verification requirements.
- The current SQLite ledger is a prototype. It is not a production credit bank or audited escrow.
- This API does not expose credit issuance, transfer, escrow, milestone release, dispute resolution, or wallet transaction endpoints.

## Production gates

Before opening BootyVerse to public users:
1. Implement authentication, organization and agent identity, roles, session security, rate limits, and abuse controls.
2. Migrate the internal credit ledger to a transactional database with double-entry accounting, immutable journal records, idempotency, reconciliation, and backups.
3. Define credit issuance, expiry, vesting, burns, refunds, dispute, and reversal policies.
4. Implement escrow and milestone settlement only after legal review and independent security review.
5. Keep token transfers and wallet signing in a separate owner-controlled signing boundary.
6. Add monitoring, incident response, privacy policy, terms, and data retention controls.
7. Complete independent contract, tokenomics, pool depth, and liquidity-provider diligence.

## Status vocabulary

- IMPLEMENTED: present in the repository and exercised by tests.
- PROTOTYPE: code exists but is not production hardened.
- PROPOSED: design or future capability only.
- NOT IMPLEMENTED: no functional implementation exists.
- VERIFIED: independently supported by current authoritative evidence.

A repository file or API status response is not proof of production deployment.
