# 架构决策记录（ADR）

本目录保存影响接口、物理约定、算法、依赖关系和构建工具的长期决策。

## 当前决策记录

- `ADR-0001-build-toolchain.md`：Windows Fortran 构建工具链。
- `ADR-0002-cmake-target-architecture.md`：初始 CMake 目标架构，已由 ADR-0007 取代。
- `ADR-0007-cmake-five-partition-targets.md`：五分区对应的当前 CMake Target 关系。
- `ADR-0008-architecture-dependency-checker.md`：静态架构依赖检查工具及 CTest 集成。

五分区逻辑架构决策（ADR-0003 至 ADR-0006）汇总见 `docs/architecture/architecture-decisions.md`。

新增决策请使用 `ADR_TEMPLATE.md`。不得将未解决的假设记录为已批准决策。
