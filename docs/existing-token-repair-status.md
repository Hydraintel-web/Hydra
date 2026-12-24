# Existing HYDRA Token Repair and Verification Record

**Target:** Base Mainnet, chain ID 8453  
**Project-supplied token:** 0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91  
**Project-supplied pool:** 0xa4785b0053f9967f78745d359f12df6915fffe33

## Scope and current limitation

This work targets the existing HYDRA token. It does not deploy a replacement, migrate holders, submit a transaction, approve a spender, or add liquidity.

The repository previously contained no Solidity contract source. The project Library contains a recovered Standard JSON compiler input, now archived at:

- contracts/reference/HydraToken.sol
- contracts/verification/HYDRA_STANDARD_JSON_INPUT.json

This is project-supplied source material. Automated comparison now reports an **executable runtime bytecode mismatch** against the deployed contract. Do not submit this source to BaseScan as a verified match.

## Recovered source configuration

- Solidity pragma/compiler target: 0.8.24
- EVM target: shanghai
- Optimizer: enabled, 200 runs
- OpenZeppelin import set: embedded in the supplied Standard JSON input
- Constructor parameters:
  1. string name_
  2. string symbol_
  3. address treasury_
  4. string image_
  5. string metadata_
  6. string context_

The original deployment transaction, exact deployed source, exact compiler build metadata, and verified deployed ABI have not been recovered from the available project materials. Getter-like selectors from the archived source return data, but because the executable bytecode does not match, their semantics cannot be assumed. A current third-party indexer reports source unpublished, zero holders, and total supply/decimals not reported; this is an indexer observation, not direct BaseScan proof. The same page reports deployer 0xc523a424f07f5ca3A96238b88142047f927607Fa, which matches the treasury address shown in project-published HTML, but current onchain admin still requires a getter read.

## Source-level review findings

### Supply and transfer behavior

The recovered source declares MAX_SUPPLY = 100,000,000 * 1e18 and mints that amount once to treasury_ in the constructor. It exposes no public or external mint function. The ERC-20 burn extension lets holders burn their own tokens and lets an approved spender burn only within allowance.

The source does not implement transfer tax, pause, blacklist, or owner-controlled transfer confiscation logic. These are source-level observations only until bytecode equivalence is established.

### Administrative controls

- admin() returns the current metadata administrator.
- originalAdmin() returns the immutable constructor treasury/admin address.
- updateAdmin() can transfer metadata-admin authority to a nonzero address.
- updateImage() and updateMetadata() are admin-only until metadata is permanently locked.
- lockMetadata() is irreversible in this source. It does not disable updateAdmin(), but the new admin still cannot change image/metadata after lock.
- The admin has no source-level mint, pause, blacklist, tax, or arbitrary token transfer function.

**Repair implication:** If the deployed bytecode matches this source and the current admin key is available, only metadata/image/admin handoff operations can be performed through the existing contract. The source does not provide a function to change token supply, transfer rules, or the pool's liquidity.

### Misleading verification flag

The constructor sets _verified = true and emits Verified(...) for every successful deployment. isVerified() therefore reports a project-defined constructor flag. It does not mean BaseScan verified the source, that bytecode was audited, or that a third party approved the token.

The dashboard now explicitly labels this flag as a project-controlled value and keeps BaseScan source verification separate.

**Do not change the archived reference source before matching it to deployed bytecode.** Altering it would make source verification impossible if the existing deployment used this exact version. A corrected semantic name belongs in a future contract version only if a migration is independently approved.

### Distribution claims

The recovered source mints the full genesis supply to the constructor's treasury_ address. An 80M/20M distribution is not enforced by the token contract. It must be reconciled from transfer history and actual balances. Do not publish an allocation table as onchain fact without that reconciliation.

## Read-only inspector improvements

The HYDRA dashboard now attempts to read:

- Base chain ID and token/pool bytecode presence.
- ERC-20 name, symbol, decimals, total supply.
- admin(), originalAdmin(), isVerified(), isMetadataLocked(), MAX_SUPPLY().
- Image URL, metadata URI, and context.
- Current and original admin token balances.
- Pool token0/token1 and the actual ERC-20 balances held by the pool address.
- Uniswap V3 fee tier, active liquidity, slot0 sqrt price, current tick, observation data, fee protocol, and unlocked flag.
- DEX Screener's third-party pair market metrics, kept separate from chain reads.

The inspector is read-only. A successful selector response does not prove that the deployed contract implements the archived source's function semantics, source verification, LP NFT ownership, liquidity lock, or executable exit depth.

## Automated bytecode comparison status

The first verifier implementation produced a reported runtime mismatch, but subsequent code review found a defect in that verifier: it substituted the onchain `originalAdmin()` address into **every** compiler-declared immutable reference. That is invalid for this contract because inherited OpenZeppelin EIP-712 code also embeds constructor-derived immutable values, including the cached chain ID and `address(this)`. The reported differences therefore cannot be treated as evidence of a deployed-source mismatch. The earlier conclusion that executable runtime differed is withdrawn.

The uploaded Standard JSON input has now been compared with the repository archive. All 28 embedded Solidity source contents match, including the 4,809-character `src/HydraToken.sol`, and the compiler settings match (Solidity 0.8.24, optimizer enabled with 200 runs, Shanghai EVM target). The file-level byte difference is JSON formatting, not a Solidity source difference.

The verifier has been corrected to mask only the immutable-reference byte ranges identified by the compiler in **both** expected and deployed runtime bytecode before comparing the remaining bytes. This avoids incorrectly replacing distinct immutable values with one address. A passing result from this check will establish a non-immutable runtime match only; it will not establish exact immutable-value equivalence, exact source verification, or a security audit. The corrected CI run must complete before any source/runtime conclusion is made.

The same earlier run read the standard EIP-1967 implementation and beacon storage slots as zero. No standard EIP-1967 proxy or beacon was detected. This is evidence against the common upgradeable-proxy pattern, but it does not rule out every custom proxy or other upgrade mechanism. Until a different upgrade path is positively identified, do not promise an in-place logic repair.

The corrected CI verifier is read-only. It does not sign, approve, simulate, or broadcast transactions. Its current result is a non-immutable executable runtime mismatch; BaseScan source verification remains unverified.

## Pool warning

The dated market snapshot records a highly one-sided third-party reserve observation: the displayed HYDRA-side USD value was large while the WETH-side amount was around one dollar. This makes the headline liquidity figure unsuitable as a claim about available sell depth. Refresh current chain data and inspect the Uniswap V3 LP position NFT(s), ranges, owners, and current-tick liquidity before any liquidity or public-trading claims.

## What can actually be repaired without replacing the token?

| Finding | Existing-contract action |
|---|---|
| Incorrect image URL or metadata URI | Potentially correctable by current admin if metadata is not locked and the deployed contract exposes matching methods |
| Wrong metadata admin | Potentially correctable by current admin through updateAdmin() |
| Metadata already locked | Cannot be unlocked by the recovered source |
| Missing or incorrect token source verification | Publish exact matching source and constructor arguments to BaseScan; no token transaction required |
| Token supply/allocation discrepancy | No public mint or reallocation method in recovered source; reconcile transfer history and balances |
| Transfer-tax, blacklist, pause, or custom transfer behavior | No such repair method in recovered source; if absent from deployed source, do not add it to the existing immutable contract |
| Pool has inadequate quote-asset reserves | Requires a willing liquidity provider and real paired assets; cannot be fixed by editing the token contract |
| Pool position/range/ownership/lock uncertainty | Inspect position NFT and owner/manager state; do not claim locked liquidity without evidence |

## Release gates

1. Obtain the deployment transaction hash and confirm the creator and constructor input.
2. Compile the archived Standard JSON input with exact settings and exact compiler build.
3. Compare resulting deployed bytecode with eth_getCode at the existing token address, accounting only for documented metadata/compiler behavior.
4. Read all source-defined getters and compare with constructor and event history.
5. Read holder balances and reconcile total supply, burns, and treasury distribution.
6. Confirm BaseScan source verification independently.
7. Inspect admin authority and whether metadata is locked.
8. Inspect Uniswap V3 pool state and every relevant LP NFT position, owner, range, and lock status.
10. Reconcile the third-party holder/supply/decimals indexer gaps against direct Base RPC and BaseScan data; do not assume zero holders means zero token holders.
9. Obtain independent buy and sell quotes at meaningful sizes before stating that public trading is operational.

## Prohibited shortcuts

- Do not deploy a new token under the existing HYDRA identity.
- Do not upload source code to BaseScan merely because it compiles.
- Do not claim isVerified() == true means explorer verification.
- Do not call headline pool USD value usable exit liquidity.
- Do not claim 80M/20M distribution without balance and transfer evidence.
- Do not expose or request seed phrases, private keys, or raw signing secrets.
- Do not sign or broadcast any transaction without explicit user authorization.
