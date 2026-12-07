$ErrorActionPreference = "Stop"

Write-Host "=== Matrix Hydro Windows 工具链检查 ===" -ForegroundColor Cyan

$required = @("cmake", "gfortran")
$missing = @()

foreach ($name in $required) {
    $command = Get-Command $name -ErrorAction SilentlyContinue
    if ($null -eq $command) {
        Write-Host "[缺失] $name" -ForegroundColor Red
        $missing += $name
    }
    else {
        Write-Host "[找到] $name -> $($command.Source)" -ForegroundColor Green
    }
}

$optional = @("ninja", "mingw32-make", "git")
foreach ($name in $optional) {
    $command = Get-Command $name -ErrorAction SilentlyContinue
    if ($null -eq $command) {
        Write-Host "[可选工具未在 PATH 中找到] $name" -ForegroundColor Yellow
    }
    else {
        Write-Host "[找到] $name -> $($command.Source)" -ForegroundColor Green
    }
}

if (Get-Command cmake -ErrorAction SilentlyContinue) {
    Write-Host "`n--- CMake ---"
    & cmake --version
}
if (Get-Command gfortran -ErrorAction SilentlyContinue) {
    Write-Host "`n--- GNU Fortran ---"
    & gfortran --version | Select-Object -First 1
}

# Python 版本检查，不使用内嵌 python -c 命令。
$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $pythonCommand) {
    $pythonCommand = Get-Command python3 -ErrorAction SilentlyContinue
}

if ($null -eq $pythonCommand) {
    Write-Host "[缺失] Python 3.8 或更高版本" -ForegroundColor Red
    $missing += "Python 3.8+"
}
else {
    $pythonPath = $pythonCommand.Source
    if ([string]::IsNullOrWhiteSpace($pythonPath)) {
        $pythonPath = $pythonCommand.Definition
    }

    $pythonVersionOutput = & $pythonPath --version 2>&1
    $pythonVersionText = ($pythonVersionOutput | Out-String).Trim()
    Write-Host "`n--- Python ---"
    Write-Host "$pythonVersionText"

    if ($pythonVersionText -match 'Python\s+(\d+)\.(\d+)(?:\.(\d+))?') {
        $pythonMajor = [int]$Matches[1]
        $pythonMinor = [int]$Matches[2]

        if ($pythonMajor -lt 3 -or
            ($pythonMajor -eq 3 -and $pythonMinor -lt 8)) {
            Write-Host "[版本过低] 要求 Python 3.8 或更高版本" -ForegroundColor Red
            $missing += "Python 3.8+"
        }
        else {
            Write-Host "[找到] Python -> $pythonPath" -ForegroundColor Green
        }
    }
    else {
        Write-Host "[无法识别] Python 版本信息：$pythonVersionText" -ForegroundColor Red
        $missing += "Python 3.8+"
    }
}

# 即使生成器不在 PATH 中，也检查现有 CMake 构建缓存。
$repoRoot = Split-Path -Parent $PSScriptRoot
$cachePath = Join-Path $repoRoot "build/CMakeCache.txt"
$cachedGenerator = ""
$cachedMakeProgram = ""

if (Test-Path -LiteralPath $cachePath) {
    $cacheLines = Get-Content -LiteralPath $cachePath

    $generatorLine = $cacheLines |
        Where-Object { $_ -match '^CMAKE_GENERATOR:INTERNAL=' } |
        Select-Object -First 1

    if ($generatorLine) {
        $cachedGenerator = $generatorLine.Substring($generatorLine.IndexOf("=") + 1).Trim()
    }

    $makeProgramLine = $cacheLines |
        Where-Object { $_ -match '^CMAKE_MAKE_PROGRAM:[^=]+=' } |
        Select-Object -First 1

    if ($makeProgramLine -and
        $makeProgramLine -match '^CMAKE_MAKE_PROGRAM:[^=]+=(.*)$') {
        $cachedMakeProgram = $Matches[1].Trim()
    }
}

if ($cachedGenerator -and
    $cachedMakeProgram -and
    (Test-Path -LiteralPath $cachedMakeProgram)) {
    Write-Host "`n[缓存] 已配置生成器：$cachedGenerator" -ForegroundColor Green
    Write-Host "[缓存] 构建工具路径：$cachedMakeProgram" -ForegroundColor Green
}
elseif (-not (Get-Command ninja -ErrorAction SilentlyContinue) -and
        -not (Get-Command mingw32-make -ErrorAction SilentlyContinue)) {
    Write-Warning "PATH 中未找到 Ninja 或 mingw32-make。若没有可复用的 CMake 缓存，请将生成器所在目录加入 PATH。"
}

if ($missing.Count -gt 0) {
    Write-Error "缺少必需工具：$($missing -join ', ')。请检查 docs/windows-toolchain.md。"
    exit 1
}

Write-Host "`n环境检查完成。" -ForegroundColor Cyan
