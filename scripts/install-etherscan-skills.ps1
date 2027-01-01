[CmdletBinding()]
param(
    [switch]$OrchestratorOnly
)

$ErrorActionPreference = "Stop"

Write-Host "HYDRA | Etherscan Agent Skills Installer" -ForegroundColor Yellow
Write-Host "Installs official upstream Etherscan skills globally for all configured coding agents."
Write-Host "No API keys, private keys, seed phrases, or wallet credentials are requested or stored."

$node = Get-Command node -ErrorAction SilentlyContinue
$npm = Get-Command npm -ErrorAction SilentlyContinue
$npx = Get-Command npx -ErrorAction SilentlyContinue
if (-not $node -or -not $npm -or -not $npx) {
    throw "Node.js and npm/npx are required. Install Node.js LTS, reopen PowerShell, and retry."
}

Write-Host "Node: $(& node --version)"
Write-Host "npm:  $(& npm --version)"
Write-Host ""

if ($OrchestratorOnly) {
    $arguments = @("skills", "add", "https://github.com/etherscan/skills", "--skill", "etherscan", "-g", "-a", "*", "-y")
    Write-Host "Installing the Etherscan Orchestrator only."
} else {
    $arguments = @("skills", "add", "https://github.com/etherscan/skills", "-g", "-a", "*", "-y")
    Write-Host "Installing the complete Etherscan skill collection."
}

& npx @arguments
if ($LASTEXITCODE -ne 0) {
    throw "Etherscan skill installation failed with exit code $LASTEXITCODE. Review the CLI output and retry."
}

Write-Host ""
Write-Host "Skills CLI completed. Verify the installed skill directories for each selected agent:"
Write-Host "  etherscan"
if (-not $OrchestratorOnly) {
    Write-Host "  etherscan-flow"
    Write-Host "  etherscan-contract-review"
    Write-Host "  etherscan-transaction-debugger"
}
Write-Host ""
Write-Host "Next: follow docs/integrations/ETHERSCAN.md to configure the official Etherscan MCP server."
