# 工程脚本使用说明

本目录包含 Windows 工程执行脚本和跨平台静态检查程序。所有命令均从 Matrix Hydro 仓库根目录执行。

## 常用命令

```powershell
# 检查 Windows 编译环境
.\scripts\Check-Environment.ps1

# 配置 CMake
.\scripts\Configure.ps1

# 编译工程
.\scripts\Build.ps1

# 执行全部 CTest
.\scripts\Test.ps1

# 单独执行架构依赖检查
.\scripts\Check-Architecture.ps1

# 输出 JSON 检查报告
.\scripts\Check-Architecture.ps1 -JsonReport reports/generated/architecture-check.json

# 按模块筛选测试
.\scripts\Test-Module.ps1 -ModuleId CORE
```

## CMake 生成器选择

`Configure.ps1` 会优先读取现有 `build/CMakeCache.txt`，复用已经配置的生成器和构建工具绝对路径。因此，即使 Ninja 当前不在 PowerShell 的 PATH 中，只要缓存记录的 Ninja 路径仍然有效，就可以继续重新配置。

如果没有可复用缓存，脚本才会从 PATH 中查找 Ninja 或 mingw32-make。

同一个构建目录不能切换 CMake 生成器。更换生成器时必须使用新的构建目录。

## 架构检查程序

- `check_architecture.py`：Python 静态检查引擎，仅使用 Python 标准库。
- `Check-Architecture.ps1`：Windows PowerShell 统一入口。
- 规则配置：`docs/architecture/architecture-check-config.json`。

Python 版本要求为 3.8 或更高。PowerShell 入口通过 `python --version` 检查版本，不使用内嵌 Python 命令表达式。

CMake 在启用测试和架构检查时会查找 Python 解释器，并将架构合规检查及检查器自身的单元测试注册到 CTest。
