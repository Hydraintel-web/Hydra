# HYDRA Etherscan Integration

Official Etherscan Agent Skills and MCP setup for HYDRA Sentinel.

## Quick start

Windows PowerShell, from the repository root:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install-etherscan-skills.ps1
```

Then follow [the integration guide](../../docs/integrations/ETHERSCAN.md) to connect the official Etherscan MCP server.

## Responsibilities

- BlockchainAgent: Etherscan interface selection and documentation routing.
- TreasuryAgent: evidence-backed wallet and transaction flow tracing.
- SecurityAgent: verified contract and proxy review.
- TradingAgent: transaction execution analysis and failure diagnosis.

## Safety

The Etherscan MCP connection is read-only. It is not a wallet signer or transaction executor. Signing/broadcasting must remain a separate service with explicit authorization and independent security controls.

No credentials belong in this directory. Use local environment variables or the selected MCP client's secure credential mechanism.
