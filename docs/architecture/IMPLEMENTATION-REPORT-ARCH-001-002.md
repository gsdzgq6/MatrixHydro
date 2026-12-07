# TASK-ARCH-001 / TASK-ARCH-002 实施报告

**项目：** Matrix Hydro  
**版本：** 0.3.0  
**状态：** 工程改造已完成，待项目负责人在 Windows 开发机验收  
**实施范围：** 架构评审基线整理、CMake 五分区目标调整、项目文档中文化

## 1. 本次工作范围

本次完成：

1. 依据已确认的架构选择，整理五个逻辑分区及依赖规则。
2. 统一 ADR-0003 至 ADR-0006 的决策状态。
3. 将 CMake 目标调整为五分区对应的目标关系。
4. 保留已有目标名称，新增 Model、Physics 和 Runtime。
5. 移除 PotentialFlow 对 Data 的直接依赖。
6. 将项目 Markdown 文档、Claude Code 规则和 Skill 正文统一为中文。
7. 更新项目入口文档和项目清单。

本次未开展：

- HydroDyn 完整功能拆解；
- 水动力算法实现；
- 自动化架构依赖检查工具（后续 TASK-ARCH-003）；
- OpenFAST 参考版本锁定；
- 最终 Fortran 公共 API 设计。

## 2. 架构决策状态

| 决策 | 状态 | 说明 |
|---|---|---|
| ADR-0003：Domain Model 只定义领域数据与契约 | 已确认 | 按项目负责人此前选择执行 |
| ADR-0004：Data 与 Physics 并列，通过 Domain Model 协作 | 已确认 | 已落实到 CMake 依赖关系 |
| ADR-0005：Physics 内部支持多个独立模型 | 待评审 | 保留为建议，不擅自升级为已批准 |
| ADR-0006：Runtime 只协调运行，不实现物理公式 | 待评审 | 保留为建议，不擅自升级为已批准 |
| ADR-0007：五分区 CMake Target 关系 | 已实施，待验收 | 本次新增 |

## 3. CMake 目标调整

新增或完善以下目标：

| Target | 当前类型 | 说明 |
|---|---|---|
| `MatrixHydro::Core` | `STATIC` | 当前唯一有生产 Fortran 源码的目标 |
| `MatrixHydro::Model` | `INTERFACE` | 领域模型目标，尚无正式领域类型源码 |
| `MatrixHydro::Data` | `INTERFACE` | 数据层目标，尚无生产解析器 |
| `MatrixHydro::PotentialFlow` | `INTERFACE` | 势流子模型目标，尚无生产算法 |
| `MatrixHydro::Physics` | `INTERFACE` | Physics 聚合目标 |
| `MatrixHydro::Runtime` | `INTERFACE` | 运行与集成目标，尚无运行时源码 |
| `MatrixHydro::Hydro` | `INTERFACE` | 对外聚合入口，不是第六个分区 |
| `MatrixHydro::BuildOptions` | `INTERFACE` | 构建选项目标，不属于生产分区 |

依赖边：

- Model -> Core；
- Data -> Model；
- PotentialFlow -> Model；
- Physics -> PotentialFlow；
- Runtime -> Data、Physics、Model；
- Hydro -> Runtime。

CMake GraphViz 目标图检查未发现 Data 与 Physics 之间的直接依赖，也未发现 PotentialFlow 对 Data 的依赖。

## 4. 文档中文化

已将项目中的 Markdown 文档统一为中文，包括：

- 根目录项目说明和 Claude Code 项目总指令；
- `.claude/agents/`、`.claude/hooks/` 说明；
- `.claude/rules/` 全部规则；
- `.claude/skills/` 全部 Skill 正文；
- 架构、构建、模块目录和系统概述；
- ADR、模块规格模板和验证计划模板；
- Windows 工具链说明；
- 源码目录、测试目录、参考数据和报告目录说明。

文件名、目录名、命令、程序标识符、CMake Target、Fortran Module 名称和必要英文专业术语保持不变，以免破坏工具接口和路径引用。

## 5. 自动化验证结果

本次在当前可用的 Linux 验证环境中执行了 CMake 配置、构建和 CTest。

| 项目 | 实测环境/结果 |
|---|---|
| 操作系统 | Linux（当前验证容器） |
| CMake | 3.31.6 |
| Ninja | 1.12.1 |
| GNU Fortran | 14.2.0 |
| CMake 配置 | 通过 |
| Fortran 构建 | 通过 |
| CTest | 2/2 通过 |
| CMake GraphViz 目标关系检查 | 通过，未发现 Data/Physics 禁止依赖 |

通过的测试：

- `TOOLCHAIN-000-001-compiler-smoke`
- `CORE-001-001-kind-widths`

**验证边界：** 上述结果证明本次 CMake 结构可配置、可构建，现有两项测试可运行；不证明任何水动力算法正确，也不替代项目负责人 Windows 开发机上的工具链验收。

## 6. Windows 开发机验收步骤

本次完整工程包不包含旧的 `build/` 目录和生成文件，避免将原机器的 CMake 缓存带入新架构。

解压到新的工程目录后，在 PowerShell 中执行：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\scripts\Check-Environment.ps1
.\scripts\Configure.ps1
.\scripts\Build.ps1
.\scripts\Test.ps1
```

预期结果：

- CMake 配置成功；
- 编译 `matrix_hydro_core` 和两个测试程序；
- CTest 的 2 项现有测试全部通过。

如需保留现有工作区和构建目录，优先使用本次增量补丁包，将文件覆盖到现有仓库；随后重新运行 Configure、Build 和 Test。

## 7. 后续任务

下一项建议任务为 `TASK-ARCH-003：自动化架构依赖检查`，包括：

- 建立 Fortran Module 与架构分区的显式映射；
- 检查 Fortran `USE` 依赖；
- 检查 CMake Target 依赖；
- 检查循环依赖；
- 检查 Data/Physics 禁止依赖；
- 将检查接入 CTest。

该任务应在项目负责人完成本次 Windows 构建验收后开展。
