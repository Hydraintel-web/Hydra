[CmdletBinding()]
param(
    [switch]$SkipNodeCheck
)

$ErrorActionPreference = "Stop"

Write-Host "HYDRA | Etherscan Agent Skills Installer" -ForegroundColor Yellow
Write-Host "This installs the official upstream Etherscan skills into the selected local agent environment."
Write-Host "No API keys or wallet credentials are requested or stored."

if (-not $SkipNodeCheck) {
    $node = Get-Command node -ErrorAction SilentlyContinue
    $npm = Get-Command npm -ErrorAction SilentlyContinue
    if (-not $node -or -not $npm) {
        throw "Node.js and npm are required. Install the current Node.js LTS release, reopen PowerShell, and rerun this script."
    }
    Write-Host "Node: $(& node --version)"
    Write-Host "npm:  $(& npm --version)"
}

Write-Host ""
Write-Host "Upstream repository: https://github.com/etherscan/skills"
Write-Host "Official install command: npx skills add https://github.com/etherscan/skills"
Write-Host ""
Write-Host "The Skills CLI may ask which agent(s) and installation scope to target."
Write-Host "Choose the HYDRA project scope and the coding agent(s) used for this repository."
Write-Host ""

$npx = Get-Command npx -ErrorAction SilentlyContinue
if (-not $npx) {
    throw "npx was not found. Verify Node.js/npm installation and reopen PowerShell."
}

& npx skills add https://github.com/etherscan/skills
if ($LASTEXITCODE -ne 0) {
    throw "Etherscan skill installation failed with exit code $LASTEXITCODE. Review the CLI output and retry."
}

Write-Host ""
Write-Host "Installer command completed. Verify all four skill folders in the selected agent skills directory:"
Write-Host "  etherscan"
Write-Host "  etherscan-flow"
Write-Host "  etherscan-contract-review"
Write-Host "  etherscan-transaction-debugger"
Write-Host ""
Write-Host "Next: follow docs/integrations/ETHERSCAN.md to configure the official Etherscan MCP server."
