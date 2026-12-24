# HYDRA MetaMask — Realizable Value and Safe Exit Runbook

**Purpose:** Help the holder inspect the displayed value of an existing HYDRA balance and determine whether it can actually be exchanged. This document does not promise a sale price or authorize transactions.

## Canonical asset

- Network: Base Mainnet (chain ID 8453)
- HYDRA token: `0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91`
- Existing Uniswap V3 HYDRA/WETH pool: `0xa4785b0053f9967f78745d359f12df6915fffe33`
- Pool fee tier: 1%
- User-reported wallet balance: 20,000,000 HYDRA
- User-reported MetaMask displayed value: approximately $32,000

## Critical distinction: displayed value is not cash value

At a displayed spot price of $0.00160 per HYDRA, 20,000,000 HYDRA has a simple mark-to-market calculation of approximately $32,000. This multiplication does **not** prove that a buyer exists for 20 million tokens at that price, or that a swap can return $32,000.

A DEX pool's quoted spot price is the marginal price for a tiny trade at the current pool state. A large sale moves the price along the pool curve and can incur severe price impact. The amount actually received depends on executable liquidity across the full trade path, fees, price impact, routing, and gas.

A public DEX Screener snapshot reviewed 2026-12-24 showed approximately:
- HYDRA spot display: about $0.001610
- Pool HYDRA balance: about 79.95 million
- Pool WETH balance: about 0.0004271 WETH (displayed as less than $1)
- 24-hour volume: $0 in the displayed snapshot
- No sells in the displayed 24-hour window

GeckoTerminal displayed a similarly one-sided pool and very low volume. Indexer values change and are not direct execution quotes. References:
- https://dexscreener.com/base/0xa4785b0053f9967f78745d359f12df6915fffe33
- https://www.geckoterminal.com/base/pools/0xa4785b0053f9967f78745d359f12df6915fffe33

The WETH balance is a warning that the apparent $32,000 wallet valuation is not presently demonstrated as realizable cash. Uniswap V3 is concentrated liquidity, so pool token balances alone do not prove active depth; current tick ranges and executable quotes must be inspected.

## MetaMask inspection steps — no transaction

1. Open MetaMask from the official extension/app. Never follow a wallet connection or support link sent by an unsolicited message.
2. Confirm the selected network is **Base Mainnet**.
3. Open HYDRA and confirm its contract address is exactly `0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91`. A matching ticker or logo is not enough.
4. Open the token's details and confirm the public wallet address and on-chain token balance on BaseScan:
   https://basescan.org/token/0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91
5. Open the existing pool page:
   https://app.uniswap.org/explore/pools/base/0xa4785b0053f9967f78745d359f12df6915fffe33
6. In MetaMask, use **Swap** and select HYDRA as the token to sell and WETH (or another supported output token) on Base as the receive asset. If needed, import HYDRA only by its exact contract address.
7. Request a quote for a very small amount only. Review the exact output, route, price impact, fees, and gas. A quote is not a completed sale and can expire.
8. Do not proceed if the quote is missing, output is unexpectedly tiny, price impact is extreme, the route is unfamiliar, the app requests an unrelated approval, or the quote does not use the canonical token.
9. Do not increase slippage just to force a trade through. Slippage tolerance is not a way to create liquidity; it permits execution at a worse price.
10. Never approve an unlimited allowance when a smaller exact allowance is available. Review the spender address and revoke unnecessary allowances through a trusted allowance manager.

MetaMask's own guide explains that Swaps aggregates quotes and does not itself provide liquidity or guarantee a trade: https://support.metamask.com/trade/swap/user-guide-swaps

## Zero-budget limitation

A normal Base transaction needs ETH for network gas. If the wallet has no Base ETH, a standard swap may not be executable. MetaMask advertises gasless swaps for eligible smart-account setups on supported networks, but eligibility and the live quote must be shown in MetaMask itself. Do not assume gasless support will solve missing liquidity or produce a sell route:
https://support.metamask.com/manage-crypto/move-crypto/swap/gasless-swaps

Do not send HYDRA to another wallet, a stranger, a supposed liquidity agent, or a website claiming to unlock the displayed balance. Do not pay an upfront "release", "tax", "verification", or "liquidity unlock" fee. Never share a seed phrase, private key, QR recovery export, or remote desktop access.

## What a valid sellability report must contain

Before any material sale, obtain a fresh quote and record:
- Timestamp and Base block number.
- Exact token contract and wallet balance.
- Input amount in HYDRA.
- Output token and exact output amount.
- Route and pool addresses.
- Price impact and all fees.
- Gas estimate and who pays it.
- Minimum output after slippage.
- Quote expiry and whether route simulation succeeded.
- For an actual sale, transaction hash and confirmed output received.

A displayed wallet valuation, spot price, liquidity headline, or token balance is not a substitute for this report.

## Position sizing and execution

Do not submit the entire 20,000,000 HYDRA balance as a first transaction. First establish that a small quote is executable and economically meaningful. If a real small sale is later considered, the wallet owner must independently review the exact amount, minimum output, spender, route, and gas in MetaMask before signing. A small test transaction still incurs risk and may consume gas; no test transaction is performed by this repository.

If the route cannot return a meaningful quote, stop. The next step is not higher slippage or a different random website. It is an independently verified liquidity-provider arrangement, using real WETH/USDC and transparent terms, or accepting that the balance cannot currently be converted at the displayed valuation.

## Project status and safety boundaries

- The repository's corrected CI comparison found a non-immutable executable runtime match, with eight immutable-reference ranges excluded. Immutable values and deployment provenance still need reconciliation.
- This is not full exact-bytecode verification, BaseScan source verification, or an independent security audit.
- No wallet connection, signing, approval, swap, LP deposit, or token transfer is performed by this guide.
- No $32,000 redemption, buyback, market-maker commitment, or grant award is promised.
