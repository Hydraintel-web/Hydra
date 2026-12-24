# HYDRA Sentinel — Windows 11 Setup

## Requirements

- Windows 11.
- Python 3.11 or newer.
- Git for Windows.
- Internet access for package installation and public read-only market/RPC requests.

No wallet private key, seed phrase, exchange API key, or paid RPC key is required to start the read-only dashboard.

## Clone the project

Open PowerShell:

    git clone https://github.com/Hydraintel-web/Hydra.git
    Set-Location .\Hydra
    git checkout feat/hydra-zero-capital-launch

## Install

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\scripts\setup-windows.ps1

The setup script creates a Python virtual environment, installs the app and development dependencies, and creates .env from .env.example if it does not already exist.

## Start the dashboard

    .\scripts\run-windows.ps1

Open http://localhost:8501.

## Configure the existing HYDRA identity

The .env.example file contains project-supplied defaults for:
- HYDRA token address: 0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91
- Previously reported pool: 0xa4785b0053f9967f78745d359f12df6915fffe33
- Base chain: 8453.

These addresses remain subject to independent verification. Do not substitute the separate Booty Bucks address for the HYDRA token.

## MetaMask Agent Wallet plugin build

The separate TypeScript package is in integrations/metamask-agent-wallet.

    Set-Location .\integrations\metamask-agent-wallet
    npm install
    npm run build

Requirements: Node.js 22.18 or newer and the supported MetaMask Agent Wallet CLI/plugin environment. The HYDRA plugin command is public DEX market discovery only; it does not place trades or request wallet capabilities.

## Operational boundaries

The dashboard performs read-only public market and Base RPC inspection. It does not sign, approve, broadcast, swap, or add liquidity. Do not interpret a successful read as source verification, a security audit, LP ownership proof, or trade execution. No simulation or dry-run trading mode is provided.
