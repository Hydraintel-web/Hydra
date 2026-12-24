# HYDRA Existing Token Source Archive

This folder contains the project-supplied Solidity source recovered from the user's original Standard JSON compiler input.

- reference/HydraToken.sol: readable Solidity source.
- verification/HYDRA_STANDARD_JSON_INPUT.json: original embedded-source compiler input and settings.

**Important:** Archiving source is not the same as verifying it against the deployed token. See docs/existing-token-repair-status.md for the bytecode matching gate, source review, admin repairability, and pool checks.

The current deployed token is not assumed to be upgradeable. No source edit in this repository changes deployed Base bytecode.
