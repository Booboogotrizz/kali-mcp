# setup.ps1 — Kali MCP Server Automated Setup
# Run from the kali-mcp-agent directory:
#   powershell -ExecutionPolicy Bypass -File setup.ps1

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectDir = Join-Path $ScriptDir "kali-mcp"
$ConfigPath = "$env:APPDATA\Claude\claude_desktop_config.json"

Write-Host "`n=== Kali MCP Server Setup ===" -ForegroundColor Cyan

# ─── Phase 1: Prerequisites ───────────────────────────────────────────────────

Write-Host "`n[1/5] Checking Docker..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version 2>&1
    Write-Host "  OK: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Docker not found." -ForegroundColor Red
    Write-Host "  Download Docker Desktop: https://www.docker.com/products/docker-desktop"
    exit 1
}

Write-Host "[2/5] Checking Docker daemon is running..." -ForegroundColor Yellow
try {
    docker info 2>&1 | Out-Null
    Write-Host "  OK: Docker daemon is running" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Docker daemon not running. Start Docker Desktop and try again." -ForegroundColor Red
    exit 1
}

# ─── Phase 2: Build Image ─────────────────────────────────────────────────────

Write-Host "[3/5] Building kali-mcp Docker image..." -ForegroundColor Yellow
Write-Host "  (First build downloads ~500MB Kali base image — may take 5-10 min)"

# Check if already built
$existing = docker images kali-mcp --format "{{.Tag}}" 2>&1
if ($existing -match "latest") {
    Write-Host "  SKIP: kali-mcp:latest already exists. Use --rebuild flag to force." -ForegroundColor DarkGray
    if ($args -contains "--rebuild") {
        Write-Host "  Rebuilding..." -ForegroundColor Yellow
        docker build -t kali-mcp --no-cache $ProjectDir
    }
} else {
    docker build -t kali-mcp $ProjectDir
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  ERROR: Docker build failed. See output above." -ForegroundColor Red
        exit 1
    }
    Write-Host "  OK: Image built successfully" -ForegroundColor Green
}

# ─── Phase 3: Smoke Test ──────────────────────────────────────────────────────

Write-Host "[4/5] Smoke testing container..." -ForegroundColor Yellow
$smokeTest = docker run --rm kali-mcp python3 -c "import mcp; print('MCP_OK')" 2>&1
if ($smokeTest -match "MCP_OK") {
    Write-Host "  OK: MCP Python module working" -ForegroundColor Green
} else {
    Write-Host "  ERROR: MCP module not found in container." -ForegroundColor Red
    Write-Host "  Try: docker build -t kali-mcp --no-cache $ProjectDir"
    exit 1
}

$nmapTest = docker run --rm kali-mcp nmap --version 2>&1
if ($nmapTest -match "Nmap") {
    Write-Host "  OK: nmap available in container" -ForegroundColor Green
} else {
    Write-Host "  WARN: nmap not found — rebuild with --no-cache" -ForegroundColor DarkYellow
}

# ─── Phase 4: Configure Claude Desktop ───────────────────────────────────────

Write-Host "[5/5] Updating Claude Desktop config..." -ForegroundColor Yellow

if (-not (Test-Path $ConfigPath)) {
    Write-Host "  Config file not found at: $ConfigPath" -ForegroundColor Red
    Write-Host "  Creating new config file..."
    $newConfig = @{
        mcpServers = @{
            kali = @{
                command = "docker"
                args = @("run", "--rm", "-i", "kali-mcp")
            }
        }
    }
    $newConfig | ConvertTo-Json -Depth 5 | Set-Content $ConfigPath -Encoding UTF8
    Write-Host "  OK: Created new config" -ForegroundColor Green
} else {
    # Read and parse existing config
    $rawConfig = Get-Content $ConfigPath -Raw -Encoding UTF8
    try {
        $config = $rawConfig | ConvertFrom-Json
    } catch {
        Write-Host "  ERROR: Existing config is not valid JSON. Fix it manually at:" -ForegroundColor Red
        Write-Host "  $ConfigPath"
        exit 1
    }

    # Check if kali already configured
    if ($config.mcpServers.kali) {
        Write-Host "  SKIP: 'kali' already exists in mcpServers" -ForegroundColor DarkGray
    } else {
        # Add kali entry
        $kaliEntry = [PSCustomObject]@{
            command = "docker"
            args = @("run", "--rm", "-i", "kali-mcp")
        }
        $config.mcpServers | Add-Member -NotePropertyName "kali" -NotePropertyValue $kaliEntry
        $config | ConvertTo-Json -Depth 5 | Set-Content $ConfigPath -Encoding UTF8
        Write-Host "  OK: Added 'kali' to mcpServers" -ForegroundColor Green
    }
}

# Validate JSON
$validate = Get-Content $ConfigPath -Raw | ConvertFrom-Json 2>&1
Write-Host "  OK: Config JSON is valid" -ForegroundColor Green

# ─── Done ─────────────────────────────────────────────────────────────────────

Write-Host "`n=== SETUP COMPLETE ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next step: Restart Claude Desktop" -ForegroundColor White
Write-Host "  1. Right-click Claude in the system tray"
Write-Host "  2. Click 'Quit'"
Write-Host "  3. Relaunch Claude Desktop"
Write-Host ""
Write-Host "Then test it by asking Claude:" -ForegroundColor White
Write-Host '  "Use the run_command tool to run: uname -a"'
Write-Host ""
Write-Host "Config location: $ConfigPath" -ForegroundColor DarkGray
