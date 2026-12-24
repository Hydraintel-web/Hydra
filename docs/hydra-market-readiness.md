# HYDRA Existing Token Market Readiness

**Scope:** Existing HYDRA ERC-20 at `0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91` on Base Mainnet (8453). This plan does not authorize or propose deploying a replacement token.

**Last reviewed:** 2026-12-24. Third-party market data can change and is not a substitute for direct RPC reads or an audit.

## Executive status

- The token has a tracked Uniswap V3 Base HYDRA/WETH pool at `0xa4785b0053f9967f78745d359f12df6915fffe33` (1% fee tier).
- Current public market pages show a displayed price around $0.001586, roughly 79.95M HYDRA held by the pool, and about 0.001053 WETH (approximately $1) in the pool contract.
- The same pages report less than $1 of 24-hour volume and no sells in the displayed 24-hour window.
- The displayed $126K-$129K liquidity headline is therefore not evidence of $126K-$129K of immediately available quote-side exit depth. Most of the displayed figure is the HYDRA side valued at the quoted spot price. Uniswap V3 is concentrated liquidity: raw ERC-20 balances alone do not establish active liquidity across a trade's price path. The pool's current tick, active liquidity, initialized ticks, and actual quote impact must be measured before publishing a depth figure.
- Third-party indexers report no published token source and sparse market activity. These reports are indicators, not an audit or a definitive honeypot finding.

Observed references:
- GeckoTerminal pool page: https://www.geckoterminal.com/base/pools/0xa4785b0053f9967f78745d359f12df6915fffe33
- DEX Screener pair page: https://dexscreener.com/base/0xa4785b0053f9967f78745d359f12df6915fffe33
- BaseScan token page: https://basescan.org/token/0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91
- BaseScan pool page: https://basescan.org/address/0xa4785b0053f9967f78745d359f12df6915fffe33

## Priority 0 — protect holders and establish the actual contract

1. Keep the existing contract address as the canonical HYDRA token. Do not publish a second contract as a "fix".
2. Recover the exact deployment artifact: Standard JSON compiler input, exact solc build, metadata settings, constructor arguments, and deployment transaction input.
3. The recovered Standard JSON file matches the archived repository input across its 28 embedded Solidity source files and listed compiler settings, but the corrected immutable-aware comparison still reports 72 non-immutable runtime byte differences at byte offset 4,321. This means the recovered input is not yet proven to reproduce the deployed runtime. Do not submit it to BaseScan as a verified match.
4. The recovered source's `isVerified()` flag is a project-controlled variable; it is not BaseScan source verification.
5. Previously read EIP-1967 implementation and beacon slots were zero. No standard EIP-1967 proxy was detected. Unless a custom upgrade mechanism is positively identified, treat the deployed token logic as immutable. A non-proxy contract cannot have its Solidity logic patched in place; token holders would continue using the existing address and behavior.
6. Run independent, small-value buy-and-sell tests only with the owner's informed authorization, an actual wallet holding the token, and enough quote asset to cover gas and swap output. Do not describe a read-only quote as a completed sell test.

BaseScan verification guidance: https://info.basescan.org/how-to-verify-contracts/

## Priority 1 — make the existing pool genuinely usable

1. Read pool `slot0`, active `liquidity()`, current tick, fee tier, token ordering, initialized tick ranges, and current pool balances from Base RPC.
2. Request executable quotes for both directions at multiple small trade sizes (for example $1, $5, $10, $25, $50) using a current Uniswap Quoter. Record output, price impact, and whether the route actually succeeds. A quoted route is not proof a transaction has succeeded.
3. Do not use the indexer's headline TVL as the market-depth metric. Publish quote-side depth and sell-side price impact at specific sizes.
4. If the existing pool is structurally viable, improve its active range using a transparent LP plan. Avoid creating multiple shallow pools that fragment the same limited capital.
5. Any new LP position requires both HYDRA and the quote asset (WETH or a stablecoin) in the required amounts for its price range. It also requires gas. No software change can create the quote asset.
6. Publish the LP position owner, range, fee tier, lock/custody arrangement, withdrawal rules, and any incentives. Do not claim liquidity is locked unless an independently verifiable lock or custody arrangement exists.

## Priority 2 — zero-upfront-capital funding path

If the project treasury cannot contribute quote assets, the honest routes are:

- Negotiate with an independent liquidity provider or market maker under a written agreement that discloses custody, inventory, fees, withdrawal rights, and conflicts.
- Seek a community or strategic LP contribution with explicit risk disclosure and no promised yield or guaranteed token price.
- Apply for ecosystem or liquidity programs only where the project is eligible; grants are competitive and not guaranteed.
- Use project-owned HYDRA only as the token side of a disclosed contribution. HYDRA tokens do not replace WETH/USDC needed for two-sided exit liquidity.

Do not manufacture volume, wash-trade, self-trade, create misleading TVL, promise returns, or imply a market maker has committed before a signed agreement and funded position exist.

## Priority 3 — public market distribution

### DEX discovery

The existing pair is already indexed by DEX Screener and GeckoTerminal and is available through Uniswap's Base interface. This is not equivalent to being listed on every exchange. DEX aggregators can route only where a usable pool and route exist.

- Uniswap pair: https://app.uniswap.org/explore/pools/base/0xa4785b0053f9967f78745d359f12df6915fffe33
- DEX Screener: https://dexscreener.com/base/0xa4785b0053f9967f78745d359f12df6915fffe33
- GeckoTerminal: https://www.geckoterminal.com/base/pools/0xa4785b0053f9967f78745d359f12df6915fffe33

### Token metadata

Prepare a consistent token information packet: canonical address and chain, official website, logo, description, decimals and supply evidence, social links, token distribution, contract verification status, LP position disclosure, and risk statement. Submit updates to BaseScan and supported token-information providers only when their requirements are met. Never label the token source as verified until BaseScan confirms a matching build.

### Centralized exchanges

Centralized exchange listings are separate commercial and compliance reviews. They may require legal-entity checks, token diligence, market-making capacity, liquidity, technical integration, and fees. No listing can be guaranteed, and no exchange should be represented as having approved HYDRA until it has done so in writing.

## Release gates

- [ ] Exact deployed source/build resolved, or public disclosure explicitly states source remains unverified.
- [ ] Independent contract review completed.
- [ ] ERC-20 transfers and permit behavior confirmed against deployed runtime.
- [ ] Small-value buy and sell completed and transaction hashes published.
- [ ] Pool active liquidity and executable sell-side quotes measured directly.
- [ ] LP plan funded with real quote assets and custody/withdrawal terms disclosed.
- [ ] Token metadata and official links consistent across providers.
- [ ] CEX applications submitted only with accurate disclosures; no listing claims before approval.

## Execution boundary

This document is a technical and market-readiness plan. It does not authorize wallet signing or transactions. No new token deployment, token migration, approval, swap, LP deposit, or market-maker commitment is implied. Any onchain action requires the authorized wallet holder to review and sign it.
