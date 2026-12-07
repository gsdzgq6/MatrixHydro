# Matrix Hydro 架构依赖规则

**文档编号：** MH-ARCH-002  
**版本：** 1.2  
**状态：** 工程实施稿

## 1. 目的

本文将五个逻辑分区的职责关系落实为可审查的依赖规则，约束 Fortran `USE`、CMake Target 和生产代码调用方向。

所有开发人员和 AI Agent 必须遵守本文件。不得以编译方便、代码复用或临时处理为由绕过规则。

## 2. 五个逻辑分区

- Foundation & Numerics：基础与数值；
- Domain Model & Contracts：领域模型与契约；
- Data：数据；
- Physics：水动力物理模型；
- Runtime & Integration：运行与集成。

Data 与 Physics 是同级并列分区。

## 3. 允许依赖矩阵

| 使用方 / 被依赖方 | Foundation | Domain Model | Data | Physics | Runtime |
|---|---|---|---|---|---|
| Foundation | — | 禁止 | 禁止 | 禁止 | 禁止 |
| Domain Model | 允许 | — | 禁止 | 禁止 | 禁止 |
| Data | 允许 | 允许 | — | 禁止 | 禁止 |
| Physics | 允许 | 允许 | 禁止 | — | 禁止 |
| Runtime | 允许 | 允许 | 允许 | 允许 | — |

“允许”表示可以建立必要依赖，不意味着可以无条件暴露内部接口。依赖应尽量最小化。

## 4. 强制禁止的依赖

### 4.1 Foundation 不得依赖业务分区

Foundation 不得 `USE` 或链接 Domain Model、Data、Physics、Runtime。基础数学库不得出现 WAMIT、HydroDyn 或平台水动力载荷等业务概念。

### 4.2 Domain Model 不得依赖 Data、Physics 或 Runtime

Domain Model 只能依赖 Foundation。

禁止在领域类型或其构造过程内执行文件读取、数据解析、水动力求解或 Runtime 生命周期调用。

### 4.3 Data 与 Physics 必须相互独立

禁止：

- Data `USE` Physics；
- Physics `USE` Data；
- Data Target 链接 Physics Target；
- Physics Target 链接 Data Target；
- 通过共享全局变量、隐藏回调或其他间接方式形成业务依赖。

协作方式：

- Data 输出符合 Domain Model 契约的标准化数据；
- Physics 消费 Domain Model 契约定义的输入；
- Runtime 在运行流程中调用两者。

### 4.4 Data 和 Physics 不得依赖 Runtime

文件解析、数据处理和物理算法不得控制顶层生命周期。

### 4.5 Runtime 不得成为其他分区的依赖

Foundation、Domain Model、Data 和 Physics 均不得依赖 Runtime。

## 5. Domain Model 契约规则

### 5.1 允许内容

- Fortran 派生类型及其字段；
- 枚举和受控标识；
- 物理量、单位和维度约定；
- 坐标系、参考点和自由度约定；
- 输入输出数据契约；
- 适用于数据对象的简单有效性状态表达。

### 5.2 禁止内容

- 文件 I/O；
- 数值积分、插值或矩阵求解实现；
- 水动力物理公式；
- 运行时调度；
- 需要历史状态推进的物理算法；
- 对 Data 或 Physics 内部实现的引用。

### 5.3 数据语义要求

公共数据对象不得只依靠变量名表达含义。规格必须说明单位、维度、索引顺序、坐标系、参考点、自由度顺序和有效性约束。

## 6. Fortran USE 规则

1. 每个 Fortran Module 必须有明确的架构分区归属。
2. 每条 `USE` 依赖必须符合本文件的依赖矩阵。
3. 禁止循环 Module 依赖。
4. 默认使用 `USE module_name, ONLY: symbol_a, symbol_b`。
5. 不得将上层业务代码复制到 Foundation 以绕过依赖约束。
6. 不得通过宽泛公共模块导出上层业务类型。
7. 公共过程和类型必须显式声明可见性，Module 默认 `PRIVATE`。
8. 算法内部状态应尽可能保持私有。

## 7. CMake Target 规则

当前目标关系：

| CMake Target | 逻辑归属 | 当前目标类型 | 允许依赖 |
|---|---|---|---|
| `MatrixHydro::Core` | Foundation | `STATIC` | 无业务依赖 |
| `MatrixHydro::Model` | Domain Model | `INTERFACE` | Core |
| `MatrixHydro::Data` | Data | `INTERFACE` | Model |
| `MatrixHydro::PotentialFlow` | Physics 子模型 | `INTERFACE` | Model |
| `MatrixHydro::Physics` | Physics 聚合 | `INTERFACE` | PotentialFlow |
| `MatrixHydro::Runtime` | Runtime | `INTERFACE` | Data、Physics、Model |
| `MatrixHydro::Hydro` | 对外聚合入口 | `INTERFACE` | Runtime |

`MatrixHydro::BuildOptions` 是构建选项目标，不属于五个生产分区。

禁止 `MatrixHydro::PotentialFlow` 依赖 `MatrixHydro::Data`。数据解析结果通过 Model 契约传递。

`INTERFACE` 目标表示该分区已建立稳定的构建入口，但当前没有编译源码；不得将其描述为已实现算法。添加首个经评审的源码后，再将对应目标转换为实际编译库。

## 8. 循环依赖处理

发现循环依赖时，不得通过调整源码顺序或添加构建脚本特例掩盖问题。

必须：

1. 定位循环中的 Fortran Module 和 CMake Target；
2. 判断是否存在职责混合；
3. 识别真正需要共享的低层数据或契约；
4. 将共享契约放到合理的下层分区；
5. 重构接口并消除循环；
6. 增加自动检查用例；
7. 必要时记录 ADR。

## 9. 例外机制

如确有必要新增依赖，必须提交架构变更说明，解释为何不能通过现有契约解决，评估循环依赖和语言迁移风险，并经项目负责人批准后更新 ADR、依赖矩阵和 CMake。

不得存在未经批准的临时例外。

## 10. 自动化架构检查

项目已提供静态架构检查工具：

- Python 检查引擎：`scripts/check_architecture.py`；
- Windows 执行入口：`scripts/Check-Architecture.ps1`；
- 显式规则配置：`docs/architecture/architecture-check-config.json`；
- 检查器自身测试：`tests/architecture/`；
- CTest 集成：`ARCH-001-001` 和 `ARCH-001-002`。

当前检查覆盖：

1. Fortran 源文件是否归属已登记分区；
2. Fortran Module 是否重复定义；
3. `USE` 依赖是否符合分区依赖矩阵；
4. Fortran Module 是否存在循环依赖；
5. CMake Target 是否登记了架构归属；
6. CMake Target 链接依赖是否符合分区依赖矩阵；
7. CMake Target 是否存在循环依赖；
8. 项目 Fortran Module 和命名空间 CMake Target 是否存在未登记引用。

新增 Fortran 源码目录、外部 Fortran Module、CMake Target 或第三方命名空间 Target 时，必须先评审并更新检查配置。不得通过将依赖加入白名单来掩盖架构违规。

运行方式和配置说明见《架构依赖自动检查工具》：`architecture-checker.md`。

**检查边界：** 当前工具采用静态文本解析，主要支持项目现有的自由格式 Fortran 和显式 CMake Target 声明。它不能完整解析任意 CMake 变量展开、所有生成器表达式、Fortran 预处理后的全部语义，也不能识别所有过程回调、外部符号、共享全局状态和运行时注入形成的间接耦合。遇到无法静态确认的动态依赖时，工具会要求显式化或登记，而不是默认为安全。自动检查不能代替人工架构审查。

## 11. AI Agent 强制要求

Claude Code 修改代码前必须确认模块分区、允许依赖、修改文件、目标 Target 和公共接口状态。

实现后必须运行相关构建和测试，并在交付说明中列出新增依赖。Agent 不得通过移动文件、重命名 Module、复制类型或增加转发模块规避本规则。
