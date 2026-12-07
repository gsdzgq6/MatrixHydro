# TASK-ARCH-003 PowerShell 兼容性修复记录

## 1. 修复背景

项目负责人在 Windows PowerShell 中执行 Matrix Hydro 0.4.0 脚本时，报告了两类问题：

1. `Configure.ps1` 未能识别 Ninja，尽管已有构建目录可以继续编译。
2. `Check-Architecture.ps1` 在 PowerShell 解析阶段出现 ParserError，且错误输出中的中文显示乱码。

## 2. 原因分析

### 2.1 CMake 生成器检测

旧版 `Configure.ps1` 只使用 `Get-Command ninja` 和 `Get-Command mingw32-make` 搜索当前 PATH。

它没有读取已有 `CMakeCache.txt` 中的：

- `CMAKE_GENERATOR`
- `CMAKE_MAKE_PROGRAM`

因此，当 PowerShell 当前会话的 PATH 与首次配置时不同，脚本会误报没有生成器。

`Build.ps1` 仍能成功，是因为 CMake 构建目录保留了生成器和构建工具缓存，`cmake --build` 可以复用这些信息。

### 2.2 PowerShell 与 Python 内嵌命令

旧版脚本通过 PowerShell 调用 `python -c` 检查 Python 版本。该方式在当前 Windows PowerShell 环境中触发了解析错误。

同时，旧脚本以无 BOM 的 UTF-8 保存中文文本，Windows PowerShell 5.1 可能按系统 ANSI 代码页解释，造成中文乱码。

## 3. 修复内容

- `Configure.ps1` 优先读取现有 CMake 缓存。
- 复用缓存中有效的生成器及构建工具绝对路径。
- 检查显式选择的生成器是否与已有构建目录一致。
- 对没有缓存的情况，仍支持从 PATH 自动选择 Ninja 或 mingw32-make。
- `Check-Architecture.ps1` 改用 `python --version` 识别 Python 版本。
- `Check-Environment.ps1` 同步移除 Python 内嵌表达式。
- 包含中文的 PowerShell 脚本统一保存为带 BOM 的 UTF-8。
- 更新 Windows 工具链说明和脚本使用说明。

## 4. 验收步骤

在 Windows PowerShell 中执行：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

.\scripts\Check-Environment.ps1
.\scripts\Configure.ps1
.\scripts\Build.ps1
.\scripts\Test.ps1
.\scripts\Check-Architecture.ps1
```

预期：

- Configure 复用现有 Ninja 缓存，不再仅因 Ninja 不在 PATH 中而失败。
- Check-Architecture 能正常启动 Python 检查程序。
- CTest 中原有四项测试继续通过。
- 单独架构检查退出代码为 0。

## 5. 验证边界

修复包是在静态检查和文件内容检查基础上生成的。当前生成环境没有 Windows PowerShell 5.1，故不能声称已在 PowerShell 5.1 实际执行验证。最终兼容性需要由项目负责人的 Windows 环境验收确认。
