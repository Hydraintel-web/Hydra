# HYDRA Existing Token Market Readiness

**Scope:** Existing HYDRA ERC-20 at `0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91` on Base Mainnet (8453). This plan does not authorize or propose deploying a replacement token.

**Last reviewed:** 2026-12-24. Third-party market data can change and is not a substitute for direct RPC reads or an audit.

## Executive status

- The existing token has a tracked Uniswap V3 Base HYDRA/WETH pool at `0xa4785b0053f9967f78745d359f12df6915fffe33` (1% fee tier).
- The latest GitHub Actions bytecode-verification run completed successfully. It compiled the archived Standard JSON input with Solidity 0.8.24, optimizer enabled (200 runs), Shanghai target, and compared 9,264-byte expected and deployed runtimes.
- The corrected comparison masked 8 compiler-declared immutable-reference ranges and found a **non-immutable executable runtime match**. This is stronger evidence than the earlier failed comparison, which used an incorrect immutable substitution. It is not complete exact-bytecode verification: the immutable values still need to be validated against constructor/deployment facts, and metadata/exact build provenance still needs review.
- The successful comparison is not a BaseScan verification badge, independent security audit, or proof that every source-level interpretation is correct. Do not claim those things.
- The latest market-indexer snapshot reviewed on 2026-12-24 reported approximately 79.95M HYDRA and about 0.001053 WETH in the pool, under $1 of 24-hour volume, and zero sells in the displayed period. Public indexers displayed a much larger headline liquidity number. This does not establish usable exit depth. Refresh chain state and quote routes before publishing live market figures.
- Uniswap V3 is concentrated liquidity. Raw ERC-20 balances do not establish liquidity available at the current tick or across a trade's price path. Direct pool state, initialized tick ranges, position NFTs, and executable quotes remain required.

Observed references:
- GeckoTerminal: https://www.geckoterminal.com/base/pools/0xa4785b0053f9967f78745d359f12df6915fffe33
- DEX Screener: https://dexscreener.com/base/0xa4785b0053f9967f78745d359f12df6915fffe33
- BaseScan token: https://basescan.org/token/0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91
- BaseScan pool: https://basescan.org/address/0xa4785b0053f9967f78745d359f12df6915fffe33

## Priority 0 — verify and protect the existing contract

1. Keep the existing token address as the canonical HYDRA token. Do not deploy a replacement as a purported repair.
2. Preserve the recovered Standard JSON compiler input and source archive.
3. Record the successful non-immutable runtime comparison as a positive verification milestone, not as exact source verification. The run compared 9,264-byte runtimes and excluded 8 immutable-reference ranges.
4. Validate every immutable value against the deployment transaction, constructor arguments, and compiler output. Recover the transaction hash and confirm creator and constructor input.
5. Submit source to BaseScan only after the exact compiler settings, constructor arguments, immutable values, and metadata behavior have been reconciled and the deployed source match is independently established.
6. The project-controlled `isVerified()` flag is not BaseScan source verification.
7. The EIP-1967 implementation and beacon slots were previously read as zero. No standard EIP-1967 proxy was detected; custom upgrade patterns have not been ruled out. Do not promise an in-place logic repair unless a real upgrade path is positively identified.
8. Independent small-value buy-and-sell tests require the owner's informed authorization, an actual wallet holding HYDRA, quote assets, and gas. A read-only quote is not a completed transaction test.

## Priority 1 — establish real pool depth

1. Read pool `slot0`, active `liquidity()`, current tick, fee tier, token ordering, initialized tick ranges, and actual token balances from Base RPC.
2. Inspect Uniswap V3 position NFT(s), owner(s), tick ranges, liquidity, and any verifiable lock/custody arrangement.
3. Obtain current Quoter outputs for both directions at several sizes (for example $1, $5, $10, $25, and $50). Record expected output, price impact, and route availability. A quote is not proof a swap succeeded.
4. Publish quote-side depth and sell-side price impact at stated sizes. Do not use indexer headline TVL as the market-depth metric.
5. Prefer improving the existing pool if it is structurally viable. Avoid creating another shallow pool that fragments scarce capital.
6. A new active V3 position generally needs both HYDRA and WETH at the current price range, plus Base gas. Software cannot create WETH.
7. Publish LP owner, price range, fee tier, custody/withdrawal terms, and any incentives. Never call liquidity locked without independently verifiable evidence.

## Priority 2 — zero-upfront-capital funding routes

The project has stated that it has no upfront liquidity budget. Therefore, do not claim that the project can self-fund a meaningful WETH position.

- **Strategic liquidity provider:** Seek an independent LP or market maker under a written agreement covering inventory, custody, fees, withdrawal rights, duration, reporting, and conflicts.
- **Community LP campaign:** Invite voluntary contributions only with clear ownership, withdrawal, risk, and governance terms. Do not promise yield or token appreciation.
- **Base Builder Grants:** Base's official builder page currently says Season 3 is coming soon, with grants up to $5,000 for selected teams and a focus including agent commerce/x402, payments, lending, tokenized assets, prediction markets, and token launch infrastructure. This is a product-builder grant, not a direct HYDRA/WETH liquidity subsidy. Build and demonstrate a real Base application before applying. https://www.base.org/builders
- **Base Batches:** The 004 application window shown by Base closed in September 2026. It offered selected early-stage teams a $100,000 investment offer, subject to diligence, for companies building trading, payments, agents, financing, and asset issuance products. Track future cohorts; do not describe the closed cohort as open. https://www.base.org/batches
- **Uniswap Foundation:** Its grants support ecosystem, tooling, research, governance, and security work. The public grants material does not establish a general direct liquidity grant for an existing token pool. Apply only with a qualifying product or protocol contribution. https://www.uniswapfoundation.org/grants

Never manufacture volume, wash-trade, self-trade, promise returns, or imply a market maker or grant has committed before written approval and funded assets exist.

## Priority 3 — credible market distribution

### Existing DEX discovery

The pair is already indexed by DEX Screener and GeckoTerminal and can be opened through Uniswap's Base interface. This is not equivalent to listing on every exchange. Aggregators can route only where a usable pool and route exist.

- Uniswap: https://app.uniswap.org/explore/pools/base/0xa4785b0053f9967f78745d359f12df6915fffe33
- DEX Screener: https://dexscreener.com/base/0xa4785b0053f9967f78745d359f12df6915fffe33
- GeckoTerminal: https://www.geckoterminal.com/base/pools/0xa4785b0053f9967f78745d359f12df6915fffe33

### Public token information packet

Prepare consistent evidence for the canonical chain and address, official site, logo, description, decimals and supply, social links, token distribution, verification status, LP disclosures, and risk statement. Do not publish allocations until reconciled against on-chain transfers and balances.

### Centralized exchanges

CEX listings are separate commercial, technical, legal, and compliance reviews. They may require a legal entity, due diligence, liquidity, market-making capacity, integration work, and fees. No listing is guaranteed. Do not claim approval without written confirmation.

## Release gates

- [ ] Immutable values and deployment constructor facts reconciled.
- [ ] BaseScan source verification completed or clearly disclosed as pending.
- [ ] Independent contract review completed.
- [ ] ERC-20 transfer and permit behavior confirmed against deployed runtime.
- [ ] Small-value buy and sell completed with transaction hashes published.
- [ ] Active pool liquidity, LP position ownership/ranges, and sell-side quotes measured.
- [ ] LP funding secured with real quote assets and custody/withdrawal terms disclosed.
- [ ] Token metadata and official links consistent across providers.
- [ ] CEX applications submitted only with accurate disclosures.

## Execution boundary

This is a technical and market-readiness plan. It does not authorize wallet signing or transactions. No token deployment, migration, approval, swap, LP deposit, or market-maker commitment is implied. Every on-chain action requires the authorized wallet holder to review and sign it.
