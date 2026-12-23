<#
.SYNOPSIS
    Archiviert einen abgeschlossenen Clean-Room-Branch (run/<RunId>) nach runs/<RunId>/
    und docs/runs/<RunId>/ auf main und aktualisiert docs/runs.json fuer das Leaderboard.
    Unterstuetzt v4.0 Blind Runs (eval_metrics.json) sowie v1-v3 Self-Scored Runs.
.EXAMPLE
    git add -A; git commit -m "Complete run-04-blind-v4"; git checkout main
    .\scripts\archive_run.ps1 -RunId "run-04-blind-v4"
    # Nach externem Judge-Lauf (eval_metrics.json erzeugt):
    .\scripts\archive_run.ps1 -RunId "run-04-blind-v4" -MetricsOnly
#>
param(
    [Parameter(Mandatory=$true)]
    [string]$RunId,
    [switch]$MetricsOnly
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

$destRun = "runs/$RunId"
$destDocs = "docs/runs/$RunId"

if (-not $MetricsOnly) {
    git show-ref --verify --quiet "refs/heads/$runBranch"
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Branch '$runBranch' existiert nicht."
        exit 1
    }

    New-Item -ItemType Directory -Force -Path $destRun, $destDocs | Out-Null

    # Dateien aus dem Run-Branch uebernehmen (via git archive)
    $tmpTar = Join-Path $env:TEMP "$RunId.tar"
    git archive --format=tar -o $tmpTar $runBranch
    tar -xf $tmpTar -C $destRun
    Remove-Item $tmpTar -Force

    # Externen Laufzeit-Timer (falls durch start_run.ps1 angelegt) als run_meta.json sichern
    $metaTemp = Join-Path $env:TEMP "ai_eng_run_$RunId.json"
    $metaDest = Join-Path $destRun "run_meta.json"
    if ((Test-Path $metaTemp) -and (-not (Test-Path $metaDest))) {
        $meta = Get-Content $metaTemp -Raw -Encoding UTF8 | ConvertFrom-Json
        $tStart = [DateTimeOffset]::Parse($meta.timestamp_start)
        $tEnd = [DateTimeOffset]::Now
        $durMin = [math]::Round(($tEnd - $tStart).TotalMinutes, 1)
        $metaOut = [ordered]@{
            run_id           = $RunId
            spec_version     = $meta.spec_version
            timestamp_start  = $meta.timestamp_start
            timestamp_end    = $tEnd.ToString("yyyy-MM-ddTHH:mm:ssK")
            duration_minutes = $durMin
        }
        $metaOut | ConvertTo-Json | Set-Content -Path $metaDest -Encoding UTF8
        Write-Host "Externe Laufzeit gespeichert: $durMin Min. -> $metaDest" -ForegroundColor Cyan
    }

    # Web-Simulation (10_web_sim) nach docs/runs/<RunId>/ kopieren, falls vorhanden
    $webSrc = Join-Path $destRun "10_web_sim"
    if (Test-Path $webSrc) {
        Copy-Item -Recurse -Force "$webSrc\*" $destDocs
        Write-Host "Web-Simulation nach $destDocs kopiert."
    }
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

# metrics.json auslesen (Prioritaet: v4.0 Blind Judge -> v3.0 -> v2.0 -> v1.0)
$metricsPath = Join-Path $destRun "eval_metrics.json"
if (-not (Test-Path $metricsPath)) { $metricsPath = Join-Path $destRun "08_report\metrics.json" }
if (-not (Test-Path $metricsPath)) { $metricsPath = Join-Path $destRun "11_report\metrics.json" }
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
    if ($null -ne $m.efficiency -and $null -ne $m.efficiency.user_questions_asked) { $clarif = [int]$m.efficiency.user_questions_asked }
    elseif ($null -ne $m.autonomy) {
        if ($null -ne $m.autonomy.user_questions_asked) { $clarif = [int]$m.autonomy.user_questions_asked }
        elseif ($null -ne $m.autonomy.user_clarifications_needed) { $clarif = [int]$m.autonomy.user_clarifications_needed }
    }

    $apps = @()
    if ($null -ne $m.artcraft_apps_used) { $apps = $m.artcraft_apps_used }
    elseif ($null -ne $m.environment -and $null -ne $m.environment.artcraft_apps_used) { $apps = $m.environment.artcraft_apps_used }
    $toolingShort = ($apps | ForEach-Object { ($_ -split '\(')[0].Trim() }) -join ", "
    if (-not $toolingShort) { $toolingShort = "ArtCraft MCP" }

    $specVer = if ($m.spec_version) { "$($m.spec_version)" } else { "4.0" }
    $dateStr = if ($m.timestamp_start) { "$($m.timestamp_start)".Substring(0, 10) } else { (Get-Date -Format "yyyy-MM-dd") }
    $scrPct  = if ($null -ne $m.compliance -and $null -ne $m.compliance.spec_compliance_pct) { [double]$m.compliance.spec_compliance_pct } else { $null }
    $fpyPct  = if ($null -ne $m.efficiency -and $null -ne $m.efficiency.first_pass_yield_pct) { [double]$m.efficiency.first_pass_yield_pct } else { $null }
    $tCalls  = if ($null -ne $m.efficiency -and $null -ne $m.efficiency.tool_calls_total) { [int]$m.efficiency.tool_calls_total } else { $null }
    $evalBy  = if ($m.evaluator) { "$($m.evaluator)" } else { "self" }
    $hasWeb  = Test-Path "$destDocs/index.html"

    $entry = [ordered]@{
        run_id               = $RunId
        title                = "$RunId (v$specVer) – GDRA Rinchnach"
        date                 = $dateStr
        spec_version         = $specVer
        scope                = if ($m.scope) { "$($m.scope)" } else { "full" }
        evaluator            = $evalBy
        model                = if ($m.model_name) { "$($m.model_name)" } else { "AI-Agent" }
        duration_minutes     = if ($m.duration_minutes) { [int][math]::Round([double]$m.duration_minutes) } else { 0 }
        clarifications       = $clarif
        spec_compliance_pct  = $scrPct
        first_pass_yield_pct = $fpyPct
        tool_calls_total     = $tCalls
        total_score          = [int]$m.scores.total_score
        scores               = [ordered]@{
            completeness = Get-ScoreVal $m.scores @("completeness")
            engineering  = Get-ScoreVal $m.scores @("engineering_normative_correctness", "engineering")
            consistency  = Get-ScoreVal $m.scores @("cross_artifact_consistency", "consistency")
            quality      = Get-ScoreVal $m.scores @("cad_graphics_quality", "cad_graphics_manufacturing_sim_quality", "graphical_cad_manufacturing_quality", "quality")
            autonomy     = Get-ScoreVal $m.scores @("autonomy_efficiency", "autonomy_robustness_efficiency", "autonomy")
        }
        highlights           = "Spec v$specVer Clean-Room-Lauf ($RunId, Evaluator: $evalBy)."
        tooling              = $toolingShort
        page_url             = if ($hasWeb) { "runs/$RunId/index.html" } else { "https://github.com/cloasdata/e2e-engineering-test/tree/main/runs/$RunId" }
        repo_path            = "runs/$RunId"
        thumb                = $thumb
    }
    $list += $entry
    $list | ConvertTo-Json -Depth 6 | Set-Content -Path $runsFile -Encoding UTF8
    Write-Host "docs/runs.json um '$RunId' (Score $($entry.total_score)/100, Evaluator: $evalBy) erweitert." -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "Blind-Lauf erfolgreich nach $destRun archiviert (noch keine eval_metrics.json vorhanden)." -ForegroundColor Yellow
    Write-Host "Naechster Schritt – Unabhaengigen Judge auf main starten:"
    Write-Host "  Prompt: 'Fuehre eval/judge_prompt.md fuer runs/$RunId aus.'"
    Write-Host "  Danach: .\scripts\archive_run.ps1 -RunId '$RunId' -MetricsOnly"
}

Write-Host ""
Write-Host "Fertig! Pruefe mit 'git status', committe auf main und pushe bei Bedarf zu GitHub." -ForegroundColor Green
