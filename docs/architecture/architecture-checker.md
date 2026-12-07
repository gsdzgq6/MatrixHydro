# Matrix Hydro 架构依赖自动检查工具

**文档编号：** MH-ARCH-005  
**版本：** 1.0  
**状态：** 已实现，待 Windows 环境验收  
**适用范围：** Fortran 源码依赖和 CMake Target 依赖

---

## 1. 建设目的

本工具用于自动检查代码和构建配置是否违反 Matrix Hydro 五分区架构规则。它将架构文档中的依赖矩阵转化为可重复执行的静态检查，降低人工审查遗漏和 AI Agent 越界修改的风险。

工具不判断水动力公式是否正确，也不代替模块级物理验证。

## 2. 工具组成

| 文件 | 职责 |
|---|---|
| `scripts/check_architecture.py` | 跨平台 Python 静态检查引擎 |
| `scripts/Check-Architecture.ps1` | Windows PowerShell 执行入口 |
| `docs/architecture/architecture-check-config.json` | 分区、源码目录、外部 Module 和 CMake Target 登记表 |
| `tests/architecture/test_architecture_checker.py` | 检查器自身的自动化单元测试 |
| `tests/architecture/CMakeLists.txt` | 将架构检查和自测注册到 CTest |

Python 检查引擎只使用 Python 标准库，不需要安装第三方 Python 包。

## 3. 检查项目

| 编号 | 检查项 | 检查内容 |
|---|---|---|
| ARCH-001 | Module 唯一性 | 检查 Fortran Module 是否重复定义；未登记源码目录会阻止检查继续 |
| ARCH-002 | Fortran 分区依赖 | 检查 `USE` 引用是否符合五分区依赖矩阵 |
| ARCH-003 | Fortran 循环依赖 | 检查 Module 依赖图中的有向环 |
| ARCH-004 | CMake Target 登记 | 检查 Target 是否声明分区归属、必需 Target 是否存在、ALIAS 是否有效 |
| ARCH-005 | CMake 分区依赖 | 检查 `target_link_libraries` 和 `add_dependencies` 是否违反依赖矩阵 |
| ARCH-006 | CMake 循环依赖 | 检查 Target 依赖图中的有向环 |
| ARCH-007 | 动态或未解析依赖 | 对无法静态确认的变量依赖、动态生成器表达式和未登记命名空间 Target 报错 |
| ARCH-008 | 未登记 Fortran Module | 检查项目源码是否引用未扫描到或未登记的 Module |

`ARCH-000` 为扫描统计信息，不代表违规。

## 4. 运行方式

### 4.1 PowerShell 独立运行

在仓库根目录执行：

```powershell
.\scripts\Check-Architecture.ps1
```

生成 JSON 报告：

```powershell
.\scripts\Check-Architecture.ps1 -JsonReport reports/generated/architecture-check.json
```

安静模式：

```powershell
.\scripts\Check-Architecture.ps1 -Quiet
```

### 4.2 直接运行 Python

```powershell
python .\scripts\check_architecture.py --root .
```

JSON 输出到控制台：

```powershell
python .\scripts\check_architecture.py --root . --json
```

JSON 报告保存到文件：

```powershell
python .\scripts\check_architecture.py --root . --json-report reports/generated/architecture-check.json
```

### 4.3 通过 CMake 和 CTest 运行

默认启用架构检查。配置阶段需要 Python 3.8 或更高版本：

```powershell
.\scripts\Configure.ps1
.\scripts\Build.ps1
.\scripts\Test.ps1
```

也可以只执行架构测试：

```powershell
ctest --test-dir build -R ARCH- --output-on-failure
```

CTest 注册的用例：

| 测试编号 | 测试名称 | 作用 |
|---|---|---|
| ARCH-001-001 | `architecture-dependency-compliance` | 检查当前工程是否符合架构依赖规则 |
| ARCH-001-002 | `architecture-checker-self-tests` | 验证检查器能够识别典型违规 |

如确有需要，可在 CMake 配置时关闭自动架构检查：

```powershell
cmake -S . -B build -DMATRIX_HYDRO_ENABLE_ARCHITECTURE_CHECKS=OFF
```

关闭后 CTest 不会注册上述两个检查用例。关闭检查不代表架构规则失效；正式验收和合并前仍应执行独立检查。

## 5. 检查规则配置维护

配置文件：`docs/architecture/architecture-check-config.json`。

### 5.1 分区依赖矩阵

`partitions` 字段定义允许的依赖方向。`depends_on` 表示当前分区可以依赖哪些分区。

例如：

- `domain_model` 只能依赖 `foundation`；
- `data` 可以依赖 `foundation` 和 `domain_model`；
- `physics` 可以依赖 `foundation` 和 `domain_model`；
- `runtime` 可以依赖 `foundation`、`domain_model`、`data` 和 `physics`；
- `data` 与 `physics` 不得互相依赖。

修改该矩阵属于架构变更，必须先经项目负责人评审并更新 ADR，不得为了让某次检查通过而直接放宽规则。

### 5.2 Fortran 源码目录归属

`fortran.partition_dirs` 将源码目录映射到逻辑分区。当前映射：

- `src/fortran/core` → `foundation`；
- `src/fortran/model` → `domain_model`；
- `src/fortran/data` → `data`；
- `src/fortran/potential_flow` → `physics`；
- `src/fortran/physics` → `physics`；
- `src/fortran/runtime` → `runtime`；
- `src/fortran/hydro` → `facade`（对外聚合入口，不是第六个逻辑分区）。

新增源码目录必须先确定分区，再登记到配置。未登记目录中的 Fortran 文件会导致检查配置错误。

当前解析器面向项目使用的自由格式 Fortran 源码，默认扫描 `.f90`、`.f95`、`.f03`、`.f08` 和 `.f18` 文件。若后续引入固定格式源文件、子模块或复杂预处理语法，应先扩展解析器并补充测试，不得假定当前解析器已完整支持。

### 5.3 外部 Fortran Module

`fortran.external_modules` 用于登记经评审的第三方或编译器扩展 Module。Fortran 标准内建 Module 已在 `intrinsic_modules` 中登记。

项目内部 Module 不得加入外部白名单。新增外部 Module 时，应记录依赖来源和用途。

### 5.4 CMake Target 归属

`cmake.target_partitions` 显式登记每个项目 Target 的逻辑归属。新增生产 Target 必须登记；测试 Target 归属为 `test`；构建选项 Target 归属为 `build_support`；`MatrixHydro::Hydro` 对外聚合目标归属为 `facade`。

`required_targets` 用于确认关键架构 Target 没有被意外删除或改名。

### 5.5 外部 CMake Target

`cmake.external_targets` 用于登记经评审的第三方命名空间 Target。不得将 Matrix Hydro 自有 Target 加入外部白名单。

## 6. 退出码与自动化使用

| 退出码 | 含义 | 自动化处理 |
|---|---|---|
| 0 | 检查通过 | 可继续后续流程 |
| 1 | 发现架构违规 | 阻止验收，修复后重新检查 |
| 2 | 配置错误或检查无法完成 | 修复配置或工具环境，不得视为通过 |

工具发现违规时不会自动修改源码、CMake 或配置文件。

## 7. 当前能力边界

当前工具是静态架构检查器，不是完整的 Fortran 或 CMake 编译器。

当前能够检查：

- 项目自由格式 Fortran 中显式声明的 Module 和 `USE` 依赖；
- CMake 中显式声明的 `add_library`、`add_executable`、`ALIAS`、`target_link_libraries` 和 `add_dependencies`；
- 上述依赖图的分区合规性和循环关系。

当前不能完整证明：

- 所有 CMake 变量展开和任意生成器表达式最终生成的依赖；
- 预处理条件在所有编译配置下的完整语义；
- 通过过程指针、回调、外部符号、共享全局状态、文件交换或运行时注入形成的间接耦合；
- 物理公式、数值算法或计算结果的正确性。

对于无法静态确认的动态依赖，工具采取保守策略报错，要求将依赖显式化或扩展检查规则。

因此，架构检查结果应与代码审查、构建测试和独立物理验证共同使用。

## 8. Claude Code 执行要求

Claude Code 修改 Fortran Module、CMake Target 或跨分区接口后必须：

1. 执行 `powershell -ExecutionPolicy Bypass -File .\scripts\Check-Architecture.ps1`；
2. 执行相关构建和 CTest；
3. 对新增目录、Module 或 Target 更新配置登记；
4. 报告检查结果、变更的依赖边和未解决问题；
5. 不得通过扩大白名单或放宽依赖矩阵掩盖违规。

检查器自身的修改必须同时通过 `ARCH-001-002` 自测。
