# HYDRA Public-Market Trading with MetaMask Agent Wallet

## Purpose

Use MetaMask Agent Wallet as the transaction and signing boundary for real public crypto-market operations. HYDRA agents may discover markets, compare data, calculate risk, and prepare orders. MetaMask handles wallet authentication, quoting, transaction policy, signing, and submission.

This skill covers public crypto markets: EVM spot swaps and bridges, Hyperliquid perpetuals, and Polymarket prediction-market orders. It does not provide access to NYSE/Nasdaq equities or a traditional brokerage account.

## Non-negotiable execution rules

- Never assume the CLI is installed, authenticated, initialized, funded, or connected to the intended wallet.
- Never choose the sign-in method, wallet mode, or trading mode for the user.
- Before any signing or order command, show the exact asset/market, side, size, chain or venue, order type, price or slippage, fees when known, and worst-case exposure. Obtain an explicit yes for that specific order.
- Do not execute a trade because an AI agent, ExpertBoard vote, market signal, or automated strategy recommends it. Human approval is the final gate.
- Never request, read, store, display, or log a seed phrase, private key, password, or CLI token. Do not pass secrets on command lines.
- Do not bypass MetaMask policy checks, MFA, allowlists, transaction scanning, or outflow limits.
- Do not retry a transaction after a timeout or pending response until its original job or request status has been checked.
- Treat DEX market-data search results as discovery data, not an executable quote. Verify the token contract, network, liquidity, and route using MetaMask immediately before trading.

## Readiness checks

Run these once at the start of a trading session, in this order:

~~~bash
mm --version
npm view @metamask/agent-wallet version
mm doctor
~~~

Do not run trading or wallet-operation commands until `mm doctor` reports both `authenticated: true` and `initialized: true`. The documented current Node requirement is Node.js 22.18 or later.

If initialization is required, first show existing wallets with `mm wallet list`. Ask the user which sign-in method to use, whether to use server-wallet or bring-your-own-wallet mode, and whether to use Guard Mode or Beast Mode. Pass only the user's explicit choices to `mm login` and `mm init`. Prefer Guard Mode unless the user explicitly chooses otherwise; explain the trade-off first.

After login or wallet switching, display `mm wallet address` and the active trading mode and have the user verify the address.

## Live DEX spot swaps

1. Read supported chains with `mm chains list`.
2. Resolve both tokens on the chosen chain with `mm token list search <TOKEN> --chain-ids <CHAIN_ID>`. Use verified contract addresses when ambiguity exists; a ticker alone is not an asset identity.
3. Check wallet balances and current market prices. Confirm the source token balance is sufficient.
4. Request ranked live routes:

~~~bash
mm swap quote --from <TOKEN_ADDRESS_OR_SYMBOL> --to <TOKEN_ADDRESS_OR_SYMBOL> --amount <POSITIVE_AMOUNT> --from-chain-id <CHAIN_ID> --slippage <PERCENT> --all-quotes
~~~

5. Present the selected quote ID, source and destination tokens, chain IDs, exact input, quoted output, minimum output, slippage, route, gas/fees, and destination address if applicable.
6. Obtain explicit user approval for those exact details. Only then execute:

~~~bash
mm swap execute --quote-id <QUOTE_ID>
~~~

7. Report the transaction hash and final status. If the command returns a pending job or MFA state, follow the pending-job rules below.

Do not use `--yes` or any automation shortcut to skip the user's trade confirmation. Do not execute a stale quote; request a fresh quote if market conditions or order details change.

## Hyperliquid perpetuals

Perpetuals involve leverage and liquidation risk. Never infer leverage or size from a strategy signal. Ask the user to set both.

1. Check venue availability and account funding:

~~~bash
mm perps list-venues
mm perps markets --venue hyperliquid
mm perps balance --venue hyperliquid
mm perps positions --venue hyperliquid
~~~

2. Get a quote with the exact symbol, side, size, leverage, margin mode, order type, and limit price when applicable:

~~~bash
mm perps quote --venue hyperliquid --symbol <SYMBOL> --side <long|short> --size <SIZE> --leverage <N>
~~~

3. Present notional exposure, leverage, margin mode, expected fees, funding information when available, liquidation-relevant risk, and the quoted execution details.
4. Obtain explicit approval, then submit the exact approved order with `mm perps open`. Do not add `--yes`.
5. Verify with `mm perps positions --venue hyperliquid` and `mm perps orders --venue hyperliquid`.

Do not automatically deposit collateral or increase leverage. Deposits, withdrawals, transfers, position modifications, and closes each require their own explicit confirmation.

## Polymarket

Prediction-market positions are event-contingent contracts, not ordinary spot tokens. Confirm the exact event, market, outcome, token ID, side, size, limit price, and order type.

1. Search and inspect markets:

~~~bash
mm predict markets search <QUERY> --limit 5
mm predict markets get <MARKET_SLUG_OR_ID>
~~~

2. Obtain a quote:

~~~bash
mm predict quote --token-id <TOKEN_ID> --side <buy|sell> --size <SIZE> --limit-price <PRICE>
~~~

3. Obtain explicit approval for the exact outcome, token ID, side, size, price, and order type. Then place the order:

~~~bash
mm predict place --token-id <TOKEN_ID> --side <buy|sell> --size <SIZE> --price <WORST_FILL_PRICE> --order-type <GTC|GTD|FOK|FAK>
~~~

4. Verify with `mm predict orders`, `mm predict positions`, and `mm predict portfolio`.

Do not automatically fund the prediction deposit wallet, redeem positions, or withdraw funds.

## Pending transactions and MFA

If a command returns `AWAITING_MFA`, `pending_approval`, or a polling/request ID:

- Tell the user the operation is pending, not complete or failed.
- Show the request ID and the exact intent summary.
- Direct the user to the approval channel associated with their sign-in method.
- Do not submit the same order again while its first request is pending.
- Check the original request with the documented watch/status command before taking another action.

For swap timeouts, follow MetaMask's recovery hint and inspect status before retrying. A timeout does not prove the transaction failed.

## HYDRA agent responsibilities

- MarketDataAgent: collect timestamped public market data and identify missing/stale fields.
- TradingAgent: prepare an order proposal with token contract, chain, side, quantity, quote, route, and maximum slippage.
- SecurityAgent: inspect token identity, approval targets, recipient/router, network, and suspicious calldata.
- RiskAgent: estimate position exposure, concentration, liquidity, fees, drawdown and liquidation risk where applicable.
- ExpertBoard: challenge the proposal and record dissent, but cannot authorize execution.
- MetaMask Agent Wallet: enforce wallet policies and handle signing/submission.

The system must preserve an audit record of market-data timestamps, quote ID, approved order details, user approval, transaction/order ID, and final status. Do not store secrets.

## Data and product boundaries

- The HYDRA `mm hydra market` command queries DEX Screener public pair data. It is informational and does not sign, submit, or execute trades.
- MetaMask native `mm swap`, `mm perps`, and `mm predict` commands handle their supported real order flows.
- MetaMask Agent Wallet is not a stock brokerage integration. Do not claim that it can buy or sell public-company equities.
- Market data and quotes can change rapidly. A quoted output is not guaranteed execution price.
