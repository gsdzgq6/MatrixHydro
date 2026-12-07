# ADR-0008：建立静态架构依赖检查工具并集成 CTest

- **状态：** 已实施，待项目负责人在 Windows 环境验收
- **日期：** 2026-12-07
- **决策负责人：** Matrix Hydro 项目负责人
- **关联文档：** `docs/architecture/architecture-checker.md`

## 背景

五分区架构和 CMake Target 关系已经建立。仅依靠文档和人工审查，难以及时发现 AI Agent 或开发人员引入的 Fortran `USE` 依赖、CMake Target 依赖和循环依赖。需要将关键架构规则转化为可重复执行的检查。

## 决策

1. 使用 Python 标准库实现跨平台静态检查引擎。
2. 使用 PowerShell 脚本作为 Windows 项目的统一执行入口。
3. 使用显式 JSON 配置登记分区依赖矩阵、Fortran 源码目录、外部 Module 和 CMake Target 归属。
4. 检查 Fortran Module 唯一性、分区归属、`USE` 依赖和循环依赖。
5. 检查 CMake Target 登记、依赖方向和循环依赖。
6. 默认将架构合规检查和检查器自身单元测试注册到 CTest。
7. 检查器发现违规时只报告，不自动修改生产代码、CMake 或架构白名单。
8. 静态检查结果不能替代代码审查、物理验证和人工验收。

## 实施内容

- `scripts/check_architecture.py`：静态检查引擎；
- `scripts/Check-Architecture.ps1`：Windows 执行入口；
- `docs/architecture/architecture-check-config.json`：规则配置；
- `tests/architecture/`：检查器自身测试；
- `ARCH-001-001`：工程架构依赖合规检查；
- `ARCH-001-002`：检查器自身单元测试。

## 影响

- 配置阶段默认要求 Python 3.8 或更高版本，且只使用标准库。
- 新增 Fortran 源码目录、外部 Module、CMake Target 或第三方命名空间 Target 时，必须评审并更新显式登记表。
- 对无法静态确认的动态依赖采取保守报错策略。
- 对过程回调、外部符号、共享全局状态和运行时注入等间接耦合仍需人工审查。

## 验证影响

- 检查器自身单元测试覆盖正常项目、跨分区 USE 违规、Fortran 循环依赖、未知 Module、CMake 分区违规、CMake 循环依赖、生产 Target 依赖测试 Target、未登记目录和未登记 Target。
- 必须在项目负责人 Windows 环境执行 PowerShell 入口、CMake 配置、构建和 CTest。

## 当前状态

开发容器中的静态检查、检查器单元测试、CMake 配置、Fortran 构建和 CTest 已通过。Windows PowerShell 执行入口尚待项目负责人本机验收。
