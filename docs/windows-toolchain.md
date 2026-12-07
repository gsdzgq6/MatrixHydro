# Windows 开发环境与已验证工具链

## 1. 当前开发环境

项目负责人已成功配置并测试以下环境：

| 工具 | 版本 | 位置 |
|---|---|---|
| GNU Fortran | 16.1.0 | `D:\msys64\mingw64\bin\gfortran.exe` |
| CMake | 4.4.3 | `D:\Program Files\CMake\bin\cmake.exe` |
| Ninja | 1.13.2 | `X:\Fortran运行环境配置\tools\mingw64\bin\ninja.exe` |
| Python | 3.8 或更高版本 | Windows 本机路径由 `Get-Command python` 确认 |
| Git | 已检测到 | `d:\Program Files\Git\cmd\git.exe` |

编译器来自 MSYS2 **MINGW64** 环境，不是 UCRT64。不要仅因为早期示例提到 UCRT64 就重新安装或迁移。

## 2. PowerShell 执行策略

如果当前执行策略阻止本地脚本运行，且组织策略允许，可仅对当前 PowerShell 进程设置：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
```

该设置只对当前 PowerShell 进程有效。不要仅为运行项目脚本而修改整台机器的执行策略。

## 3. 检查工具

```powershell
Get-Command cmake
Get-Command gfortran
Get-Command ninja
Get-Command git
Get-Command python

cmake --version
gfortran --version
ninja --version
python --version
```

如果 `Get-Command ninja` 找不到 Ninja，但当前 `build/CMakeCache.txt` 中保存的 Ninja 路径仍然有效，已有构建目录仍可继续使用。

如需在没有可复用构建缓存的情况下重新配置，可将已知工具目录临时加入当前 PowerShell 进程的 PATH：

```powershell
$env:Path = "X:\Fortran运行环境配置\tools\mingw64\bin;$env:Path"
Get-Command ninja
ninja --version
```

## 4. 配置、构建和测试

```powershell
.\scripts\Check-Environment.ps1
.\scripts\Configure.ps1
.\scripts\Build.ps1
.\scripts\Test.ps1
```

`Configure.ps1` 在 `-Generator Auto` 模式下，按以下顺序选择生成器：

1. 如果当前构建目录已有有效的 `CMakeCache.txt`，优先复用其中的生成器和构建工具绝对路径。
2. 如果没有可复用缓存，则优先选择 PATH 中的 Ninja。
3. 如果没有 Ninja，则选择 PATH 中的 mingw32-make。
4. 如果两者都不可用，则报告明确错误。

CMake 不允许在同一个构建目录中切换生成器。如果需要更换生成器，请使用新的构建目录，例如：

```powershell
.\scripts\Configure.ps1 -BuildDir build-new -Generator Ninja
```

不要手工编辑 `CMakeCache.txt`。

## 5. Python 与架构检查

默认启用架构检查时，CMake 在 `BUILD_TESTING=ON` 的配置阶段会查找 Python 3.8 或更高版本。架构检查程序只使用 Python 标准库，不需要安装第三方包。

```powershell
python --version
.\scripts\Check-Architecture.ps1
ctest --test-dir build -R ARCH- --output-on-failure
```

PowerShell 入口通过 `python --version` 检查版本，不再在 PowerShell 命令中嵌入 Python `-c` 表达式。

如果需要输出 JSON 检查报告：

```powershell
.\scripts\Check-Architecture.ps1 -JsonReport reports/generated/architecture-check.json
```

## 6. 当前验证范围

编译器烟雾测试和架构静态检查只验证工具链、构建流程及依赖约束，不代表已经验证 Matrix Hydro 的物理模型、WAMIT 解析、坐标变换或水动力载荷。
