# HYDRA × MetaMask Agent Wallet

## Purpose

MetaMask Agent Wallet is a separate self-custodial agent-wallet product exposed through the mm CLI. It is not the same as automatically attaching to an already-open MetaMask browser extension account.

Official documentation:
- Quickstart: https://docs.metamask.com/agent-wallet/quickstart/
- Supported chains: https://docs.metamask.com/agent-wallet/reference/supported-chains/
- Plugin overview: https://docs.metamask.com/agent-wallet/plugins/
- Install plugins: https://docs.metamask.com/agent-wallet/plugins/install-a-plugin/

## Install

Requirements: Node.js 22.18 or later.

From the HYDRA repository root in Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\install-hydra-web3-tooling.ps1
```

Or install components separately:

```powershell
npm install --global @metamask/agent-wallet@latest
npx skills add MetaMask/agent-skills
npx skills add https://github.com/etherscan/skills -g -a '*' -y
```

## Interactive wallet setup

After installing, run:

```powershell
mm doctor
mm chains list
```

Then complete the official interactive sign-in and initialization flow. The agent must show the wallet address and confirm the selected network before any transaction request.

Base Mainnet: chain ID 8453; native gas asset ETH; HYDRA token 0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91.

Confirm Base appears in the installed CLI's mm chains list output. Do not assume chain support from another CLI version.

## Wallet security model

- Prefer Guard Mode and conservative spend limits for initial setup.
- Read-only contract and pool analysis must work without transaction-signing permission.
- Do not request or store a Secret Recovery Phrase, private key, wallet export, or session token in HYDRA.
- Do not enable unrestricted spending or unlimited ERC-20 approvals.
- Require explicit confirmation for every swap, approval, transfer, liquidity add/remove, or deployment.
- Display chain, token contract, router/pool, exact input, minimum output, price impact, fees, and destination before confirmation.
- Simulate/preflight every transaction and stop on simulation failure, suspicious approval scope, unsupported chain, or materially changed quote.
- Record transaction hash and final receipt after submission. Never claim success from a pending transaction.
- Keep treasury, deployment, and personal wallets separate.

## HYDRA plugin boundary

The existing HYDRA MetaMask plugin must be reviewed against the current Agent Wallet SDK before granting capabilities. Use wallet-read for balances and public chain reads. Grant wallet-submit only to narrow transaction commands that need it, after the plugin manifest and source have been reviewed. Agent Wallet plugins execute in-process and are unsandboxed; install only reviewed code from trusted publishers.

## Trading readiness

Wallet connectivity does not make HYDRA trade-ready. See ../token/HYDRA-LAUNCH-READINESS.md. Current public market snapshots show a large marked HYDRA reserve but only a few dollars of WETH in the tracked pool, alongside negligible reported volume. Active Uniswap V3 liquidity and executable sell depth must be verified directly before adding funds or promoting trading.

## What this integration does not do

Installing the CLI and skills does not connect an existing MetaMask browser extension, import an existing account, grant signing authority, deploy contracts, add liquidity, or list HYDRA on a centralized exchange. Those steps require user-controlled wallet setup, independent contract review, and explicit transaction approvals.