# HYDRA Architecture

## Design principles

1. Separate strategy, research, approval, signing, and broadcasting.
2. Fail closed when configuration, chain identity, data freshness, permissions, or risk state cannot be verified.
3. Treat all external data and agent outputs as untrusted until validated and attributed.
4. Keep durable audit trails with source, timestamp, model version, and idempotent event identifiers.
5. Separate real-money accounting, on-chain assets, and internal marketplace credits.
6. Do not present estimates as realized returns or internal credits as cash.

## Logical components

- Streamlit command center: branded human-facing operations UI.
- Market adapter: read-only Binance Spot ticker and five-minute candle retrieval.
- Forecast engine: transparent momentum heuristic with uncertainty bands and ranking score.
- ExpertBoard: governed specialist registry for market intelligence, forecasting, technical analysis, trading research, portfolio, liquidity, risk, security, treasury, settlement, monetization, marketing, and audit.
- HYDRA Base verifier: read-only RPC checks for Base chain ID, existing HYDRA contract bytecode, ERC-20 metadata/supply, and reported pool token identities/fee/active-liquidity metadata.
- Booty Bucks verifier: separate read-only adapter and address configuration. Booty Bucks internal credits, its token reference, and HYDRA token balances must never be conflated.
- Ledger: SQLite prototype; production requires a transactional database, migrations, backups, and access controls.
- Safety policy: default-deny approval boundary. It is not a signing service.
- Wallet boundary: future independent wallet provider or hardware-wallet flow where the owner reviews and signs the exact transaction.

## Forecasting

The momentum-heuristic-v1 model ranks liquid USDT spot pairs using:
- observed two-hour return from 24 five-minute candles;
- observed 30-minute return;
- taker-buy quote-volume ratio;
- quote volume and trade count;
- realized short-horizon volatility.

The model applies momentum decay, volatility uncertainty bands, and a risk penalty. The confidence score is a heuristic score, not a statistical probability. The model is not yet backtested or calibrated and must not be described as an AI model with proven predictive accuracy. Production forecasting requires historical data storage, walk-forward backtests, slippage-aware benchmarks, calibration, model-drift alerts, and independent evaluation.

## HYDRA contract and pool verification

The dedicated HYDRA inspector reads Base chain ID, token and pool bytecode presence, ERC-20 name/symbol/decimals/totalSupply, and pool token0/token1/fee/active liquidity where the reported pool exposes the expected interface. It does not establish explorer source verification, bytecode equivalence, token ownership or admin permissions, LP position ownership, lock status, USD TVL, or buy/sell execution. The default HYDRA token and pool addresses are project-provided references until the live inspection returns matching evidence. The source-verification field remains NOT_CHECKED because JSON-RPC bytecode presence is not explorer verification.

## Booty Bucks verification

The Base verifier confirms only the configured chain ID, deployed bytecode, and basic ERC-20 reads. It does not independently verify published source code, bytecode equivalence, token-holder concentration, pool reserves, liquidity-lock ownership/expiry, admin authority, fee behavior, or marketplace escrow. Those checks require separate explorer/indexer evidence and contract-specific review. A token name or symbol is not a unique identity; the chain and exact contract address are authoritative.

## Agent responsibility boundaries

| Agent | Responsibility | Must not do |
|---|---|---|
| ChiefOrchestrator | Route work and coordinate reviews | Override approval gates |
| MarketIntelligenceAgent | Collect market data and catalysts | Invent quotes or catalysts |
| ForecastingAgent | Produce bounded estimates and uncertainty | Claim guaranteed gains |
| TechnicalAnalysisAgent | Analyze trend, volume, and volatility | Treat indicators as certainty |
| TradingAgent | Create evidence-backed trade intents | Sign or broadcast |
| PortfolioAgent | Reconcile holdings and exposures | Invent balances or returns |
| LiquidityAgent | Review pool depth and slippage | Deploy positions autonomously |
| RiskAgent | Enforce limits and recommend halts | Override a hard block |
| SecurityAgent | Review contracts and transaction risk | Self-approve its own block |
| TreasuryAgent | Reconcile reserves and cash flows | Treat credits as cash |
| BootyVerseSettlementAgent | Audit settlement and internal credits | Claim unimplemented escrow is live |
| MonetizationAgent | Measure revenue and costs | Book forecasts as realized income |
| MarketingAgent | Plan acquisition and retention | Access financial credentials |
| AuditorAgent | Check provenance and decision trails | Rewrite source evidence |

## Future transaction lifecycle

1. Agent proposes a typed intent with chain, wallet, assets, amount, and expiry.
2. Read-only adapters resolve token metadata, current market data, and a fresh quote.
3. Risk and security policy validate limits, slippage, approvals, contract identity, and data freshness.
4. SecurityAgent may block; it cannot approve its own block.
5. A human reviews the exact chain, wallet, token addresses, amounts, fees, minimum received, and expiry.
6. The wallet owner signs through a separate wallet interface.
7. A separately controlled broadcaster submits only the signed transaction.
8. A receipt watcher reconciles final chain status and writes an audit event.
9. Reconciliation checks wallet balances and accounting entries.

This lifecycle is a target design, not implemented functionality. The current release stops before signing and broadcasting.

## Deployment evolution

- Local: Streamlit + SQLite.
- Staging: containerized app, managed relational database, secret manager, observability, and controlled test wallets.
- Production: reviewed infrastructure, authentication, role-based access, durable queues, migrations, backups, alerting, disaster recovery, independent signing, and incident response.
