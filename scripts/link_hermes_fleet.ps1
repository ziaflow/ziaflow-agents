<#
.SYNOPSIS
    Links agent profiles and shared folders between Antigravity (C:\Users\jerem\Agents)
    and Hermes Gateway (C:\Users\jerem\AppData\Local\hermes) using NTFS Directory Junctions.
#>

param(
    [string]$AgentsRoot = "C:\Users\jerem\Agents",
    [string]$HermesRoot = "C:\Users\jerem\AppData\Local\hermes"
)

$profilesSource = Join-Path $AgentsRoot "ziaflow-hermes\profiles"
$profilesTarget = Join-Path $HermesRoot "profiles"
$sharedSource = Join-Path $AgentsRoot "shared"
$sharedTarget = Join-Path $HermesRoot "shared"

Write-Host "=== Linking Hermes Multi-Agent Fleet via NTFS Junctions ===" -ForegroundColor Cyan

# 1. Link Profiles
if (Test-Path $profilesSource) {
    $profiles = Get-ChildItem -Path $profilesSource -Directory
    foreach ($p in $profiles) {
        $pName = $p.Name
        $pTarget = Join-Path $profilesTarget $pName
        $pSource = $p.FullName

        if (Test-Path $pTarget) {
            $item = Get-Item $pTarget
            if ($item.LinkType -eq "Junction") {
                cmd /c rmdir "$pTarget" | Out-Null
            } else {
                # Preserve existing directory as backup if not a junction
                $backupPath = "$pTarget.bak_$(Get-Date -Format 'yyyyMMddHHmmss')"
                Move-Item -Path $pTarget -Destination $backupPath -Force
                Write-Host "  Backed up non-junction directory: $pName -> $backupPath" -ForegroundColor Yellow
            }
        }
        cmd /c mklink /J "$pTarget" "$pSource" | Out-Null
        Write-Host "  [LINKED] Profile: $pName -> $pSource" -ForegroundColor Green
    }
}

# 2. Link Shared Folder
if (Test-Path $sharedTarget) {
    $item = Get-Item $sharedTarget
    if ($item.LinkType -eq "Junction") {
        cmd /c rmdir "$sharedTarget" | Out-Null
    } else {
        $backupShared = "$sharedTarget.bak_$(Get-Date -Format 'yyyyMMddHHmmss')"
        try {
            Move-Item -Path $sharedTarget -Destination $backupShared -Force
            Write-Host "  Backed up non-junction shared: $backupShared" -ForegroundColor Yellow
        } catch {
            Write-Host "  Notice: Hermes shared directory in use; link manually if locked." -ForegroundColor Gray
        }
    }
}
if (-not (Test-Path $sharedTarget)) {
    cmd /c mklink /J "$sharedTarget" "$sharedSource" | Out-Null
    Write-Host "  [LINKED] Shared Root: $sharedTarget -> $sharedSource" -ForegroundColor Green
}

Write-Host "`nFleet linking complete. Antigravity edits now reflect live in Hermes." -ForegroundColor Cyan

