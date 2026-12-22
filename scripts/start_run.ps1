<#
.SYNOPSIS
    Startet einen neuen Clean-Room Benchmark-Lauf ab dem 'template'-Branch (Option A).
.EXAMPLE
    .\scripts\start_run.ps1 -RunId "run-02-skid-v2"
#>
param(
    [Parameter(Mandatory=$true)]
    [string]$RunId
)

$ErrorActionPreference = "Stop"

# Pruefen ob Arbeitsverzeichnis sauber ist
$dirty = git status --porcelain
if ($dirty) {
    Write-Error "Arbeitsverzeichnis hat uncommittete Aenderungen. Bitte zuerst committen oder stashen."
    exit 1
}

$curBranch = (git rev-parse --abbrev-ref HEAD).Trim()
if ($curBranch -ne "main") {
    Write-Host "Wechsle zuerst auf main..."
    git checkout main
}

# Sicherstellen, dass template-Branch existiert und aktuelle spec.md / .gitignore / requirements.txt enthaelt
$hasTemplate = git show-ref --verify --quiet refs/heads/template; $tplExists = ($LASTEXITCODE -eq 0)
if (-not $tplExists) {
    Write-Host "Erstelle Clean-Room Branch 'template'..."
    git checkout --orphan template
    git rm -rf . | Out-Null
} else {
    git checkout template
}

git checkout main -- spec.md .gitignore requirements.txt prompts
$tplDirty = git status --porcelain
if ($tplDirty) {
    git add spec.md .gitignore requirements.txt prompts
    git commit -m "Sync Clean-Room template with current spec.md and addon prompts"
}

$runBranch = "run/$RunId"
Write-Host "Erstelle und wechsle auf Clean-Room-Branch '$runBranch'..."
git checkout -b $runBranch template

Write-Host ""
Write-Host "=== BEREIT FUER CLEAN-ROOM-LAUF: $RunId ===" -ForegroundColor Green
Write-Host "Branch: $runBranch (enthaelt spec.md, .gitignore, requirements.txt, prompts/)"
Write-Host "Naechster Schritt:"
Write-Host "  1. Neue KI-Konversation oeffnen (kein alter Chat-Kontext!)"
Write-Host "  2. Core-Benchmark starten: 'Lies spec.md und fuehre den Core-Benchmark durch.'"
Write-Host "  3. (Optional nach Report-Stopp) Add-ons starten:"
Write-Host "     - Visualisierung/Web: 'Fuehre prompts/addon_visualization_web.md aus.'"
Write-Host "     - 3D-Druck (OrcaSlicer): 'Fuehre prompts/addon_3d_print.md aus.'"
Write-Host "  4. Abschliessen & auf main archivieren:"
Write-Host "     git add -A; git commit -m 'Complete $RunId'; git checkout main; .\scripts\archive_run.ps1 -RunId '$RunId'"
