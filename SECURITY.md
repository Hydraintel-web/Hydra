# Security Policy

## Supported release

The active development branch provides live read-only market research and read-only Base token checks. It is not approved for production financial custody or transaction execution.

## Reporting

Do not publish secrets, private keys, seed phrases, wallet credentials, or exploitable details in public issues. Contact repository maintainers privately through GitHub's security reporting mechanism.

## Current security boundaries

- Market adapters use public read-only endpoints; no exchange order endpoints are called.
- Base RPC integration performs read-only chain and ERC-20 calls for HYDRA and separately for Booty Bucks.
- HYDRA pool inspection reads token0/token1, fee tier, and active liquidity metadata from the configured reported pool; it does not infer USD TVL or LP ownership.
- The public landing page and funding/LP documents label unverified project claims and do not promise returns.
- The application does not request, store, or derive wallet private keys or seed phrases.
- Wallet signing and transaction broadcasting are not implemented.
- Agent roles are research, analysis, reconciliation, audit, and approval-bound intent creation only.
- Forecast outputs are heuristic estimates, not guaranteed returns.
- Ledger writes use parameterized SQL, decimal amounts, and unique idempotency keys.
- Container runs as a non-root user with a read-only root filesystem and dropped Linux capabilities.
- Secrets must be supplied through runtime environment configuration and never committed.

## Zero-capital launch controls

- Existing HYDRA contract identity is preserved; no replacement token is deployed by this branch.
- The HYDRA inspector uses only approved HTTPS Base RPC hosts and read-only JSON-RPC methods.
- The MetaMask DEX discovery plugin performs a fixed HTTPS GET to the public DEX Screener API and has no wallet capabilities.
- Grant, sponsor, and LP documents are drafts only. They do not imply applications were submitted, funds committed, or liquidity secured.
- A displayed project-supplied address is not labeled verified until chain and explorer evidence support the claim.

## Before handling real funds

A production review must cover threat modeling, dependency and image scanning, authentication and authorization, tenant isolation, audit-log integrity, backup and restore, rate limits, key custody, independent wallet signing, transaction lifecycle controls, chain reorganization handling, incident response, and independent security review. Unit tests and read-only RPC checks are not a security certification.
