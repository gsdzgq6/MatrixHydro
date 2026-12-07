param(
    [string]$Root = (Split-Path -Parent $PSScriptRoot),
    [string]$Config = "docs/architecture/architecture-check-config.json",
    [string]$JsonReport = "",
    [switch]$Quiet
)

$ErrorActionPreference = "Stop"

# 查找 Python 解释器。
$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $pythonCommand) {
    $pythonCommand = Get-Command python3 -ErrorAction SilentlyContinue
}
if ($null -eq $pythonCommand) {
    throw "未找到 Python。架构检查工具只使用 Python 标准库，请安装 Python 3.8 或更高版本并加入 PATH。"
}

$pythonPath = $pythonCommand.Source
if ([string]::IsNullOrWhiteSpace($pythonPath)) {
    $pythonPath = $pythonCommand.Definition
}

# 使用 --version 检查版本，避免在 PowerShell 命令中嵌入 Python 表达式。
$pythonVersionOutput = & $pythonPath --version 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "无法执行 Python 解释器：$pythonPath"
}

$pythonVersionText = ($pythonVersionOutput | Out-String).Trim()
if ($pythonVersionText -notmatch 'Python\s+(\d+)\.(\d+)(?:\.(\d+))?') {
    throw "无法识别 Python 版本信息：$pythonVersionText"
}

$pythonMajor = [int]$Matches[1]
$pythonMinor = [int]$Matches[2]

if ($pythonMajor -lt 3 -or
    ($pythonMajor -eq 3 -and $pythonMinor -lt 8)) {
    throw ("架构检查工具要求 Python 3.8 或更高版本。当前版本：{0}，解释器：{1}" -f $pythonVersionText, $pythonPath)
}

$repoRoot = (Resolve-Path -LiteralPath $Root).Path
$scriptPath = Join-Path $repoRoot "scripts/check_architecture.py"

if (-not (Test-Path -LiteralPath $scriptPath)) {
    throw "未找到架构检查程序：$scriptPath"
}

$argsList = @(
    $scriptPath,
    "--root", $repoRoot,
    "--config", $Config
)

if ($JsonReport) {
    $argsList += @("--json-report", $JsonReport)
}
if ($Quiet) {
    $argsList += "--quiet"
}

Write-Host "Matrix Hydro 架构检查" -ForegroundColor Cyan
Write-Host "项目目录：$repoRoot"
Write-Host "Python：$pythonPath"
Write-Host "Python 版本：$pythonVersionText"

& $pythonPath @argsList
$exitCode = $LASTEXITCODE

if ($exitCode -eq 0) {
    Write-Host "架构检查通过。" -ForegroundColor Green
}
elseif ($exitCode -eq 1) {
    Write-Host "发现架构违规，请根据报告修复。" -ForegroundColor Red
}
else {
    Write-Host "架构检查未能完成，请检查配置或运行环境。" -ForegroundColor Yellow
}

exit $exitCode
