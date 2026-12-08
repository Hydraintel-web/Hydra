# Uniswap AI Skills Integration Plan

The Uniswap AI Skills collection is a development-time skill library for coding agents. Installing a skill does not create a production trading bot, connect a wallet, schedule trades, or grant transaction permissions.

## Skill-to-agent mapping

| Uniswap skill | HYDRA role | Intended use |
|---|---|---|
| configurator | LiquidityAgent / TradingAgent | Configure auction parameters for review |
| copy-trade | TradingAgent / SecurityAgent | Analyze wallet activity; never blindly mirror |
| dca-bot | AutomationAgent | Generate recurring-buy plans and dry-run schedules |
| deployer | BlockchainAgent / SecurityAgent | Prepare deployment artifacts for audited review |
| index-bot | PortfolioAgent | Model token baskets and rebalance proposals |
| liquidity-planner | LiquidityAgent | Model liquidity positions, fees, and risk |
| pay-with-any-token | MonetizationAgent | Design payment routing and fee accounting |
| swap-integration | TradingAgent / BlockchainAgent | Implement swap integration adapters |
| swap-planner | TradingAgent | Produce quotes and swap plans for approval |
| v4-security-foundations | SecurityAgent | Review v4 hooks and integration security |
| viem-integration | BlockchainAgent | EVM RPC and contract interaction layer |

## Integration sequence

1. Add the skills to the development environment and review their source and license.
2. Keep their instructions in the coding-agent workflow, not in the runtime agent permission system.
3. Build read-only chain and token metadata adapters.
4. Add quote and swap simulation only. Persist quote timestamp, chain, token addresses, fee tier, slippage, and source.
5. Add DCA and index-basket planning with dry-run mode, idempotent schedules, and hard spending caps.
6. Add independent security review, transaction previews, and explicit wallet-owner signing.
7. Validate on a test network with dedicated test wallets and no valuable assets.
8. Conduct a production threat model and independent review before any live use.

## Non-negotiable controls

- Never place private keys or seed phrases in prompts, environment files committed to Git, logs, or agent memory.
- Use explicit chain, token, and wallet allowlists.
- Reject unknown or proxy-upgraded contracts until reviewed.
- Never grant unlimited token approvals by default.
- Enforce per-transaction and daily limits outside the LLM.
- Expire quotes and approvals; reject stale intents.
- Protect scheduled actions against duplicate execution.
- Provide a global kill switch and auditable approval history.
- Separate planning, signing, and broadcasting into independently controlled services.

## Internal marketplace credits

Booty Bucks are internal marketplace accounting units. They must not be presented as a cryptocurrency, bank balance, deposit, or redeemable cash unless a separately reviewed legal, compliance, and payment architecture explicitly establishes that status. Marketplace credits and on-chain assets must never share a balance field.

## Current implementation status

The current foundation contains an ExpertBoard registry, local SQLite ledger, and a default-deny policy stub. It does not yet contain Uniswap SDK integration, wallet connections, token discovery, quotes, simulations, DCA execution, liquidity deployment, or blockchain transaction broadcasting.
