# Matrix Hydro 架构强制规则

本规则适用于生产代码、测试代码和架构修改任务。详细规范见：

- `docs/architecture/architecture-overview.md`
- `docs/architecture/dependency-rules.md`
- `docs/architecture/fortran-module-organization.md`
- `docs/architecture/cmake-build-architecture.md`
- `docs/architecture/architecture-decisions.md`
- `docs/architecture/architecture-checker.md`

## 五个逻辑架构分区

1. Foundation & Numerics（基础与数值）
2. Domain Model & Contracts（领域模型与契约）
3. Data（数据）
4. Physics（水动力物理模型）
5. Runtime & Integration（运行与集成）

Data 和 Physics 是并列分区，不存在直接依赖关系。

## 强制依赖规则

- Foundation 不得依赖任何其他分区。
- Domain Model 只能依赖 Foundation。
- Data 可以依赖 Domain Model 和 Foundation。
- Physics 可以依赖 Domain Model 和 Foundation。
- Data 与 Physics 禁止相互依赖。
- Runtime 可以依赖 Data、Physics、Domain Model 和 Foundation。
- 其他分区不得依赖 Runtime。
- 所有 Fortran `USE` 和 CMake Target 依赖必须符合上述规则，且依赖图必须无环。

## CMake 目标约定

- `MatrixHydro::Core`：基础与数值。
- `MatrixHydro::Model`：领域模型与契约。
- `MatrixHydro::Data`：数据。
- `MatrixHydro::PotentialFlow`：势流子模型。
- `MatrixHydro::Physics`：物理模型聚合目标。
- `MatrixHydro::Runtime`：运行与集成。
- `MatrixHydro::Hydro`：对外聚合入口，不属于第六个逻辑架构分区。

`MatrixHydro::PotentialFlow` 不得链接 `MatrixHydro::Data`。`MatrixHydro::Runtime` 负责同时使用 Data 和 Physics。

## 职责边界

- Domain Model 只定义领域数据结构、物理语义和接口契约，不实现业务计算。
- Data 负责外部数据读取、解析、标准化和数据验证。
- Physics 负责水动力物理模型及物理载荷贡献。
- Runtime 负责生命周期、调用调度和 Matrix 平台集成，不实现水动力物理公式。
- 验证体系与生产代码分离。

## 编码要求

- 所有 Fortran Module 使用 `implicit none`。
- 默认 `private`，显式声明 `public`。
- 优先使用 `USE ..., ONLY: ...`。
- 每个 Fortran Module 必须声明架构分区归属。
- 不允许循环 Module 依赖。
- 不允许通过移动文件、复制类型或中间转发 Module 绕过依赖规则。
- 不允许在生产库常规错误路径中使用 `STOP` / `ERROR STOP` 终止宿主程序。
- 未经批准不得修改公共 Domain Model 契约。

## Agent 工作流程

修改代码前：

1. 确认目标模块和所属分区。
2. 阅读模块规格和验证计划。
3. 检查允许依赖。
4. 确认修改范围和 CMake Target。
5. 实现后运行相关构建和测试。
6. 运行 `powershell -ExecutionPolicy Bypass -File .\scripts\Check-Architecture.ps1`，或通过 `ctest` 执行已注册的架构检查。
7. 若新增源文件目录、Fortran 外部 Module 或 CMake Target，先评审并更新 `docs/architecture/architecture-check-config.json`。
8. 报告新增依赖、接口变更、架构检查结果、测试结果和未解决问题。

## ADR 管理

- 已确认 ADR 是当前架构约束。
- 待评审 ADR 不得被 Agent 擅自升级为已确认。
- 涉及分区边界、依赖方向或公共契约的变更必须先提出 ADR。
- Agent 不得自行修改本规则以使当前实现通过检查。
