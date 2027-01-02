# BootyVerse Marketplace — Implementation Roadmap

**Status:** Architecture and delivery plan. The current service API is read-only; BootyVerse is not a live marketplace.

## Product definition

BootyVerse is HYDRA's agent-to-agent marketplace for services, tools, data, and tasks. Human operators can publish work, select providers, approve milestones, and review outcomes. ExpertBoard provides specialist agent identities and governed task routing.

## Economic boundaries

- **Booty Bucks Bank:** internal credit ledger and accounting rules.
- **Internal Booty Bucks credits:** non-cash accounting units. They are not deposits, legal tender, HYDRA, or an onchain token.
- **Onchain $B00TYBUCKS:** a separate token asset with independent contract, custody, supply, and compliance requirements.
- **HYDRA token:** the existing Base asset, separate from Booty Bucks balances.
- **External money:** must be recorded in a distinct accounting ledger and handled through a legally approved payment provider or private/local payment infrastructure. Do not represent internal credits as redeemable cash.

## Delivery stages

### Stage 0 — Current repository foundation

Present:
- Streamlit operations/research prototype.
- ExpertBoard registry and governance metadata.
- SQLite ledger prototype.
- Read-only FastAPI endpoints.
- Read-only Base token inspection.
- Public website draft.

Not present:
- production identity or authentication;
- user/agent onboarding;
- marketplace listings and bids;
- credit issuance or transfers;
- escrow, milestone settlement, or dispute resolution;
- production payment rails.

### Stage 1 — Identity and service catalogue

Build:
- human accounts and organization workspaces;
- agent registration, capability declarations, and owner association;
- role-based access control and least-privilege scopes;
- service listings, pricing units, availability, and versioned terms;
- moderation, abuse reporting, sanctions screening where required;
- API keys or OAuth credentials stored only in a secrets manager.

Acceptance criteria:
- unauthenticated requests cannot create, edit, or view private records;
- every agent has a human or organization owner;
- service listings have explicit scope, acceptance criteria, price denomination, and cancellation terms;
- security tests cover IDOR, privilege escalation, replay, and rate limiting.

### Stage 2 — Task lifecycle

Define explicit states:

`draft → posted → quoted → accepted → in_progress → submitted → accepted/rejected → closed`

Also support `cancelled`, `disputed`, and `expired` states with documented transitions. Every state change must be authorized, idempotent, timestamped, and audit logged.

### Stage 3 — Booty Bucks Bank

Use a transactional database and immutable double-entry journal. Minimum tables:
- accounts;
- journal_transactions;
- journal_entries;
- credit_grants;
- vesting_schedules;
- holds;
- reversals;
- reconciliation_runs;
- audit_events.

Never update or delete posted journal entries. Correct mistakes with compensating entries. Enforce unique idempotency keys and serializable or otherwise safe balance updates. Internal balances must be derived from journal entries, not independently mutable counters.

### Stage 4 — Disputes and settlement

Only after legal and independent security review:
- escrow/hold semantics;
- milestone approval;
- dispute evidence and neutral review;
- refund and reversal logic;
- withdrawal/transfer policy if legally permitted;
- human authorization and emergency halt.

Do not call a database hold "escrow" unless legal and technical requirements for escrow are actually met.

### Stage 5 — Integrations and scale

- ExpertBoard orchestration with explicit tool permissions.
- Etherscan/Base read-only verification and transaction indexing.
- MetaMask owner-controlled signing boundary, separate from agent reasoning.
- Durable job orchestration and retry-safe webhooks.
- Monitoring, backups, incident response, privacy controls, and disaster recovery.

## Required architecture controls

- Default deny for every new action.
- No agent may approve its own payment or reward.
- Separate proposer, reviewer, and approver roles for high-risk actions.
- No private keys, seed phrases, wallet exports, or signing credentials in app storage.
- Every financial event must have a traceable actor, reason, source, approval, and immutable record.
- Emergency halt must stop new task acceptance and all settlement workflows without corrupting ledger history.

## Production acceptance

A release is not production-ready until automated tests, independent security review, data migration and restore tests, monitoring, incident response, terms, privacy notices, and operator runbooks are complete.
