# HYDRA | Sentinel Command

HYDRA is a modular financial-operations and agent-orchestration foundation for Sentinel Corporation and HYDRA Advanced Intelligence Labs (H.A.I.L.). This branch adds a branded live-research command center, a transparent two-hour market-momentum ranking, read-only Base token checks, and an expanded governed ExpertBoard.

## Current capabilities

- Crimson, obsidian, and gold Streamlit command center.
- Live Binance Spot market-data adapter using public ticker and five-minute candle endpoints.
- Top-10 two-hour momentum estimates with uncertainty bands, confidence scores, volume, observed returns, and order-flow context.
- ExpertBoard registry covering orchestration, market intelligence, forecasting, technical analysis, trading research, portfolio, liquidity, risk, security, treasury, BootyVerse settlement, monetization, marketing, and audit.
- Separate read-only Base RPC inspector for the existing HYDRA contract and reported pool, including chain ID, deployed bytecode, ERC-20 metadata/supply, source-specific admin/metadata getters, pool token balances, Uniswap V3 slot0/current tick, fee tier, and active liquidity.
- Recovered project-supplied Solidity source and original Standard JSON compiler input archived under `contracts/`; corrected CI confirms a non-immutable executable runtime match, while immutable-value/deployment reconciliation and BaseScan verification remain open.
- Separate Booty Bucks and HYDRA addresses/configuration; their balances and identities are never combined.
- Zero-capital launch documentation, Base grant application draft, sponsor outreach, LP partner proposal, public risk disclosures, a MetaMask realisable-value/safe-exit runbook, and a static project landing page.
- A dedicated MetaMask Agent Wallet DEX-discovery plugin integration under integrations/metamask-agent-wallet; it is read-only and does not submit trades.
- SQLite internal ledger with decimal-safe amounts and idempotency protection.
- Explicit separation between internal Booty Bucks credits and the on-chain token.
- Default-deny transaction posture. Wallet signing and transaction broadcasting are not implemented.
- Docker deployment and GitHub Actions quality pipeline, including a separate TypeScript build workflow for the MetaMask plugin.

## Forecast limitations

The current forecast is momentum-heuristic-v1, not a trained or independently validated predictive model. It uses recent two-hour and 30-minute price movement, taker-buy ratio, volume, and realized volatility. Its confidence score is a heuristic score, not a probability. Its uncertainty band is not a stop-loss or guarantee. Backtesting, walk-forward validation, calibration, exchange-divergence checks, and live monitoring are still required before relying on the ranking for capital allocation.

## Quick start

Requires Python 3.11 or newer. Windows 11 setup instructions are in `docs/windows-setup.md`; run `scripts/setup-windows.ps1` and then `scripts/run-windows.ps1`.

    python -m venv .venv
    # Windows PowerShell: .venv\\Scripts\\Activate.ps1
    # macOS/Linux: source .venv/bin/activate
    python -m pip install -e ".[dev]"
    cp .env.example .env
    streamlit run app.py

Open http://localhost:8501.

## Configuration

    HYDRA_ENV=development
    HYDRA_DATABASE_PATH=./data/hydra.sqlite3
    HYDRA_AI_ENABLED=false
    HYDRA_CURRENCY_NAME=Booty Bucks
    HYDRA_CURRENCY_SYMBOL=BB
    HYDRA_BOOTYBUCKS_ADDRESS=0x72fe72Bd95D98383bF13A48d3B4e6E9Cd260dE7a
    HYDRA_TOKEN_ADDRESS=0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91
    HYDRA_POOL_ADDRESS=0xa4785b0053f9967f78745d359f12df6915fffe33
    HYDRA_BASE_RPC_URLS=https://mainnet.base.org,https://base-rpc.publicnode.com

Only public market-data and read-only RPC calls are used by these new adapters. Never put private keys or seed phrases in prompts, source control, or the application database.

## Security boundaries

- Wallet signing remains outside the language-model agent and requires wallet-owner review of the exact transaction.
- No trading simulation or dry-run mode is provided.
- Read-only data checks do not authorize transactions.
- Internal marketplace credits, real-money accounting, and on-chain assets remain separate economic records.
- Missing, stale, or inconsistent data must be shown as unavailable or blocked, never fabricated.
- Forecasts are research outputs, not guaranteed gains or automatic buy/sell instructions.

## Roadmap

1. Independent source/bytecode verification and full Booty Bucks holder/liquidity/locker audit.
2. Multi-exchange market feeds, news/catalyst ingestion, and data provenance.
3. Forecast backtesting, walk-forward evaluation, calibration, and model-drift alerts.
4. Portfolio import and reconciliation with explicit data-source coverage.
5. Human approval service and independently controlled wallet-signing boundary.
6. Audited BootyVerse escrow, milestone settlement, credit lifecycle, and on-chain reconciliation.
7. Production authentication, role-based access, durable queues, database migrations, backups, monitoring, and incident response.

## Zero-capital launch package

- Launch plan: `docs/zero-capital-launch.md`
- Base funding application draft: `docs/base-builder-grant-application.md`
- Gas sponsorship outreach: `docs/sponsor-outreach.md`
- Liquidity partner proposal: `docs/liquidity-partner-proposal.md`
- Public risk disclosures: `docs/public-risk-disclosures.md`
- Current market snapshot and liquidity asymmetry warning: `docs/current-market-snapshot-2026-12-23.md`
- Existing token source recovery, static findings, and repairability gates: `docs/existing-token-repair-status.md`
- Recovered project-supplied Solidity and original Standard JSON input: `contracts/reference/HydraToken.sol` and `contracts/verification/HYDRA_STANDARD_JSON_INPUT.json`
- Static public landing page: `site/index.html`
- MetaMask Agent Wallet market discovery integration: `integrations/metamask-agent-wallet/`
- Windows 11 setup guide and PowerShell scripts: `docs/windows-setup.md`, `scripts/setup-windows.ps1`, and `scripts/run-windows.ps1`

All grant, sponsor, and LP materials are drafts, not submitted applications or secured commitments. The public landing page labels the existing contract as project-supplied pending independent verification.

## Important launch limits

The existing HYDRA contract address is preserved. No replacement token is deployed by this branch. The Base inspector is read-only. The MetaMask plugin searches public DEX market data only; any actual swap must use the wallet's native approval and signing flow under the user's explicit authorization. No simulation or dry-run trading mode is included. A zero founder budget does not create gas or liquidity: mainnet actions require a sponsor, and a public pool requires real paired assets from a willing liquidity provider.

See Architecture, Security, and Uniswap AI Skills integration plan. AI features remain disabled by default.
