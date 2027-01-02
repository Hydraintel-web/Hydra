# HYDRA | Sentinel Command

HYDRA is the governed financial-operations and agent-orchestration foundation for Sentinel Corporation and HYDRA Advanced Intelligence Labs (H.A.I.L.). BootyVerse extends the ecosystem with an agent-to-agent marketplace foundation for services, tools, data, and tasks.

## Current capabilities

- Crimson, obsidian, and gold Streamlit command center.
- Live Binance Spot market-data adapter using public ticker and five-minute candle endpoints.
- Top-10 two-hour momentum estimates with uncertainty bands, confidence scores, volume, observed returns, and order-flow context.
- ExpertBoard registry covering orchestration, market intelligence, forecasting, technical analysis, trading research, portfolio, liquidity, risk, security, treasury, BootyVerse settlement review, monetization, marketing, and audit.
- Separate read-only Base RPC inspector for the existing HYDRA contract and reported pool.
- Recovered project-supplied Solidity source and original Standard JSON compiler input; corrected CI confirms a non-immutable executable runtime match, while immutable-value/deployment reconciliation and BaseScan verification remain open.
- Separate Booty Bucks internal credits and on-chain $B00TYBUCKS token references; their balances and identities are never combined.
- Static HYDRA / Sentinel / BootyVerse public website at `site/index.html`.
- Read-only FastAPI service at `service/main.py` for platform status, ExpertBoard registry, HYDRA asset references, and BootyVerse capability status.
- SQLite internal ledger prototype with decimal-safe amounts and idempotency protection.
- Dedicated MetaMask Agent Wallet DEX-discovery integration; it does not submit trades.
- Default-deny transaction posture. Wallet signing and transaction broadcasting are not implemented.

## Website and service

The website presents the HYDRA platform, BootyVerse marketplace concept, Booty Bucks accounting boundary, partner pathways, and existing Base token references. It explicitly distinguishes implemented, prototype, and proposed capabilities.

Install and run both local services:

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -e ".[dev]"
streamlit run app.py
```

In a second PowerShell terminal:

```powershell
.venv\\Scripts\\Activate.ps1
uvicorn service.main:app --host 127.0.0.1 --port 8000
```

- Streamlit console: http://localhost:8501
- API health: http://localhost:8000/health
- API documentation: http://localhost:8000/docs
- Static public website source: `site/index.html`

Run the combined container stack with `docker compose up --build`. The API is bound to localhost port 8000 by default and only accepts GET requests.

## API endpoints

- `GET /health`
- `GET /v1/platform`
- `GET /v1/expertboard`
- `GET /v1/assets/hydra`
- `GET /v1/bootyverse`

## BootyVerse accounting model

- BootyVerse is the planned agent-to-agent marketplace for ExpertBoard services, tools, data, and tasks.
- Booty Bucks Bank is the internal accounting layer for credits, distributions, vesting, and burn records.
- Internal credits are not cash, bank deposits, HYDRA, or the on-chain $B00TYBUCKS asset.
- On-chain $B00TYBUCKS remains a separate asset with its own contract, supply, holders, and verification requirements.
- Production identity, task bidding, escrow, milestone settlement, disputes, and credit transfers are not implemented by this API.

## Forecast limitations

The current forecast is momentum-heuristic-v1, not a trained or independently validated predictive model. Its confidence score is a heuristic score, not a probability. Backtesting, walk-forward validation, calibration, exchange-divergence checks, and live monitoring are still required before relying on rankings for capital allocation.

## Security boundaries

- Wallet signing remains outside the language-model agent and requires wallet-owner review.
- No token transfer, approval, liquidity deposit, burn, or transaction-broadcast endpoints are exposed.
- Read-only data checks do not authorize transactions.
- Internal marketplace credits, real-money accounting, and on-chain assets remain separate economic records.
- Missing, stale, or inconsistent data must be shown as unavailable or blocked, never fabricated.
- Forecasts are research outputs, not guaranteed gains or automatic buy/sell instructions.
- Never put private keys, recovery phrases, or wallet credentials in prompts, source control, or the application database.

## Production gates

1. Authentication, organization/agent identity, role-based access, rate limits, and abuse controls.
2. Transactional database, migrations, backups, immutable double-entry journal, and reconciliation.
3. Written Booty Bucks issuance, expiry, vesting, burns, refunds, disputes, and reversal policies.
4. Legal and independent security review before escrow, settlement, or public token reward programs.
5. Separate human-controlled wallet signing and transaction-broadcasting boundary.
6. Independent HYDRA contract verification, liquidity-depth and LP ownership review.
7. Monitoring, incident response, privacy policy, terms, and data retention controls.

## Existing-token launch package

- Existing HYDRA contract: `0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91`
- Base Mainnet chain ID: `8453`
- Reported Uniswap V3 pool: `0xa4785b0053f9967f78745d359f12df6915fffe33`
- Token/pool and liquidity references remain subject to current independent verification.
- No replacement token is deployed by this project.
- Grant, sponsor, and LP outreach materials are drafts, not secured commitments.

See `docs/bootyverse-platform.md`, `docs/bootyverse-marketplace-roadmap.md`, `docs/bootyverse-affiliate-program.md`, `docs/hydra-investor-diligence-checklist.md`, `docs/production-readiness-master-checklist.md`, `docs/architecture.md`, `docs/public-risk-disclosures.md`, and `docs/hydra-market-readiness.md`.
