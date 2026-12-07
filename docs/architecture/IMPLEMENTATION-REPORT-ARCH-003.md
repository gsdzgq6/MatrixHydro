# TASK-ARCH-003：自动化架构依赖检查工具实施报告

**项目版本：** 0.4.0  
**文档版本：** 1.0  
**实施日期：** 2026-12-07  
**状态：** 开发环境验证通过，待项目负责人 Windows 环境验收

---

## 1. 实施目标

将 Matrix Hydro 五分区架构依赖规则转化为可重复执行的静态检查，覆盖 Fortran Module 和 CMake Target 两个层面，并将检查纳入 CTest。

## 2. 交付内容

| 文件/目录 | 交付内容 |
|---|---|
| `scripts/check_architecture.py` | Python 静态检查引擎 |
| `scripts/Check-Architecture.ps1` | Windows PowerShell 执行入口 |
| `docs/architecture/architecture-check-config.json` | 分区依赖矩阵、Fortran 源码目录和 CMake Target 登记 |
| `docs/architecture/architecture-checker.md` | 工具使用、配置维护和能力边界说明 |
| `tests/architecture/test_architecture_checker.py` | 检查器自身单元测试 |
| `tests/architecture/CMakeLists.txt` | CTest 注册文件 |
| `.claude/skills/check-architecture/SKILL.md` | Claude Code 架构检查技能 |
| `docs/decisions/ADR-0008-architecture-dependency-checker.md` | 工具建设决策记录 |

## 3. 检查能力

- Fortran Module 重复定义检查；
- Fortran 源码目录分区归属检查；
- Fortran `USE` 分区依赖检查；
- Fortran Module 循环依赖检查；
- CMake Target 分区登记检查；
- 必需 CMake Target 和 ALIAS 检查；
- CMake `target_link_libraries` 与 `add_dependencies` 依赖检查；
- CMake Target 循环依赖检查；
- 未登记 Fortran Module 和命名空间 CMake Target 检查；
- 对无法静态解析的动态依赖采取保守报错策略。

## 4. CTest 集成

新增测试：

1. `ARCH-001-001-architecture-dependency-compliance`；
2. `ARCH-001-002-architecture-checker-self-tests`。

默认启用 `MATRIX_HYDRO_ENABLE_ARCHITECTURE_CHECKS=ON`。当 `BUILD_TESTING=ON` 时，CMake 查找 Python 3.8 或更高版本。

## 5. 实际验证记录

本次在当前开发容器中执行，环境如下：

| 工具 | 实测版本 |
|---|---|
| 操作系统 | Linux |
| CMake | 3.31.6 |
| Ninja | 1.12.1 |
| GNU Fortran | 14.2.0 |
| Python | 3.13.5 |

验证结果：

| 验证项 | 结果 |
|---|---|
| Python 架构扫描当前工程 | 通过，0 错误、0 警告 |
| 检查器单元测试 | 12/12 通过 |
| CMake 配置 | 通过 |
| Fortran 编译和链接 | 通过 |
| 完整 CTest | 4/4 通过 |
| 仅执行 ARCH 测试 | 2/2 通过 |
| JSON 报告输出 | 通过，状态为 `PASSED` |
| Python 语法编译检查 | 通过 |

当前工程静态扫描统计：1 个 Fortran 源文件、1 个 Fortran Module、10 个 CMake Target 和 8 个 CMake ALIAS。

## 6. 尚待项目负责人验收

本次执行环境不是项目负责人 Windows 开发机，当前容器也未安装 PowerShell。因此以下项目尚未在目标机器上验证：

- `Check-Environment.ps1` 对 Python 3.8+ 的识别；
- `Check-Architecture.ps1` 的 PowerShell 执行入口；
- Windows + GNU Fortran 16.1.0 + CMake 4.4.3 + Ninja 1.13.2 下的完整配置、构建和 CTest。

这些项目必须在目标 Windows 环境完成后，才能将 TASK-ARCH-003 标记为最终验收通过。

## 7. 已知技术边界

本工具采用静态文本解析，不是完整的 Fortran 或 CMake 编译器。它不能证明所有动态变量展开、预处理配置和运行时回调均不存在间接耦合，也不检查物理公式和数值结果的正确性。相关边界详见 `architecture-checker.md`。

## 8. 结论

TASK-ARCH-003 的检查引擎、配置、单元测试、PowerShell 入口、CTest 集成和 Claude Code 规则已完成。当前开发容器中的构建与测试全部通过；最终状态仍需项目负责人在 Windows 环境验收。
