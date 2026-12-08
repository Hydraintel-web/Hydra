# Security Policy

## Supported release

Security work is currently focused on the active development branch. The application is not yet approved for production financial custody or transaction execution.

## Reporting

Do not publish secrets, private keys, seed phrases, wallet credentials, or exploitable details in public issues. Contact the repository maintainers privately through GitHub's security reporting mechanism.

## Current security boundaries

- AI and live trading are disabled by default.
- The application does not request, store, or derive wallet private keys or seed phrases.
- The transaction policy is fail-closed and never authorizes broadcasting.
- Ledger writes use parameterized SQL, decimal amounts, and unique idempotency keys.
- Container runs as a non-root user with a read-only root filesystem and dropped Linux capabilities.
- Secrets must be supplied through runtime environment configuration and never committed.

## Before handling real funds

A production review must cover threat modeling, dependency and image scanning, authentication and authorization, tenant isolation, audit-log integrity, backup and restore, rate limits, key custody, wallet signing, transaction simulation, chain reorganization handling, incident response, and independent security review. Passing unit tests is not a security certification.
