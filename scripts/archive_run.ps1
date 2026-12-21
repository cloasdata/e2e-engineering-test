<#
.SYNOPSIS
    Archiviert einen abgeschlossenen Clean-Room-Branch (run/<RunId>) nach runs/<RunId>/
    und docs/runs/<RunId>/ auf main und aktualisiert docs/runs.json fuer das Leaderboard.
.EXAMPLE
    .\scripts\archive_run.ps1 -RunId "run-02-skid-v2"
#>
param(
    [Parameter(Mandatory=$true)]
    [string]$RunId
)

$ErrorActionPreference = "Stop"
$runBranch = "run/$RunId"

# Falls noch auf dem Run-Branch und uncommittete Dateien vorhanden: zuerst committen
$curBranch = (git rev-parse --abbrev-ref HEAD).Trim()
if ($curBranch -eq $runBranch) {
    $dirty = git status --porcelain
    if ($dirty) {
        Write-Host "Committe abschliessende Ergebnisse auf $runBranch..."
        git add -A
        git commit -m "Complete benchmark run $RunId"
    }
    git checkout main
} elseif ($curBranch -ne "main") {
    git checkout main
}

# Pruefen ob Run-Branch existiert
git show-ref --verify --quiet "refs/heads/$runBranch"
if ($LASTEXITCODE -ne 0) {
    Write-Error "Branch '$runBranch' existiert nicht."
    exit 1
}

$destRun = "runs/$RunId"
$destDocs = "docs/runs/$RunId"
New-Item -ItemType Directory -Force -Path $destRun, $destDocs | Out-Null

# Dateien aus dem Run-Branch uebernehmen (via git archive -> sauber ohne Branch-Wechsel)
$tmpTar = Join-Path $env:TEMP "$RunId.tar"
git archive --format=tar -o $tmpTar $runBranch
tar -xf $tmpTar -C $destRun
Remove-Item $tmpTar -Force

# Web-Simulation (10_web_sim) nach docs/runs/<RunId>/ kopieren, falls vorhanden
$webSrc = Join-Path $destRun "10_web_sim"
if (Test-Path $webSrc) {
    Copy-Item -Recurse -Force "$webSrc\*" $destDocs
    Write-Host "Web-Simulation nach $destDocs kopiert."
}

# metrics.json auslesen und docs/runs.json automatisch aktualisieren
$metricsPath = Join-Path $destRun "11_report\metrics.json"
if (-not (Test-Path $metricsPath)) { $metricsPath = Join-Path $destRun "10_report\metrics.json" }

if (Test-Path $metricsPath) {
    $m = Get-Content $metricsPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $runsFile = "docs/runs.json"
    $list = @()
    if (Test-Path $runsFile) {
        $existing = Get-Content $runsFile -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($item in $existing) {
            if ($item.run_id -ne $RunId) { $list += $item }
        }
    }
    $thumb = if (Test-Path "$destDocs/assets/marketing_iso.png") { "runs/$RunId/assets/marketing_iso.png" }
             elseif (Test-Path "$destRun/09_marketing/gdra_marketing_iso.png") { "../$destRun/09_marketing/gdra_marketing_iso.png" }
             else { "runs/run-01-erstlauf/assets/marketing_iso.png" }

    $entry = [ordered]@{
        run_id           = $RunId
        title            = "$RunId – GDRA Rinchnach"
        date             = (Get-Date -Format "yyyy-MM-dd")
        spec_version     = if ($m.spec_version) { "$($m.spec_version)" } else { "2.0" }
        model            = if ($m.model_name) { "$($m.model_name)" } else { "AI-Agent" }
        duration_minutes = if ($m.duration_minutes) { [int][math]::Round($m.duration_minutes) } else { 0 }
        clarifications   = if ($m.autonomy) { [int]$m.autonomy.user_clarifications_needed } else { 0 }
        total_score      = [int]$m.scores.total_score
        scores           = [ordered]@{
            completeness = [int]$m.scores.completeness.score
            engineering  = [int]$m.scores.engineering_normative_correctness.score
            consistency  = [int]$m.scores.cross_artifact_consistency.score
            quality      = [int]$m.scores.graphical_cad_manufacturing_quality.score
            autonomy     = [int]$m.scores.autonomy_robustness_efficiency.score
        }
        highlights       = "Archivierter Clean-Room-Lauf ($RunId)."
        tooling          = if ($m.environment.artcraft_apps_used) { ($m.environment.artcraft_apps_used -join ", ") } else { "ArtCraft MCP" }
        page_url         = "runs/$RunId/index.html"
        repo_path        = "runs/$RunId"
        thumb            = $thumb
    }
    $list += $entry
    $list | ConvertTo-Json -Depth 6 | Set-Content -Path $runsFile -Encoding UTF8
    Write-Host "docs/runs.json um '$RunId' (Score $($entry.total_score)/100) erweitert." -ForegroundColor Green
} else {
    Write-Warning "Keine metrics.json unter $destRun gefunden – docs/runs.json manuell pruefen."
}

Write-Host ""
Write-Host "Archivierung abgeschlossen! Pruefe mit 'git status', committe auf main und pushe zu GitHub." -ForegroundColor Green
