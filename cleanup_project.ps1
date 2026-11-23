<#
.SYNOPSIS
    Project cleanup script for AI Interview Analyzer.

.DESCRIPTION
    Safely audits and removes scratch scripts, stray temporary files, and backup artifacts.
    By default runs in DRY-RUN mode. Pass -Apply to execute deletions.

.PARAMETER RemoveScratch
    Target scratch scripts in scripts/ directory (inspect_*, check_*, read_*, test_*, etc.)

.PARAMETER RemoveStrayFiles
    Target stray prompt dumps and temporary update scripts in repository root.

.PARAMETER RemoveOldBackups
    Target *.bak, *.backup, *~, and old duplicate builds.

.PARAMETER Apply
    Actually perform the file deletions. If omitted, runs in safe dry-run mode.
#>

[CmdletBinding()]
param(
    [switch]$RemoveScratch,
    [switch]$RemoveStrayFiles,
    [switch]$RemoveOldBackups,
    [switch]$Apply
)

$targetFiles = [System.Collections.Generic.List[string]]::new()

$repoRoot = $PSScriptRoot
if (-not $repoRoot) { $repoRoot = Get-Location }

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "        AI INTERVIEW ANALYZER - CLEANUP AUDIT" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Mode: $(if ($Apply) { 'EXECUTE (Deletions will occur)' } else { 'DRY-RUN (No files will be modified)' })" -ForegroundColor Yellow
Write-Host ""

# 1. Stray root files
if ($RemoveStrayFiles) {
    $strayRootFiles = @(
        "extract_prompt.py",
        "last_user_prompt.txt",
        "update_index_markup.py",
        "update_script_practice.py",
        "update_style_practice.py"
    )

    foreach ($file in $strayRootFiles) {
        $fullPath = Join-Path $repoRoot $file
        if (Test-Path $fullPath) {
            $targetFiles.Add($fullPath)
        }
    }
}

# 2. Scratch scripts in scripts/
if ($RemoveScratch) {
    $scriptsDir = Join-Path $repoRoot "scripts"
    if (Test-Path $scriptsDir) {
        $scratchPatterns = @(
            "check_*.py",
            "inspect_*.py",
            "read_*.py",
            "find_*.py",
            "test_*.py",
            "capture_*.py",
            "clean_chapter_9.py",
            "apply_setup_styles.py",
            "build_profile_analytics_markup.py",
            "update_script_profile_analytics.py",
            "update_style_profile_analytics.py",
            "search_hardcoded.py"
        )
        foreach ($pattern in $scratchPatterns) {
            $matched = Get-ChildItem -Path $scriptsDir -Filter $pattern -File
            foreach ($item in $matched) {
                if (-not $targetFiles.Contains($item.FullName)) {
                    $targetFiles.Add($item.FullName)
                }
            }
        }
    }
}

# 3. Old backups
if ($RemoveOldBackups) {
    $backupPatterns = @("*.bak", "*.backup", "*~", "*.tmp")
    foreach ($pattern in $backupPatterns) {
        $matched = Get-ChildItem -Path $repoRoot -Recurse -Filter $pattern -File -ErrorAction SilentlyContinue
        foreach ($item in $matched) {
            if ($item.FullName -notmatch "\\venv\\" -and -not $targetFiles.Contains($item.FullName)) {
                $targetFiles.Add($item.FullName)
            }
        }
    }
}

if ($targetFiles.Count -eq 0) {
    Write-Host "No targeted files found for removal." -ForegroundColor Green
    return
}

Write-Host "Identified $($targetFiles.Count) candidate files:" -ForegroundColor Cyan
Write-Host "----------------------------------------------------------"
foreach ($f in $targetFiles) {
    $rel = $f.Replace($repoRoot, "").TrimStart("\", "/")
    if ($Apply) {
        try {
            Remove-Item -Path $f -Force
            Write-Host "  [DELETED] $rel" -ForegroundColor Red
        } catch {
            Write-Host "  [ERROR] Could not delete $($rel): $_" -ForegroundColor DarkRed
        }
    } else {
        Write-Host "  [DRY-RUN WOULD REMOVE] $rel" -ForegroundColor Yellow
    }
}

Write-Host "----------------------------------------------------------"
if ($Apply) {
    Write-Host "Cleanup completed successfully. Removed $($targetFiles.Count) files." -ForegroundColor Green
} else {
    Write-Host "Dry-run complete. Total files that would be removed: $($targetFiles.Count)" -ForegroundColor Yellow
    Write-Host "To apply these deletions, re-run with -Apply after approval." -ForegroundColor Cyan
}
