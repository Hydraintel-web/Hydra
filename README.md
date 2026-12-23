# HYDRA MetaMask Public-Market Connector

HYDRA integration for MetaMask Agent Wallet. This repository starts with a read-only public DEX market-discovery command and an agent runbook for placing real orders through MetaMask's native trading commands.

## What is included

- `mm hydra market <query>` searches live DEX pair data through the public DEX Screener API.
- Optional chain, minimum-liquidity, and result-count filters.
- A trading skill at `skills/hydra-public-market-trading/SKILL.md` for real order workflows through MetaMask Agent Wallet.
- No embedded private keys, seed phrases, wallet credentials, or autonomous transaction bypasses.

The market command is read-only. Real trading is submitted through MetaMask's native `mm swap`, `mm perps`, or `mm predict` commands, which retain the wallet's policy and approval path.

## Requirements

- Node.js 22.18 or later.
- MetaMask Agent Wallet CLI 6.2.0 or later with plugin support enabled.
- A configured Agent Wallet for native trading flows. The market-search command itself does not require wallet authentication.

## Install and build

~~~powershell
npm install
npm run build
~~~

Enable the plugin beta and local source installs in a development environment:

~~~powershell
mm config set experimentalPlugins true
mm config set experimentalAllowUnverifiedInstalls true
mm plugins install "file:$((Get-Location).Path)"
~~~

Review the plugin's consent screen. This plugin requests no MetaMask wallet capabilities.

## Search live public DEX markets

~~~powershell
mm hydra market ETH/USDC
mm hydra market WBTC/USDC --chain ethereum --min-liquidity-usd 100000 --limit 5
mm hydra market 0xTokenAddress --chain base
~~~

The result includes chain, DEX, pair/token addresses, USD price when available, liquidity, 24-hour volume, 24-hour price change, transaction counts, FDV, market cap, and the DEX Screener pair link where supplied.

Market data is not an executable quote. Verify the exact token contract and chain before preparing an order.

## Place real spot swaps through MetaMask

First inspect supported networks and resolve exact tokens:

~~~powershell
mm doctor
mm chains list
mm token list search USDC --chain-ids 8453
~~~

Request current routes and compare them:

~~~powershell
mm swap quote --from <SOURCE_TOKEN> --to <DESTINATION_TOKEN> --amount <AMOUNT> --from-chain-id <CHAIN_ID> --slippage 0.5 --all-quotes
~~~

After reviewing the exact quote and receiving the user's explicit approval, execute the selected quote:

~~~powershell
mm swap execute --quote-id <QUOTE_ID>
mm swap status --quote-id <QUOTE_ID>
~~~

## Other documented public crypto markets

- Hyperliquid perpetuals: `mm perps markets`, `mm perps quote`, `mm perps open`, `mm perps positions`.
- Polymarket: `mm predict markets search`, `mm predict quote`, `mm predict place`, `mm predict portfolio`.

See the trading skill for required confirmation details and recovery handling. MetaMask Agent Wallet does not provide a native NYSE/Nasdaq stock-brokerage connection.

## Security

- Plugin-wide capabilities are empty.
- The `hydra:market` command has no wallet capability and performs only a fixed HTTPS GET request to `api.dexscreener.com`.
- No trade command is added to the plugin in this initial revision. Native MetaMask trading commands remain the execution boundary.
- Never use `--yes` to bypass a user's trade confirmation.
- Never retry a pending transaction without checking its original request status.

## Build status

The scaffold follows the current MetaMask Agent Wallet plugin template. Run `npm install` and `npm run build` locally against the installed Agent Wallet CLI before publishing. No live wallet transaction is initiated by building or installing this package.
