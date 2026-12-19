# Uniswap AI Skills Integration Plan

The Uniswap AI Skills collection is a development-time skill library for coding agents. Installing a skill does not create a production trading system, connect a wallet, schedule transactions, or grant transaction permissions.

## Skill-to-agent mapping

| Uniswap skill | HYDRA role | Intended use |
|---|---|---|
| configurator | LiquidityAgent / TradingAgent | Configure auction parameters for human review |
| copy-trade | TradingAgent / SecurityAgent | Analyze public wallet activity; never blindly mirror |
| dca-bot | AutomationAgent | Manage approved recurring execution schedules |
| deployer | BlockchainAgent / SecurityAgent | Prepare deployment artifacts for audited review |
| index-bot | PortfolioAgent | Analyze token baskets and allocation changes |
| liquidity-planner | LiquidityAgent | Analyze pool positions, fees, and liquidity risk |
| pay-with-any-token | MonetizationAgent | Design payment routing and fee accounting |
| swap-integration | TradingAgent / BlockchainAgent | Implement live swap integration adapters |
| swap-planner | TradingAgent | Obtain fresh quotes and prepare typed transaction intents |
| v4-security-foundations | SecurityAgent | Review v4 hooks and integration security |
| viem-integration | BlockchainAgent | EVM RPC and contract interaction layer |

## Integration sequence

1. Add the skills to the development environment and review their source and license.
2. Keep skill instructions in the coding-agent workflow, not in the runtime agent permission system.
3. Build read-only chain, token metadata, and pool adapters.
4. Add live quote retrieval with source timestamp, chain, token addresses, fee tier, slippage bounds, and source provenance.
5. Add recurring execution schedules with idempotency, explicit owner approval, spending caps, and expiry.
6. Add independent security review and a separate wallet-owner signing boundary.
7. Validate application code through ordinary software unit tests, static analysis, and security review. Do not add transaction simulation or dry-run modes.
8. Conduct a production threat model and independent review before any live use.

## Non-negotiable controls

- Never place private keys or seed phrases in prompts, committed environment files, logs, or agent memory.
- Use explicit chain, token, and wallet allowlists.
- Reject unknown or proxy-upgraded contracts until reviewed.
- Never grant unlimited token approvals by default.
- Enforce per-transaction and daily limits outside the LLM.
- Expire quotes and approvals; reject stale intents.
- Protect scheduled actions against duplicate execution.
- Provide a global emergency halt and auditable approval history.
- Separate planning, signing, and broadcasting into independently controlled services.
- A failed safety check blocks a transaction; it is not bypassed or represented as a successful action.

## Internal marketplace credits

Booty Bucks internal marketplace credits are accounting units. They must not be presented as a cryptocurrency, bank balance, deposit, or redeemable cash unless a separately reviewed legal, compliance, and payment architecture explicitly establishes that status. Marketplace credits and on-chain assets must never share a balance field.

## Current implementation status

The current foundation contains an ExpertBoard registry, local SQLite ledger, live read-only market research, a read-only Base token verifier, and a default-deny execution boundary. It does not yet contain Uniswap SDK execution, wallet connections, transaction signing, DCA broadcasting, liquidity deployment, or blockchain transaction broadcasting.
