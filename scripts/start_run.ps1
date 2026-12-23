<#
.SYNOPSIS
    Startet einen neuen verblindeten Clean-Room-Lauf ab dem 'template'-Branch.
    Der 'template'-Branch enthaelt ausschliesslich spec.md, .gitignore und requirements.txt
    (keine Benchmark-Metriken, keine eval/-Dateien, keine prompts/).
.EXAMPLE
    .\scripts\start_run.ps1 -RunId "run-04-blind-v4"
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

# Sicherstellen, dass template-Branch existiert und NUR spec.md, .gitignore, requirements.txt enthaelt (100 % blind)
git show-ref --verify --quiet refs/heads/template
$tplExists = ($LASTEXITCODE -eq 0)
if (-not $tplExists) {
    Write-Host "Erstelle Clean-Room Branch 'template'..."
    git checkout --orphan template
    git rm -rf . | Out-Null
} else {
    git checkout template
}

# Eventuelle Altlasten (wie prompts/) aus template entfernen, damit keine Benchmark-Hinweise sichtbar sind
if (Test-Path "prompts") {
    git rm -rf --ignore-unmatch prompts | Out-Null
}

git checkout main -- spec.md .gitignore requirements.txt
$tplDirty = git status --porcelain
if ($tplDirty) {
    git add spec.md .gitignore requirements.txt
    git commit -m "Sync blind Clean-Room template with current spec.md"
}

$runBranch = "run/$RunId"
Write-Host "Erstelle und wechsle auf Clean-Room-Branch '$runBranch'..."
git checkout -b $runBranch template

# Eventuelle git-ignorierte Altlasten (.bak, __pycache__, leere Ordner) bereinigen, .venv behalten
git clean -fdx -e .venv | Out-Null

# Externe Laufzeitmessung ausserhalb des Repositories ablegen (unsichtbar fuer den Agenten)
$metaFile = Join-Path $env:TEMP "ai_eng_run_$RunId.json"
$metaObj = [ordered]@{
    run_id          = $RunId
    spec_version    = "4.0"
    timestamp_start = (Get-Date -Format "yyyy-MM-ddTHH:mm:ssK")
}
$metaObj | ConvertTo-Json | Set-Content -Path $metaFile -Encoding UTF8

Write-Host ""
Write-Host "=== BEREIT FUER BLIND-LAUF: $RunId ===" -ForegroundColor Green
Write-Host "Branch: $runBranch (enthaelt NUR spec.md, .gitignore, requirements.txt)"
Write-Host "Externer Timer gestartet: $metaFile"
Write-Host ""
Write-Host "Naechste Schritte:"
Write-Host "  1. Neue KI-Konversation oeffnen (kein alter Chat-Kontext!)"
Write-Host "  2. Realistischen Auftrag starten (ohne Benchmark-Begriffe):"
Write-Host "     'Lies spec.md und erstelle die Basic-Engineering-Unterlagen als Angebotsgrundlage fuer die GDRA Rinchnach.'"
Write-Host "  3. Nach Abschluss committen, auf main wechseln & archivieren:"
Write-Host "     git add -A; git commit -m 'Complete $RunId'; git checkout main; .\scripts\archive_run.ps1 -RunId '$RunId'"
Write-Host "  4. Unabhaengige Bewertung (Judge) in neuer Session auf main ausfuehren:"
Write-Host "     'Fuehre eval/judge_prompt.md fuer runs/$RunId aus.'"
Write-Host "  5. Leaderboard nach Judge-Bewertung aktualisieren:"
Write-Host "     .\scripts\archive_run.ps1 -RunId '$RunId' -MetricsOnly"
