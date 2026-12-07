param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$ModuleId,

    [string]$BuildDir = "build"
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot

if ([System.IO.Path]::IsPathRooted($BuildDir)) {
    $buildPath = $BuildDir
}
else {
    $buildPath = Join-Path $repoRoot $BuildDir
}

if (-not (Test-Path (Join-Path $buildPath "CTestTestfile.cmake"))) {
    throw "CTest configuration not found. Run Configure.ps1 first."
}

$pattern = [regex]::Escape($ModuleId)

# Check that at least one test matches before invoking CTest. This avoids
# treating CTest's "No tests were found" message as a successful module run.
$jsonOutput = & ctest --test-dir $buildPath --show-only=json-v1
if ($LASTEXITCODE -ne 0) {
    throw "Unable to query registered CTest tests."
}

try {
    $testManifest = ($jsonOutput -join "`n") | ConvertFrom-Json
}
catch {
    throw "Unable to parse CTest test manifest: $($_.Exception.Message)"
}

$matchingTests = @($testManifest.tests | Where-Object { $_.name -match $pattern })
if ($matchingTests.Count -eq 0) {
    throw "No registered CTest cases match module ID '$ModuleId'."
}

Write-Host "Running $($matchingTests.Count) test(s) matching module ID: $ModuleId"

& ctest --test-dir $buildPath --output-on-failure -R $pattern

if ($LASTEXITCODE -ne 0) {
    throw "Tests for '$ModuleId' failed with exit code $LASTEXITCODE."
}

Write-Host "Selected module tests completed." -ForegroundColor Green
