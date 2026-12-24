# Existing HYDRA Token Repair and Verification Record

**Target:** Base Mainnet, chain ID 8453  
**Token:** 0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91  
**Tracked pool:** 0xa4785b0053f9967f78745d359f12df6915fffe33

## Scope

This work targets the existing HYDRA token. It does not deploy a replacement, migrate holders, submit a transaction, approve a spender, or add liquidity.

Recovered project-supplied materials are archived at:
- contracts/reference/HydraToken.sol
- contracts/verification/HYDRA_STANDARD_JSON_INPUT.json

## Compiler input and bytecode comparison

The archived Standard JSON input contains 28 embedded Solidity source files. The repository archive matches those source contents. The listed settings are Solidity 0.8.24, optimizer enabled with 200 runs, and Shanghai EVM target.

The corrected GitHub Actions run on commit 5de3b5a02e5c38ebfb71d0a28d9183362b8a26f8 completed successfully:
- Expected runtime: 9,264 bytes.
- Deployed runtime: 9,264 bytes.
- Compiler-declared immutable-reference ranges excluded: 8.
- Result: **NON-IMMUTABLE EXECUTABLE RUNTIME MATCH**.

The earlier 72-byte mismatch result is withdrawn. It came from a defective comparison that substituted one address into all immutable ranges. The corrected verifier masks only the compiler-declared immutable ranges on both expected and deployed bytecode.

This result is meaningful evidence that the executable runtime outside the immutable ranges matches. It is not full exact-bytecode verification because immutable values are excluded and still need validation against the deployment transaction and constructor arguments. It is not a BaseScan source-verification badge, a security audit, or proof of every source-level semantic claim. Do not claim exact verification until the remaining provenance and immutable checks are completed.

The verifier's EIP-1967 implementation and beacon slot reads were both zero. No standard EIP-1967 proxy or beacon was detected. This does not rule out every custom upgrade mechanism. Until another upgrade path is positively identified, do not promise an in-place logic repair.

## Recovered source configuration

- Solidity compiler target: 0.8.24
- EVM target: shanghai
- Optimizer: enabled, 200 runs
- OpenZeppelin imports: embedded in the supplied Standard JSON input
- Constructor parameters in the recovered source: name, symbol, treasury address, image, metadata, context

The original deployment transaction hash, exact constructor input, and immutable values have not yet been independently reconciled. Recover them before submitting source to BaseScan.

## Source-level review observations

The following are observations about the recovered source, now supported by a non-immutable runtime match but still subject to immutable/provenance reconciliation:

- The source declares a 100,000,000 token maximum supply and mints the genesis amount to the constructor treasury.
- It exposes no public/external mint function.
- The source includes ERC-20 burn functionality.
- It does not define transfer tax, pause, blacklist, or owner-controlled arbitrary transfer functions.
- Metadata/admin methods include admin handoff and metadata/image updates, with an irreversible metadata lock.
- The source's `isVerified()` value is project-controlled and does not establish BaseScan source verification or an independent audit.

Do not state token allocations as fact until balances and transfer history are reconciled. An 80M/20M split is not enforced merely by the source code.

## Read-only inspector

The HYDRA dashboard reads:
- Base chain ID and token/pool bytecode presence.
- ERC-20 name, symbol, decimals, and total supply.
- Recovered-source getter selectors, clearly labeled as source-derived.
- Current/original admin values and balances where available.
- Pool token ordering and token balances.
- Uniswap V3 fee tier, active liquidity, slot0 price, current tick, and related pool metadata.
- Third-party DEX Screener market data, kept separate from direct chain reads.

The inspector is read-only. A successful selector response does not prove source verification, LP NFT ownership, liquidity lock, or executable exit depth.

## Pool and liquidity status

A dated third-party market snapshot showed a highly one-sided reserve picture: roughly 79.95M HYDRA and about 0.001053 WETH, alongside under $1 of reported 24-hour volume and no sells in the displayed window. Indexer headline liquidity is not a reliable measure of usable exit depth for a concentrated-liquidity pool.

Before any liquidity claim:
1. Read current pool slot0 and active liquidity directly from Base RPC.
2. Inspect initialized tick ranges and LP position NFT ownership.
3. Obtain current Quoter outputs for both buy and sell directions at disclosed trade sizes.
4. Distinguish quotes from completed swaps.
5. Obtain real WETH/USDC and gas from a willing LP before promising a funded position.

## Funding and market-development route

With no project-funded quote asset, viable paths are:
- Independent LP/market-maker agreement with transparent custody, inventory, fees, and withdrawal terms.
- Voluntary community LP contribution with explicit risk and ownership terms.
- Build a real Base product and pursue relevant Base Builder Grant cohorts. Current official page says Season 3 is coming soon and focuses on product categories; it is not a direct liquidity subsidy.
- Track future Base Batches cohorts; the published 004 application period is closed.
- Pursue Uniswap Foundation grants only for a qualifying ecosystem/tooling/security/research contribution, not as an assumed direct pool-liquidity grant.

## Release gates

1. Recover deployment transaction hash and constructor arguments.
2. Validate all immutable values against compiler output and deployment facts.
3. Complete exact source verification on BaseScan.
4. Reconcile supply, holder balances, burns, and treasury distribution.
5. Confirm admin authority and metadata lock state.
6. Inspect all relevant Uniswap V3 LP NFTs, owners, ranges, and lock/custody status.
7. Obtain independent buy and sell quotes at meaningful sizes.
8. Complete informed, owner-authorized small-value buy and sell tests before claiming successful live trading.
9. Fund the existing pool with real quote assets under disclosed terms.

## Prohibited shortcuts

- Do not deploy a second token under the HYDRA identity.
- Do not upload source to BaseScan before the exact build and constructor data are reconciled.
- Do not equate `isVerified() == true` with explorer verification.
- Do not call headline pool USD value usable exit liquidity.
- Do not claim allocations without balance and transfer evidence.
- Do not request or expose seed phrases or private keys.
- Do not sign or broadcast a transaction without explicit wallet-holder authorization.
