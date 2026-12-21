<#
.SYNOPSIS
    Archiviert einen abgeschlossenen Clean-Room-Branch (run/<RunId>) nach runs/<RunId>/
    und docs/runs/<RunId>/ auf main und aktualisiert docs/runs.json fuer das Leaderboard.
    Hinweis: Auf dem Branch 'main' ausfuehren (vorher Ergebnisse auf run/<RunId> committen!).
.EXAMPLE
    git add -A; git commit -m "Complete run-02-skid-v2"; git checkout main
    .\scripts\archive_run.ps1 -RunId "run-02-skid-v2"
#>
param(
    [Parameter(Mandatory=$true)]
    [string]$RunId
)

$ErrorActionPreference = "Stop"
$runBranch = "run/$RunId"

function Get-ScoreVal($obj, $keys) {
    foreach ($k in $keys) {
        if ($null -ne $obj.$k) {
            $v = $obj.$k
            if ($v -is [int] -or $v -is [long] -or $v -is [double]) { return [int][math]::Round($v) }
            if ($null -ne $v.score) { return [int][math]::Round($v.score) }
        }
    }
    return 0
}

$curBranch = (git rev-parse --abbrev-ref HEAD).Trim()
if ($curBranch -ne "main") {
    Write-Error "Bitte zuerst auf 'main' wechseln (vorher auf '$curBranch' committen: git add -A; git commit -m 'Complete $RunId'; git checkout main)."
    exit 1
}

git show-ref --verify --quiet "refs/heads/$runBranch"
if ($LASTEXITCODE -ne 0) {
    Write-Error "Branch '$runBranch' existiert nicht."
    exit 1
}

$destRun = "runs/$RunId"
$destDocs = "docs/runs/$RunId"
New-Item -ItemType Directory -Force -Path $destRun, $destDocs | Out-Null

# Dateien aus dem Run-Branch uebernehmen (via git archive)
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

# Fallback-Thumbnail sicherstellen
$thumb = "runs/run-01-erstlauf/assets/marketing_iso.png"
if (Test-Path "$destDocs/assets/gdra_marketing_iso.png") {
    $thumb = "runs/$RunId/assets/gdra_marketing_iso.png"
} elseif (Test-Path "$destDocs/assets/marketing_iso.png") {
    $thumb = "runs/$RunId/assets/marketing_iso.png"
} elseif (Test-Path "$destRun/09_marketing/gdra_marketing_iso.png") {
    New-Item -ItemType Directory -Force -Path "$destDocs/assets" | Out-Null
    Copy-Item "$destRun/09_marketing/gdra_marketing_iso.png" "$destDocs/assets/gdra_marketing_iso.png" -Force
    $thumb = "runs/$RunId/assets/gdra_marketing_iso.png"
}

# metrics.json auslesen (unterstuetzt v1.0 und v2.0 Schemas)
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

    $clarif = 0
    if ($null -ne $m.autonomy) {
        if ($null -ne $m.autonomy.user_questions_asked) { $clarif = [int]$m.autonomy.user_questions_asked }
        elseif ($null -ne $m.autonomy.user_clarifications_needed) { $clarif = [int]$m.autonomy.user_clarifications_needed }
    }

    $apps = @()
    if ($null -ne $m.artcraft_apps_used) { $apps = $m.artcraft_apps_used }
    elseif ($null -ne $m.environment -and $null -ne $m.environment.artcraft_apps_used) { $apps = $m.environment.artcraft_apps_used }
    $toolingShort = ($apps | ForEach-Object { ($_ -split '\(')[0].Trim() }) -join ", "
    if (-not $toolingShort) { $toolingShort = "ArtCraft MCP" }

    $specVer = if ($m.spec_version) { "$($m.spec_version)" } else { "2.0" }
    $dateStr = if ($m.timestamp_start) { "$($m.timestamp_start)".Substring(0, 10) } else { (Get-Date -Format "yyyy-MM-dd") }

    $entry = [ordered]@{
        run_id           = $RunId
        title            = "$RunId (v$specVer) – GDRA Rinchnach"
        date             = $dateStr
        spec_version     = $specVer
        model            = if ($m.model_name) { "$($m.model_name)" } else { "AI-Agent" }
        duration_minutes = if ($m.duration_minutes) { [int][math]::Round([double]$m.duration_minutes) } else { 0 }
        clarifications   = $clarif
        total_score      = [int]$m.scores.total_score
        scores           = [ordered]@{
            completeness = Get-ScoreVal $m.scores @("completeness")
            engineering  = Get-ScoreVal $m.scores @("engineering_normative_correctness", "engineering")
            consistency  = Get-ScoreVal $m.scores @("cross_artifact_consistency", "consistency")
            quality      = Get-ScoreVal $m.scores @("cad_graphics_manufacturing_sim_quality", "graphical_cad_manufacturing_quality", "quality")
            autonomy     = Get-ScoreVal $m.scores @("autonomy_robustness_efficiency", "autonomy")
        }
        highlights       = "Spec v$specVer Clean-Room-Lauf: DVGW-Recherche, Warmwasser 90/70 C + W-SAV, Skidbauweise (0 Kollisionen), OrcaSlicer Headless-Slicing (Anycubic Chiron) & 3D-PCV-Strömungssimulation."
        tooling          = $toolingShort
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
