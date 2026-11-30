$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

Write-Host "[1/5] Building and starting TalkTrolley..." -ForegroundColor Cyan
docker compose up -d --build
if ($LASTEXITCODE -ne 0) { throw "Docker Compose failed to build or start." }

Write-Host "[2/5] Waiting for the app on http://localhost:3000 ..." -ForegroundColor Cyan
$ready = $false
$page = $null
for ($i = 0; $i -lt 50; $i++) {
    try {
        $page = Invoke-WebRequest -Uri "http://localhost:3000/" -UseBasicParsing -TimeoutSec 4
        if ($page.StatusCode -eq 200 -and $page.Content -match "TalkTrolley") { $ready = $true; break }
    } catch { Start-Sleep -Seconds 2 }
}
if (-not $ready) { throw "Frontend did not return the TalkTrolley app page." }

Write-Host "[3/5] Checking built frontend assets..." -ForegroundColor Cyan
$scriptMatch = [regex]::Match($page.Content, 'src="([^"]+\.js)"')
if (-not $scriptMatch.Success) { throw "Could not find the compiled JavaScript bundle in the page." }
$scriptUrl = "http://localhost:3000" + $scriptMatch.Groups[1].Value
$bundle = Invoke-WebRequest -Uri $scriptUrl -UseBasicParsing -TimeoutSec 10
if ($bundle.StatusCode -ne 200 -or $bundle.Content.Length -lt 1000) { throw "The compiled JavaScript bundle is missing or unexpectedly small." }
if ($bundle.Content -notmatch "Tap to talk") { throw "The served JavaScript bundle does not contain the TalkTrolley interface text." }

$styleMatch = [regex]::Match($page.Content, 'href="([^"]+\.css)"')
if ($styleMatch.Success) {
    $styleUrl = "http://localhost:3000" + $styleMatch.Groups[1].Value
    $style = Invoke-WebRequest -Uri $styleUrl -UseBasicParsing -TimeoutSec 10
    if ($style.StatusCode -ne 200) { throw "The frontend stylesheet could not be loaded." }
}

Write-Host "[4/5] Checking API health through nginx..." -ForegroundColor Cyan
$health = Invoke-RestMethod -Uri "http://localhost:3000/api/health" -TimeoutSec 5
if ($health.status -ne "ok" -or $health.data_source -ne "simulated") { throw "API health or demo-data disclosure check failed." }

Write-Host "[5/5] Exercising add, compare, choose and confirm..." -ForegroundColor Cyan
$sessionId = [guid]::NewGuid().ToString()
$addBody = @{
    session_id = $sessionId
    transcript = "2 litre doodh, ek bread, 10 eggs, tomato 1 kilo beku"
    language = "auto"
} | ConvertTo-Json
$added = Invoke-RestMethod -Method Post -Uri "http://localhost:3000/api/converse" -ContentType "application/json" -Body $addBody
if ($added.list.Count -ne 4) { throw "Expected four grocery item types; received $($added.list.Count)." }

$comparison = Invoke-RestMethod -Method Post -Uri "http://localhost:3000/api/compare/$sessionId"
if ($comparison.platforms.Count -ne 2 -or $comparison.source -ne "simulated") { throw "Expected two simulated retailer quotes." }

$chooseBody = @{
    session_id = $sessionId
    transcript = "go with $($comparison.recommended_platform)"
    language = "en"
} | ConvertTo-Json
$chosen = Invoke-RestMethod -Method Post -Uri "http://localhost:3000/api/converse" -ContentType "application/json" -Body $chooseBody
if ($chosen.state -ne "awaiting_confirmation") { throw "Retailer selection did not wait for explicit confirmation." }

$confirmBody = @{ session_id = $sessionId; transcript = "yes, continue"; language = "en" } | ConvertTo-Json
$confirmed = Invoke-RestMethod -Method Post -Uri "http://localhost:3000/api/converse" -ContentType "application/json" -Body $confirmBody
if ($confirmed.state -ne "handoff_ready") { throw "Explicit confirmation did not reach handoff_ready." }
if ($confirmed.assistant_message -notmatch "no order was placed") { throw "Handoff did not disclose that no order was placed." }

Write-Host "PASS: UI assets, API, Kanglish parsing, comparison and approval flow." -ForegroundColor Green
Write-Host "Open http://localhost:3000. Containers remain running; stop with 'docker compose down'."
