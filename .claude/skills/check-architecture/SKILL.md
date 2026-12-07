---
name: check-architecture
description: 检查 Matrix Hydro Fortran Module 和 CMake Target 是否符合五分区架构。修改源码依赖、CMake 目标或跨分区接口后使用。
---

# 执行 Matrix Hydro 架构依赖检查

## 前置条件

- 当前工作目录为 Matrix Hydro 仓库根目录。
- 阅读 `docs/architecture/dependency-rules.md`。
- 阅读 `docs/architecture/architecture-checker.md`。
- 不得在未评审的情况下修改架构依赖矩阵或外部依赖白名单。

## 执行步骤

1. 执行 `powershell -ExecutionPolicy Bypass -File .\scripts\Check-Architecture.ps1`。
2. 如果检查失败，先阅读错误编号、文件位置和修复建议。
3. 判断违规是源码依赖错误、CMake 目标依赖错误，还是登记配置缺失。
4. 只修改任务授权范围内的文件；如果需要改变架构边界，先提交 ADR 变更建议。
5. 新增 Fortran 源码目录、外部 Module 或 CMake Target 时，更新 `docs/architecture/architecture-check-config.json`，并说明登记理由。
6. 修复后重新执行架构检查。
7. 执行 `ctest --test-dir build -R ARCH- --output-on-failure`，确认检查器自身测试和当前工程合规检查均通过。

## 限制

- 不得自动扩大 `depends_on`、`external_modules` 或 `external_targets` 以消除错误。
- 不得将架构检查通过表述为水动力算法正确。
- 不得忽略静态检查器无法识别的回调、外部符号或运行时耦合；发现此类情况必须在审查报告中说明。
- 不得自动修改生产源码来“修复”未被分配的架构违规。

## 交付内容

报告检查结果、错误数量、变更的依赖边、配置登记变化和未解决风险。
