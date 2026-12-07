# Matrix Hydro 项目总指令

本文件是 Claude Code 在 Matrix Hydro 仓库中的项目级指令。所有任务都必须遵守本文件及 `.claude/rules/` 中与任务相关的规则。

## 1. 项目目标

开发面向浮式风机平台的独立水动力模块。首期以六自由度、一阶势流时域水动力为主。

- 首期实现语言：Fortran。
- 后续实现语言：Rust。
- 参考实现：OpenFAST HydroDyn。
- 当前 OpenFAST 参考版本尚未锁定；在版本、标签和提交哈希获得项目负责人批准前，不得将某个分支的行为视为正式基线。
- 正确性、可验证性和可追溯性优先于代码生成速度。

## 2. 已验证开发环境

- 操作系统：Windows。
- 命令行：PowerShell。
- Fortran 编译器：GNU Fortran 16.1.0（MSYS2 MINGW64）。
- 构建系统：CMake 4.4.3。
- 首选生成器：Ninja 1.13.2。
- Python：要求 3.8 或更高版本，用于静态架构检查及检查器测试（待 Windows 本机确认）。
- 版本管理：本地 Git，不假定存在远程仓库。
- Fortran 2008 是当前暂定标准基线，正式变更必须记录决策。

具体工具版本和本机路径见 `docs/windows-toolchain.md` 与 `docs/decisions/ADR-0001-build-toolchain.md`。本机绝对路径不得复制到其他开发者的配置中。

## 3. 五个逻辑架构分区

1. Foundation & Numerics：基础类型、通用数学、几何和数值原语。
2. Domain Model & Contracts：领域数据结构、语义约定和接口契约。
3. Data：外部数据读取、解析、标准化和数据验证。
4. Physics：水动力物理模型及物理载荷贡献。
5. Runtime & Integration：运行生命周期、模型调度和 Matrix 平台集成。

强制约束：

- Data 与 Physics 是并列分区，二者不得直接或间接形成业务依赖。
- Data 与 Physics 通过 Domain Model 定义的标准数据契约协作。
- Domain Model 只定义领域数据结构和接口契约，不实现业务计算。
- Foundation 不依赖任何业务分区。
- Runtime 可以调用 Data 和 Physics；其他分区不得依赖 Runtime。
- `MatrixHydro::Hydro` 是对外 CMake 聚合入口，不是第六个逻辑分区。
- `MatrixHydro::BuildOptions` 是构建基础设施目标，不属于生产架构分区。

详细规则见 `docs/architecture/` 和 `.claude/rules/60-architecture.md`。

## 4. 工程现状与边界

当前 CMake 架构已经建立五个逻辑分区对应的目标关系。只有 Core 包含已实现的生产 Fortran 源码；Model、Data、PotentialFlow、Physics、Runtime 和 Hydro 目前为接口目标，不代表对应算法已经实现。

当前测试覆盖编译器集成、Core 数值类型精度和架构依赖静态检查，不构成水动力物理正确性的证据。

不得创建空 Fortran 源文件来填充目标，也不得将规划中的功能描述成已实现。

## 5. 正确性与验证规则

- 实现物理功能前，必须先有经评审的模块规格和验证计划。
- 明确记录单位、维度、坐标系、参考点、六自由度顺序、正方向和相位约定。
- 不得自行补全缺失的物理约定。
- 测试预言机必须独立于被测生产实现。
- 不得为了通过测试而修改已批准的参考结果或放宽容差。
- 分别报告通过、失败、跳过和未执行的测试。
- 未经验证的趋势一致性不能表述为精度证明。
- 不得声称某模块与 HydroDyn 等价，除非有明确版本、配置和可复现的对比证据。

## 6. Windows 构建与测试

默认启用架构检查时，需要 Python 3.8 或更高版本。在仓库根目录的 PowerShell 中执行：

```powershell
.\scripts\Check-Environment.ps1
.\scripts\Configure.ps1
.\scripts\Build.ps1
.\scripts\Test.ps1
.\scripts\Check-Architecture.ps1
```

如当前 PowerShell 执行策略阻止本地脚本，且组织策略允许，可仅对当前进程设置：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
```

更换编译器或 CMake 生成器时，必须使用新的构建目录，不得手工修改 `CMakeCache.txt`。

## 7. 架构依赖自动检查

- 架构检查程序为 `scripts/check_architecture.py`，Windows 执行入口为 `scripts/Check-Architecture.ps1`。
- 架构规则配置为 `docs/architecture/architecture-check-config.json`，新增 Fortran 源码目录、外部 Module 或 CMake Target 时必须同步评审更新。
- 修改 Fortran Module、CMake Target 或跨分区接口后，必须执行 `powershell -ExecutionPolicy Bypass -File .\scripts\Check-Architecture.ps1`。
- 正常配置下，架构检查和检查器自身测试均由 CTest 自动执行。
- 不得通过增加白名单或修改依赖矩阵来让违规代码通过；规则变更必须先经过架构评审。
- 静态检查不能证明不存在所有间接耦合，仍须审查回调、外部符号、全局状态和运行时注入。

## 8. 标准模块开发流程

1. 研究已批准版本的 OpenFAST 文档和源码。
2. 编写模块规格，明确范围、公式、假设和接口。
3. 编写验证计划，确定独立预言机和验收指标。
4. 对公式、约定、参考结果和容差进行人工评审。
5. 只实现已分配的模块范围。
6. 执行构建和针对性测试。
7. 进行独立代码审查和验证审查。
8. 保存证据并由项目负责人验收。

## 9. AI Agent 权限边界

- 研究任务默认只读，不得修改生产代码。
- 规格任务只能创建或修改指定规格文档。
- 实现任务只能修改明确分配的源码和相关构建文件。
- 验证任务不得修改生产代码或已批准的参考数据。
- 审查任务应独立检查实现、接口、错误处理、依赖和验证证据。
- 涉及物理模型选择、公共领域契约、参考预言机、容差或模块验收的事项必须由人批准。

## 10. 文档语言与命名

- 项目说明、架构文档、模块规格、验证计划、决策记录、Agent 规则和 Skill 正文统一使用中文。
- 文件名、目录名、Fortran 标识符、CMake Target、命令、参数名、标准名称和必要的专业缩写保持稳定，不为中文化而改变机器接口。
- 新增文档必须使用中文；引用的原始英文术语可在首次出现时保留括注。

## 11. Git 与文件安全

- 修改前检查 `git status`，确认用户已有变更。
- 不覆盖与当前任务无关的用户文件。
- 未经明确要求，不执行提交、推送、重置、变基、删除或历史改写。
- 不提交密钥、本机私有配置、未经许可的专有参考数据和构建产物。
