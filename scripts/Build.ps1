param(
    [string]$BuildDir = "build",
    [ValidateSet("Debug", "Release", "RelWithDebInfo", "MinSizeRel")]
    [string]$Configuration = "Debug"
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot

if ([System.IO.Path]::IsPathRooted($BuildDir)) {
    $buildPath = $BuildDir
}
else {
    $buildPath = Join-Path $repoRoot $BuildDir
}

$cachePath = Join-Path $buildPath "CMakeCache.txt"
if (-not (Test-Path $cachePath)) {
    throw "CMake build directory is not configured. Run .\scripts\Configure.ps1 first."
}

$cacheLine = Get-Content $cachePath |
    Where-Object { $_ -match '^CMAKE_BUILD_TYPE:STRING=' } |
    Select-Object -First 1

$cachedConfiguration = ""
if ($cacheLine) {
    $cachedConfiguration = $cacheLine -replace '^CMAKE_BUILD_TYPE:STRING=', ''
}

if ($cachedConfiguration -and $cachedConfiguration -ne $Configuration) {
    throw "Build directory is configured as '$cachedConfiguration'. Run .\scripts\Configure.ps1 -Configuration $Configuration first, or use a separate build directory."
}

& cmake --build $buildPath --parallel

if ($LASTEXITCODE -ne 0) {
    throw "Build failed with exit code $LASTEXITCODE."
}

Write-Host "Build completed ($Configuration)." -ForegroundColor Green
