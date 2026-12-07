# ADR-0007：五分区架构对应的 CMake Target 关系

- **状态：** 已实施，待项目负责人验收
- **日期：** 2026-12-07
- **决策负责人：** Matrix Hydro 项目负责人
- **关联文档：** `docs/architecture/cmake-build-architecture.md`

## 背景

初始 CMake 架构只有 Core、Data、PotentialFlow 和 Hydro 四个目标。其中 PotentialFlow 直接依赖 Data，与 Data 和 Physics 并列、通过 Domain Model 交换数据的架构决策冲突；同时缺少独立的 Model、Physics 和 Runtime 目标。

## 实施方案

建立以下目标：

| CMake Target | 逻辑归属 | 当前类型 |
|---|---|---|
| `MatrixHydro::Core` | Foundation | `STATIC` |
| `MatrixHydro::Model` | Domain Model | `INTERFACE` |
| `MatrixHydro::Data` | Data | `INTERFACE` |
| `MatrixHydro::PotentialFlow` | Physics 子模型 | `INTERFACE` |
| `MatrixHydro::Physics` | Physics 聚合 | `INTERFACE` |
| `MatrixHydro::Runtime` | Runtime | `INTERFACE` |
| `MatrixHydro::Hydro` | 对外聚合入口 | `INTERFACE` |
| `MatrixHydro::BuildOptions` | 构建基础设施 | `INTERFACE` |

当前只有 Core 有已实现的生产源码。其他分区使用接口目标，不创建空源码文件。

## 依赖边

- Model -> Core；
- Data -> Model；
- PotentialFlow -> Model；
- Physics -> PotentialFlow；
- Runtime -> Data、Physics、Model；
- Hydro -> Runtime。

Data 与 Physics 之间没有直接依赖边。PotentialFlow 不得链接 Data。

## 关键约束

1. `MatrixHydro::Hydro` 只是对外聚合入口，不是第六个逻辑分区。
2. `MatrixHydro::BuildOptions` 是构建基础设施，不是生产架构分区。
3. `INTERFACE` 目标不代表算法已实现。
4. 只有经评审的生产源码加入后，才将对应目标转换为实际编译库。
5. 每个实际编译的 Fortran Target 必须拥有独立的 `.mod` 输出目录。
6. CMake Target 依赖必须与架构依赖矩阵一致。
7. 依赖关系由 ADR-0008 定义的静态架构检查工具自动检查。

## 影响

- 保留 Core、Data、PotentialFlow 和 Hydro 的现有稳定目标名称。
- 新增 Model、Physics 和 Runtime 目标。
- 移除 PotentialFlow 对 Data 的依赖。
- 为后续模块独立实现和验证建立构建边界。
- 不改变当前 Fortran 数值实现，也不代表水动力算法已经完成。

## 验证要求

- CMake 配置成功；
- 所有现有 Fortran 目标成功构建；
- 现有 CTest 用例通过；
- CMake 目标图中不存在 Data/Physics 直接依赖；
- 后续 TASK-ARCH-003 已通过 ADR-0008 实施自动化依赖检查。
