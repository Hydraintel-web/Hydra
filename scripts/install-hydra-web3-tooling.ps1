# HYDRA Web3 Tooling Installer (Windows 11 / PowerShell)
# Installs official Etherscan skills and MetaMask Agent Wallet CLI/skills.
# Does not authenticate a wallet, import keys, sign transactions, or move funds.

[CmdletBinding()]
param([switch]$SkipEtherscan, [switch]$SkipMetaMask)
$ErrorActionPreference = 'Stop'

function Require-Command([string]$Name) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "$Name was not found. Install Node.js 22.18+ (includes npm/npx), reopen PowerShell, and retry."
    }
}

Write-Host 'HYDRA | Web3 tooling setup' -ForegroundColor Yellow
Require-Command 'node'; Require-Command 'npm'; Require-Command 'npx'
$nodeVersion = (& node --version).Trim()
Write-Host "Node.js: $nodeVersion"
if ($nodeVersion -notmatch '^v(\d+)\.(\d+)\.(\d+)') { throw "Could not parse Node.js version: $nodeVersion" }
$major = [int]$Matches[1]; $minor = [int]$Matches[2]
if ($major -lt 22 -or ($major -eq 22 -and $minor -lt 18)) { throw "MetaMask Agent Wallet requires Node.js 22.18 or later. Detected $nodeVersion" }
Write-Host "npm: $(& npm --version)"

if (-not $SkipEtherscan) {
    Write-Host "`nInstalling all official Etherscan Agent Skills..." -ForegroundColor Cyan
    & npx skills add https://github.com/etherscan/skills -g -a '*' -y
    if ($LASTEXITCODE -ne 0) { throw "Etherscan skill installation failed (exit $LASTEXITCODE)." }
}

if (-not $SkipMetaMask) {
    Write-Host "`nInstalling MetaMask Agent Wallet CLI..." -ForegroundColor Cyan
    & npm install --global @metamask/agent-wallet@latest
    if ($LASTEXITCODE -ne 0) { throw "MetaMask Agent Wallet CLI installation failed (exit $LASTEXITCODE)." }
    Write-Host "`nInstalling official MetaMask Agent Wallet skills..." -ForegroundColor Cyan
    & npx skills add MetaMask/agent-skills
    if ($LASTEXITCODE -ne 0) { throw "MetaMask Agent Wallet skill installation failed (exit $LASTEXITCODE)." }
    Write-Host "`nEnabling MetaMask Agent Wallet plugin support (beta)..." -ForegroundColor Cyan
    & mm config set experimentalPlugins true
    if ($LASTEXITCODE -ne 0) { throw "Could not enable MetaMask Agent Wallet plugin support (exit $LASTEXITCODE)." }
    Write-Host "`nChecking MetaMask Agent Wallet..." -ForegroundColor Cyan
    & mm doctor
    if ($LASTEXITCODE -ne 0) { Write-Warning 'mm doctor reported setup requirements. Complete the interactive sign-in/init flow in docs/integrations/METAMASK-AGENT-WALLET.md.' }
}

Write-Host "`nTool installation commands completed." -ForegroundColor Green
Write-Host 'Next: follow docs/integrations/METAMASK-AGENT-WALLET.md for interactive wallet setup and Base chain checks.'
Write-Host 'This script does NOT connect an existing browser extension wallet, request a recovery phrase, sign, or broadcast transactions.'