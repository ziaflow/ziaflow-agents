# Ziaflow Hermes Deployment & Sync Script
# Safely synchronizes profiles, skills, and guardrails to Hermes configuration directories via zero-copy NTFS junctions

param(
    [string]$HermesHome = "$env:LOCALAPPDATA\hermes"
)

Write-Host "=== Deploying Ziaflow Hermes Ecosystem ===" -ForegroundColor Cyan
Write-Host "Target Hermes directory: $HermesHome" -ForegroundColor Gray

# Ensure target directories exist
$ProfilesTarget = Join-Path $HermesHome "profiles"
$SkillsTarget = Join-Path $HermesHome "skills"

if (-not (Test-Path $ProfilesTarget)) {
    New-Item -ItemType Directory -Path $ProfilesTarget -Force | Out-Null
}
if (-not (Test-Path $SkillsTarget)) {
    New-Item -ItemType Directory -Path $SkillsTarget -Force | Out-Null
}

# 1. Project Profiles via Zero-Copy NTFS Directory Junctions
$SourceProfiles = Join-Path $PSScriptRoot "..\profiles"
Get-ChildItem -Path $SourceProfiles -Directory | ForEach-Object {
    $Dest = Join-Path $ProfilesTarget $_.Name
    if (Test-Path $Dest) {
        $item = Get-Item $Dest -Force
        if ($item.LinkType -eq "Junction") {
            Write-Host "Junction verified: $($_.Name) -> $($item.Target)" -ForegroundColor Green
        } else {
            Write-Host "Existing directory found at $Dest (not a junction). Preserving existing." -ForegroundColor Yellow
        }
    } else {
        Write-Host "Creating NTFS Junction: $($_.Name) -> $Dest" -ForegroundColor Green
        New-Item -ItemType Junction -Path $Dest -Target $_.FullName | Out-Null
    }
}

# 2. Project Skills via Zero-Copy NTFS Directory Junction
$SourceSkills = (Resolve-Path (Join-Path $PSScriptRoot "..\skills")).Path
$ZiaflowSkillsTarget = Join-Path $SkillsTarget "ziaflow"
if (Test-Path $ZiaflowSkillsTarget) {
    $item = Get-Item $ZiaflowSkillsTarget -Force
    if ($item.LinkType -eq "Junction") {
        Write-Host "Junction verified: skills\ziaflow -> $($item.Target)" -ForegroundColor Green
    } else {
        Write-Host "Existing directory found at $ZiaflowSkillsTarget. Preserving existing." -ForegroundColor Yellow
    }
} else {
    Write-Host "Creating NTFS Junction: skills\ziaflow -> $SourceSkills" -ForegroundColor Green
    New-Item -ItemType Junction -Path $ZiaflowSkillsTarget -Target $SourceSkills | Out-Null
}

# 3. Sync Curated Memory
$SourceMemory = Join-Path $PSScriptRoot "..\memory\MEMORY.md"
if (Test-Path $SourceMemory) {
    $MemoriesTarget = Join-Path $HermesHome "memories"
    if (-not (Test-Path $MemoriesTarget)) {
        New-Item -ItemType Directory -Path $MemoriesTarget -Force | Out-Null
    }
    $DestMemoriesFolder = Join-Path $MemoriesTarget "ziaflow_core.md"
    Write-Host "Deploying Curated Memory -> $DestMemoriesFolder" -ForegroundColor Green
    Copy-Item -Path $SourceMemory -Destination $DestMemoriesFolder -Force
}

# 4. Verify Ollama Model Availability
Write-Host "`nVerifying Local Model..." -ForegroundColor Cyan
try {
    $models = ollama list
    if ($models -like "*qwen3.5:4b*") {
        Write-Host "✓ qwen3.5:4b is ready in Ollama!" -ForegroundColor Green
    } else {
        Write-Host "! qwen3.5:4b not found in Ollama list. Run: ollama run qwen3.5:4b" -ForegroundColor Yellow
    }
} catch {
    Write-Host "! Ollama daemon check failed. Ensure Ollama is running." -ForegroundColor Yellow
}

Write-Host "`n=== Deployment Complete ===" -ForegroundColor Cyan
Write-Host "Test your fast triage profile with:" -ForegroundColor White
Write-Host "  hermes -p triage --cli chat -q `"Hello`"`n" -ForegroundColor Yellow

