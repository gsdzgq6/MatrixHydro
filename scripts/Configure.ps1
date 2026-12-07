param(
    [string]$BuildDir = "build",
    [ValidateSet("Auto", "Ninja", "MinGW Makefiles")]
    [string]$Generator = "Auto",
    [ValidateSet("Debug", "Release", "RelWithDebInfo", "MinSizeRel")]
    [string]$Configuration = "Debug"
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot

# 先解析构建目录，以便读取已有的 CMake 缓存。
if ([System.IO.Path]::IsPathRooted($BuildDir)) {
    $buildPath = $BuildDir
}
else {
    $buildPath = Join-Path $repoRoot $BuildDir
}

$cmakeCommand = Get-Command cmake -ErrorAction SilentlyContinue
$fortranCommand = Get-Command gfortran -ErrorAction SilentlyContinue

if ($null -eq $cmakeCommand) {
    throw "未找到 CMake，请检查 PATH 和 docs/windows-toolchain.md。"
}
if ($null -eq $fortranCommand) {
    throw "未找到 gfortran，请检查 PATH 和 docs/windows-toolchain.md。"
}

# 读取现有构建目录中缓存的生成器和构建工具路径。
$cachePath = Join-Path $buildPath "CMakeCache.txt"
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

$ninjaCommand = Get-Command ninja -ErrorAction SilentlyContinue
$makeCommand = Get-Command mingw32-make -ErrorAction SilentlyContinue

# Auto 模式优先复用当前 build 目录的生成器，避免 PATH 变化导致误报。
if ($Generator -eq "Auto") {
    if ($cachedGenerator -eq "Ninja" -or
        $cachedGenerator -eq "MinGW Makefiles") {
        $selectedGenerator = $cachedGenerator
        Write-Host "检测到已有 CMake 缓存，将复用生成器：$selectedGenerator" -ForegroundColor Cyan
    }
    elseif ($null -ne $ninjaCommand) {
        $selectedGenerator = "Ninja"
    }
    elseif ($null -ne $makeCommand) {
        $selectedGenerator = "MinGW Makefiles"
    }
    else {
        throw "未找到可用的构建生成器。当前 build 目录没有可复用的 CMake 生成器缓存。请将 Ninja 或 mingw32-make 所在目录加入 PATH 后重试。"
    }
}
else {
    $selectedGenerator = $Generator
}

# CMake 不允许在同一个构建目录中切换生成器。
if ($cachedGenerator -and $cachedGenerator -ne $selectedGenerator) {
    throw "当前构建目录使用生成器 '$cachedGenerator'，不能直接切换为 '$selectedGenerator'。请使用新的 BuildDir，例如 -BuildDir build-ninja，或继续使用原生成器。"
}

# 优先使用缓存中的绝对路径；其次使用当前 PATH 中找到的工具。
$makeProgram = ""
if ($selectedGenerator -eq "Ninja") {
    if ($cachedGenerator -eq "Ninja" -and
        $cachedMakeProgram -and
        (Test-Path -LiteralPath $cachedMakeProgram)) {
        $makeProgram = $cachedMakeProgram
    }
    elseif ($null -ne $ninjaCommand) {
        $makeProgram = $ninjaCommand.Source
    }
    else {
        throw "当前生成器为 Ninja，但既没有可用的缓存 ninja.exe 路径，也没有在 PATH 中找到 ninja。请恢复 Ninja 路径或使用已有构建目录。"
    }
}
elseif ($selectedGenerator -eq "MinGW Makefiles") {
    if ($cachedGenerator -eq "MinGW Makefiles" -and
        $cachedMakeProgram -and
        (Test-Path -LiteralPath $cachedMakeProgram)) {
        $makeProgram = $cachedMakeProgram
    }
    elseif ($null -ne $makeCommand) {
        $makeProgram = $makeCommand.Source
    }
    else {
        throw "当前生成器为 MinGW Makefiles，但既没有可用的缓存 mingw32-make.exe 路径，也没有在 PATH 中找到 mingw32-make。"
    }
}

$compilerPath = $fortranCommand.Source
$cmakePath = $cmakeCommand.Source

Write-Host "项目目录      : $repoRoot"
Write-Host "构建目录      : $buildPath"
Write-Host "生成器        : $selectedGenerator"
Write-Host "构建工具      : $makeProgram"
Write-Host "构建配置      : $Configuration"
Write-Host "Fortran 编译器: $compilerPath"

$cmakeArgs = @(
    "-S", $repoRoot,
    "-B", $buildPath,
    "-G", $selectedGenerator,
    "-DCMAKE_Fortran_COMPILER=$compilerPath",
    "-DCMAKE_BUILD_TYPE=$Configuration",
    "-DBUILD_TESTING=ON"
)

if ($makeProgram) {
    $cmakeArgs += "-DCMAKE_MAKE_PROGRAM=$makeProgram"
}

& $cmakePath @cmakeArgs

if ($LASTEXITCODE -ne 0) {
    throw "CMake 配置失败，退出代码：$LASTEXITCODE"
}

Write-Host "CMake 配置完成。" -ForegroundColor Green
