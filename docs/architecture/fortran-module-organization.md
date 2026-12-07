# Matrix Hydro Fortran 模块组织规范

**文档编号：** MH-ARCH-003  
**版本：** 1.1  
**适用语言：** Fortran 2008（暂定基线）  
**适用编译器：** GNU Fortran

## 1. 目的

本文规定 Fortran 源码目录、Module 命名、接口可见性、数值类型、错误处理、状态管理和 CMake Target 组织原则。

本规范落实逻辑架构，不替代各功能模块的物理规格和详细 API 设计。

## 2. 目录组织原则

生产源码按五个逻辑分区组织：

```text
src/fortran/
├── core/             # Foundation & Numerics
├── model/            # Domain Model & Contracts
├── data/             # Data
├── potential_flow/   # Physics 中的势流子模型
├── physics/          # Physics 聚合及其他物理模型
├── runtime/          # Runtime & Integration
└── hydro/            # 对外聚合入口，不是独立逻辑分区
```

以上是目录组织原则，不要求现在创建所有算法文件。只有在对应功能进入开发范围并完成规格评审后，才创建源码。

## 3. Module 命名规范

1. 使用小写 `snake_case`。
2. 项目自有 Module 统一使用 `matrix_hydro_` 前缀。
3. Module 名称应表达职责，不使用含糊的 `utils`、`common`、`misc` 等名称。
4. 一个源文件原则上对应一个主要 Fortran Module。
5. 文件名与主要 Module 名保持一致。
6. 不因每个 Module 都有独立名称，就自动建立独立 CMake Library。

示例：

```fortran
module matrix_hydro_kinds
module matrix_hydro_coefficients
module matrix_hydro_wamit_hst
module matrix_hydro_radiation_irf
```

## 4. 可见性与接口

所有程序单元必须使用 `implicit none`。

Module 默认私有：

```fortran
module matrix_hydro_example
    use matrix_hydro_kinds, only: wp
    implicit none
    private

    public :: example_type
    public :: calculate_example

contains

    ! 实现代码

end module matrix_hydro_example
```

要求：

- 显式声明 `PUBLIC` 和 `PRIVATE`；
- 优先使用 `USE ..., ONLY: ...`；
- 过程参数显式声明 `INTENT(IN)`、`INTENT(OUT)` 或 `INTENT(INOUT)`；
- 公共过程的输入输出、单位、维度、坐标约定和错误行为必须有文档；
- 避免暴露内部辅助过程；
- 避免隐式接口和依赖编译器扩展的行为。

## 5. 数值类型

项目统一使用 `matrix_hydro_kinds` 中的类型别名，例如：

```fortran
real(wp) :: frequency
real(wp) :: added_mass
real(wp) :: excitation_force
```

规则：

- 不在各物理模块中重复定义项目级精度别名；
- 不随意混用默认 `REAL` 与 `real(wp)`；
- 常量使用明确的 kind；
- 对外数据类型明确数值精度要求；
- 对数值误差敏感的算法在模块规格中说明精度和条件数策略。

当前 `wp=real64` 是工程默认选择，不意味着所有算法都无需精度分析。

## 6. Domain Model 派生类型

领域类型必须具有明确物理语义。水动力系数数据不能只定义为没有说明的数组。

规格必须说明：

- 系数物理意义；
- 单位和量纲；
- 维度及索引顺序；
- 频率和波向单位及约定；
- 坐标系；
- 参考点；
- 六自由度排列；
- 数据有效性和可选状态。

算法内部工作区、缓存、历史卷积状态和临时求解器数组，不得无理由提升为公共领域状态。

是否属于 Domain Model，应根据是否需要跨分区交换判断，而不是根据它是否为派生类型判断。

## 7. 错误处理

生产库不得在普通错误路径中使用 `STOP` 或 `ERROR STOP` 终止宿主程序。

公共过程应返回明确状态信息。具体状态类型和 API 形式由后续状态管理模块规格确定。

错误处理至少区分：

- 输入数据不合法；
- 数据维度不匹配；
- 数值计算失败；
- 资源或文件访问失败；
- 不支持的配置；
- 内部不变量被破坏。

测试程序可以使用 `ERROR STOP` 使测试失败；生产库不得将其作为常规错误报告方式。

## 8. 纯过程和状态管理

- 对无副作用的数学函数，在语义允许时优先考虑 `PURE`。
- 对逐元素运算，在语义允许时考虑 `ELEMENTAL`。
- 不为追求形式而强行使用 `PURE`。
- 避免隐藏的可变全局状态。
- 算法历史状态应通过显式状态对象传递，或由所属组件明确拥有。
- 初始化、更新和结束过程的状态转移应在模块规格中定义。

## 9. 坐标和自由度约定

通用旋转、向量和矩阵运算属于 Foundation。

水动力领域中的坐标系标识、轴向、参考点、自由度顺序、旋转参数化、力和力矩正方向由 Domain Model 定义。

具体转换过程根据使用场景归属：

- 通用几何变换：Foundation；
- 外部水动力系数的参考点/坐标适配：Data；
- 物理模型内部运动学/动力学变换：Physics；
- Matrix 平台接口映射：Runtime。

不得仅因为多个功能都使用旋转矩阵，就把它们强行放进同一个业务 Module。

## 10. Fortran Module 与 CMake Target 的关系

两者不是一一对应关系：

- 一个 CMake Target 可以包含多个紧密相关的 Fortran Module。
- 一个逻辑分区可以由多个 CMake Target 组成。
- 一个 Fortran Module 不应自动成为一个静态库。
- 公共 `.mod` 文件必须通过 CMake Target 的使用要求正确传递。
- 每个实际编译 Target 使用独立的 `Fortran_MODULE_DIRECTORY`。
- 不使用递归文件通配符隐式收集生产源码；显式维护 Target 源文件清单。

当前目标映射见 `cmake-build-architecture.md`。

## 11. 测试代码组织

```text
tests/
├── unit/
├── analytical/
├── benchmark/
├── convergence/
├── integration/
└── regression/
```

每个测试用例应关联模块规格、验证计划、输入数据、独立参考结果、容差和执行记录。

## 12. AI Agent 修改要求

Agent 开始编码前必须确认目标 Module 的分区、允许依赖、所属 CMake Target、公共接口批准状态和对应验证用例。

不得未经批准修改 Domain Model 公共契约；不得引入 Data/Physics 互相依赖；不得将算法内部状态无理由提升为公共状态；不得通过 `STOP` 终止 Matrix 平台宿主进程；不得将未经验证的假设写成已确认物理约定。
