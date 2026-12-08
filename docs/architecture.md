# HYDRA Architecture

## Design principles

1. Separate strategy from execution. Agents may research, plan, and simulate; they do not sign or broadcast transactions.
2. Fail closed. Missing configuration, unknown chains, unsupported actions, and uncertain risk must block execution.
3. Treat all external data as untrusted. Validate market data, token metadata, wallet input, and tool output at boundaries.
4. Keep a durable audit trail. Financial and marketplace events must be traceable to a source and an idempotent event identifier.
5. Distinguish economic domains. Real-money accounting, on-chain assets, and internal marketplace credits are separate ledgers.

## Logical components

- Streamlit operations UI: current human-facing dashboard.
- ExpertBoard registry: declares agent responsibilities and permitted planning/research actions.
- Orchestrator: future LangGraph workflow layer for routing tasks, collecting expert reviews, and enforcing approval states.
- Data adapters: future read-only exchange, wallet, market, and accounting connectors.
- Ledger: SQLite prototype for local development; production deployment requires a transactional database, migrations, backups, and access controls.
- Safety policy: default-deny transaction-intent evaluator. It is not a signing service.
- Wallet boundary: future independent wallet provider or hardware-wallet flow where the owner reviews and signs the exact transaction.

## Agent responsibility boundaries

| Agent | Responsibility | Must not do |
|---|---|---|
| ChiefOrchestrator | Route tasks and coordinate reviews | Override approval gates |
| TradingAgent | Research and simulate trades | Sign or broadcast |
| PortfolioAgent | Reconcile holdings and exposures | Invent balances or returns |
| LiquidityAgent | Model LP positions and fee scenarios | Deploy positions autonomously |
| AutomationAgent | Plan recurring jobs and previews | Run unapproved recurring transfers |
| SecurityAgent | Review contracts, tokens, and intents | Self-approve a blocked transaction |
| MonetizationAgent | Measure revenue and costs | Treat internal credits as cash |
| MarketingAgent | Plan acquisition and retention | Access financial credentials |

## Future transaction lifecycle

1. Agent proposes a typed intent with chain, wallet, assets, amount, and expiry.
2. Data adapters resolve trusted token metadata and obtain a fresh quote.
3. Simulation and security checks evaluate slippage, price impact, approvals, limits, and contract risk.
4. SecurityAgent reviews and may block. It cannot approve its own block.
5. A human sees the exact chain, wallet, token addresses, amounts, fees, minimum received, and expiry.
6. The wallet owner signs using a separate wallet interface.
7. A broadcaster submits only the signed transaction.
8. A receipt watcher reconciles final status and writes an immutable audit event.
9. Reconciliation checks wallet balances and accounting entries.

This lifecycle is a target design, not implemented functionality. The current release stops before signing and broadcasting.

## Deployment evolution

- Local development: Streamlit + SQLite.
- Staging: containerized application, managed relational database, secret manager, observability, and test wallets.
- Production: reviewed infrastructure, authentication, role-based access, durable queues, database migrations, backups, alerting, disaster recovery, and independently controlled signing.
