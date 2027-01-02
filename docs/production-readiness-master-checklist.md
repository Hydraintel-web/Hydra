# HYDRA Master Production Readiness Checklist

**Last updated:** 2027-01-01  
**Scope:** HYDRA Sentinel, H.A.I.L., ExpertBoard, BootyVerse, Booty Bucks Bank, existing Base HYDRA token, MetaMask Agent Wallet integration, and public website.

## Repository and release status

- [x] Existing HYDRA Base contract identity recorded.
- [x] Read-only Base inspector and immutable-aware runtime comparison in repository.
- [x] Streamlit research/operations prototype.
- [x] BootyVerse read-only API foundation.
- [x] Static public website draft.
- [x] MetaMask Agent Wallet DEX-discovery integration source.
- [x] Etherscan and MetaMask setup documentation / PowerShell installer.
- [x] CI passed for PR #3 foundation head and PR #4 BootyVerse head (see linked Actions runs).
- [ ] PR #3, #4, and #5 reviewed and merged in dependency order.
- [ ] PR #1 and #2 reviewed for superseded/duplicate content and closed or retained intentionally.
- [ ] Unified release branch and end-to-end CI established.
- [ ] Production deployment built from reviewed commit and verified by smoke tests.

## Product and website

- [x] Existing-token identity and contract address published in the draft site.
- [x] BootyVerse and Booty Bucks accounting distinction explained.
- [x] Partner pathways described without profit promises.
- [ ] Approved primary HYDRA crest asset added to repository with user confirmation of the exact asset.
- [ ] Public contact and application workflow implemented with privacy notice and abuse controls.
- [ ] Current market data displayed only with timestamps and source links.
- [ ] Accessibility, mobile, SEO, performance, and link checks completed.

## Service and data

- [x] Read-only FastAPI status endpoints.
- [ ] Production authentication and RBAC.
- [ ] Durable transactional database and migrations.
- [ ] Double-entry immutable Booty Bucks journal.
- [ ] Backups, restore tests, reconciliation, and retention policy.
- [ ] Rate limits, abuse prevention, audit monitoring, and alerting.
- [ ] Privacy policy, terms, cookie/analytics decisions, and incident response.

## BootyVerse

- [x] Marketplace scope and accounting boundaries documented.
- [ ] Human and agent identity/ownership.
- [ ] Service directory, listings, bids, task states, and acceptance criteria.
- [ ] Reviews, reputation, moderation, and dispute workflow.
- [ ] Credit grants, vesting, expiry, burns, reversals, and reconciliation.
- [ ] Legal and independent security review before holds/escrow/settlement.
- [ ] Human-controlled approval and emergency halt.

## HYDRA token and market

- [x] Base chain ID and existing contract reference recorded.
- [x] Corrected non-immutable runtime match passed in CI.
- [ ] Immutable values, constructor data, deployment transaction, and source verification reconciled.
- [ ] Independent contract/security review.
- [ ] Current active V3 tick ranges and LP ownership verified.
- [ ] Fresh buy and sell quotes at multiple order sizes, with fees and price impact.
- [ ] Token allocation, treasury, holder concentration, and admin controls independently reviewed.
- [ ] Public marketing claims reconciled to verified evidence.

## Growth, affiliate, and fundraising

- [x] Affiliate and investor pathway drafts.
- [ ] Legal review of token rewards, affiliate compensation, securities, commodities, consumer protection, tax, and jurisdiction.
- [ ] Fixed and capped HYDRA reward budget approved.
- [ ] Ambassador terms, disclosure examples, eligibility, tracking, and fraud controls.
- [ ] Investor diligence room with verified evidence.
- [ ] No presale or public investment offer until counsel authorizes the structure.
- [ ] No guaranteed returns, appreciation, wealth, or liquidity claims.

## Security invariants

- [x] No seed phrase/private-key collection in code or setup docs.
- [x] Wallet signing/broadcasting not exposed by read-only API.
- [x] Internal Booty Bucks credits separated from onchain $B00TYBUCKS.
- [ ] Production secrets manager and least-privilege credentials.
- [ ] Dependency/SAST/secret scanning and reviewed CI actions.
- [ ] Threat model and independent penetration/security review.
- [ ] Incident response and emergency halt tested.

## Current deployment facts

The Vercel project `hydra-labs-live` has a READY production deployment record. This alone does not prove that the latest HYDRA GitHub branch or BootyVerse website is deployed. Deployment source commit and public route must be verified before making that claim. Project SSO protection is enabled for non-custom domains; test access through the intended domain before announcing public availability.

## Release rule

Do not merge, deploy, open a presale, add liquidity, or broadcast wallet transactions based solely on a passing unit-test workflow. Each action has its own review and approval gate. All financial or onchain execution remains human-authorized and auditable.
