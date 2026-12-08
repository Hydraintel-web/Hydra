# HYDRA | Sentinel

HYDRA is a modular financial operations and agent-orchestration foundation. This release establishes a secure application shell, ExpertBoard registry, append-only internal ledger, and fail-closed transaction policy.

## Current capabilities

- Crimson, black, and gold Streamlit dashboard.
- ExpertBoard registry for orchestration, trading research, portfolio, liquidity, automation, security, monetization, and marketing.
- SQLite ledger with decimal-safe amounts and idempotency protection.
- Default-deny transaction policy. Live execution is deliberately not implemented.
- Docker deployment using a non-root user, read-only container filesystem, dropped Linux capabilities, and persistent database volume.
- GitHub Actions lint and test pipeline.
- Security policy and architecture documentation.

## Quick start

Requires Python 3.11 or newer.

    python -m venv .venv
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    # macOS/Linux: source .venv/bin/activate
    python -m pip install -e ".[dev]"
    cp .env.example .env
    streamlit run app.py

Open http://localhost:8501.

## Docker

    cp .env.example .env
    docker compose up --build -d
    docker compose logs -f hydra

## Documentation

- [Architecture](docs/architecture.md)
- [Uniswap AI Skills integration plan](docs/uniswap-integration.md)
- [Security policy](SECURITY.md)

## Security boundaries

- Never put private keys or seed phrases in prompts, source control, or the application database.
- Wallet signing must remain outside the language-model agent and require wallet-owner authorization.
- Transaction evaluation defaults to deny. Even a policy-approved intent is not executable in this release.
- Before live integration: use chain/token/wallet allowlists, quote and simulation checks, per-trade and daily caps, approval expiry, replay protection, monitoring, and an emergency stop.
- Booty Bucks is an internal marketplace accounting unit only, not cash, a deposit, or a transferable on-chain asset.
- Financial figures must come from connected accounts or explicitly entered and labeled. No fabricated balances or returns.

## Roadmap

1. Repository foundation and tests.
2. Read-only market data adapters and portfolio import/reconciliation.
3. Uniswap quote/swap simulation and v4 security review.
4. Human approval service and wallet-signing boundary.
5. DCA and liquidity planning in simulation, then testnet validation.
6. Marketplace metering, commission accounting, and audited credit lifecycle.
7. Production readiness review, monitoring, backups, and controlled rollout.

See .env.example for configuration. AI features are disabled by default. Never commit .env or provider credentials. See LICENSE for license terms.
