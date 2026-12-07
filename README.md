# Matrix Hydro

Matrix Hydro 是面向浮式风机平台的独立水动力模块。首期以六自由度、一阶势流时域水动力为主要范围，采用 Fortran 实现，并为后续 Rust 重构保留语言无关的规格和验证资产。

## 当前工程状态

- Windows / PowerShell 开发环境已建立。
- GNU Fortran、CMake 和 Ninja 工具链已完成初步验证；架构检查要求 Python 3.8 或更高版本，Windows 本机验收待完成。
- 五分区架构静态检查工具已实现，并集成到 CTest。
- 五个逻辑架构分区已落实为 CMake 目标关系。
- 当前只有 Foundation/Core 包含已实现的生产 Fortran 源码。
- 其他水动力功能仍处于规格和设计阶段。
- 当前测试包含编译器集成、基础数值类型和架构依赖静态检查；尚不代表水动力算法已验证。

## 五个逻辑架构分区

1. Foundation & Numerics（基础与数值）
2. Domain Model & Contracts（领域模型与契约）
3. Data（数据）
4. Physics（水动力物理模型）
5. Runtime & Integration（运行与集成）

Data 与 Physics 并列，通过 Domain Model 交换数据。详细说明见 `docs/architecture/`。

## 目录结构

```text
MatrixHydro/
├── .claude/                 # Claude Code 规则、技能和配置
├── docs/                    # 中文架构、需求、规格和验证文档
├── reference_data/          # 经审核的独立参考数据
├── reports/                 # 验证和审查报告
├── scripts/                 # PowerShell 工程脚本和 Python 架构检查程序
├── src/
│   ├── fortran/             # 首期 Fortran 实现
│   └── rust/                # 后续 Rust 实现预留
└── tests/                   # 单元、解析解、基准、收敛和集成测试
```

## Windows 构建

在仓库根目录打开 PowerShell：

```powershell
.\scripts\Check-Environment.ps1
.\scripts\Configure.ps1
.\scripts\Build.ps1
.\scripts\Test.ps1
.\scripts\Check-Architecture.ps1
```

模块筛选测试：

```powershell
.\scripts\Test-Module.ps1 -ModuleId CORE
```

## 重要文档

- `CLAUDE.md`：Claude Code 项目总指令。
- `docs/architecture/README.md`：架构文档索引。
- `docs/architecture/cmake-build-architecture.md`：CMake 目标架构。
- `docs/architecture/architecture-checker.md`：自动化架构依赖检查工具。
- `docs/architecture/IMPLEMENTATION-REPORT-ARCH-003.md`：本次工具实施和验证报告。
- `docs/decisions/README.md`：架构决策记录索引。
- `docs/requirements/v1.0-scope.md`：首期需求范围。
- `docs/openfast-baseline.md`：OpenFAST 参考版本基线。
- `docs/module-specifications/README.md`：模块规格管理规则。
- `docs/verification/README.md`：验证资产管理规则。

## 开发原则

先明确物理定义和接口，再设计独立验证算例，最后实现代码。任何算法都不能仅凭“编译成功”或“与另一段同源代码结果一致”就认定正确。
