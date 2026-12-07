# Matrix Hydro CMake 构建架构

**文档编号：** MH-BUILD-001  
**版本：** 1.2  
**状态：** 已实施，待项目负责人验收  
**适用工具链：** Windows、GNU Fortran、CMake、Ninja

## 1. 设计目标

- 将五个逻辑架构分区落实为稳定、可独立引用的 CMake Target。
- 使 CMake 依赖关系与架构依赖矩阵一致。
- 明确 Data 与 Physics 并列，禁止二者直接依赖。
- 为每个实际编译的 Fortran Target 隔离生成的 `.mod` 文件。
- 统一编译器选项，避免在数值源码中嵌入编译器参数。
- 允许通过 CTest 名称和标签选择性执行测试。
- 将五分区依赖规则纳入自动静态检查，并由 CTest 执行。
- 不创建空的生产库或虚假的数值实现。

## 2. 逻辑分区与 CMake Target 映射

| 逻辑分区/入口 | CMake Target | 当前类型 | 当前状态 |
|---|---|---|---|
| Foundation & Numerics | `MatrixHydro::Core` | `STATIC` | 已有基础精度 Module |
| Domain Model & Contracts | `MatrixHydro::Model` | `INTERFACE` | 已建立目标，尚无领域类型源码 |
| Data | `MatrixHydro::Data` | `INTERFACE` | 已建立目标，尚无生产解析器 |
| Physics / Potential Flow | `MatrixHydro::PotentialFlow` | `INTERFACE` | 已建立目标，尚无势流算法 |
| Physics 聚合 | `MatrixHydro::Physics` | `INTERFACE` | 已建立目标，聚合势流及未来模型 |
| Runtime & Integration | `MatrixHydro::Runtime` | `INTERFACE` | 已建立目标，尚无运行时源码 |
| 对外聚合入口 | `MatrixHydro::Hydro` | `INTERFACE` | 已建立目标，不属于第六个分区 |
| 构建基础设施 | `MatrixHydro::BuildOptions` | `INTERFACE` | 集中管理 GNU Fortran 编译选项 |

`INTERFACE` 目标只建立构建依赖和稳定目标名称，不产生对象文件，也不表示对应功能已经实现。

## 3. CMake 目标依赖关系

```text
MatrixHydro::Hydro
        |
        v
MatrixHydro::Runtime
   |       |        |
   v       v        v
 Data   Physics   Model
   |       |
   |       v
   |   PotentialFlow
   |       |
   +-------+
       |
       v
     Model
       |
       v
     Core
```

图中 `Model` 在多个分支中是同一个 CMake Target，不是重复创建的目标。

更准确的依赖边如下：

- Model -> Core
- Data -> Model
- PotentialFlow -> Model
- Physics -> PotentialFlow
- Runtime -> Data、Physics、Model
- Hydro -> Runtime

图中的箭头表示依赖方向。Data 与 Physics 之间没有依赖边。Physics 聚合目标包含势流子模型；Runtime 同时协调 Data 和 Physics。

## 4. 源码目录与 CMake 子目录

```text
src/fortran/
├── CMakeLists.txt
├── core/
│   ├── CMakeLists.txt
│   └── matrix_hydro_kinds.f90
├── model/
│   ├── CMakeLists.txt
│   └── README.md
├── data/
│   ├── CMakeLists.txt
│   └── README.md
├── potential_flow/
│   ├── CMakeLists.txt
│   └── README.md
├── physics/
│   ├── CMakeLists.txt
│   └── README.md
├── runtime/
│   ├── CMakeLists.txt
│   └── README.md
└── hydro/
    ├── CMakeLists.txt
    └── README.md
```

`potential_flow/` 目前作为独立子目录保留，以减少现有路径变更。它在逻辑上属于 Physics 分区，并通过 `MatrixHydro::Physics` 聚合目标对外提供。

## 5. 目标类型与演进规则

### 5.1 实际编译目标

当分区中存在经评审的生产源码时，使用 `STATIC` 等实际编译目标。例如当前 `MatrixHydro::Core`。

### 5.2 接口聚合目标

尚无生产源码的分区使用 `INTERFACE` 目标。禁止创建空 Fortran 源文件来制造编译产物。

首个真实源码经规格和接口评审后，才将相应目标转换为编译库。

例如 Data 未来加入正式解析器时，可改为：

```cmake
add_library(matrix_hydro_data STATIC
    matrix_hydro_wamit_parser.f90
)

add_library(MatrixHydro::Data ALIAS matrix_hydro_data)

matrix_hydro_configure_fortran_target(matrix_hydro_data)

target_link_libraries(matrix_hydro_data
    PUBLIC MatrixHydro::Model
)
```

示例仅说明目标转换方式，不表示解析器已经实现或接口已经批准。

## 6. Fortran Module 文件隔离

每个实际编译的 Fortran Target 都必须拥有独立的 `Fortran_MODULE_DIRECTORY`。

当前 Core 的生成目录位于构建目录中的：

```text
build/
  src/fortran/core/fortran-modules/matrix_hydro_core/
```

测试可执行目标也使用各自独立的 Module 输出目录。

生成目录通过 Target 的构建接口包含目录传递。使用某个 Fortran Module 的消费者必须链接生成该 Module 的 Target，不得手工硬编码 `.mod` 搜索路径。

## 7. 编译器选项

`MatrixHydro::BuildOptions` 集中管理 GNU Fortran 编译选项：

- `-Wall`
- `-Wextra`
- `-Wimplicit-interface`
- `-Wsurprising`

Debug 配置下，`MATRIX_HYDRO_ENABLE_RUNTIME_CHECKS=ON` 启用：

- `-fcheck=all`
- `-fbacktrace`

可选配置：

- `MATRIX_HYDRO_ENABLE_FPE_TRAPS=ON`：在 Debug 配置下启用浮点异常捕获。数值内核尚未准备好前保持关闭。
- `MATRIX_HYDRO_WARNINGS_AS_ERRORS=ON`：将警告视为错误。代码库尚未达到无警告状态前，不建议全局启用。

## 8. 测试命名与筛选

测试使用稳定编号，例如：

```text
TOOLCHAIN-000-001-compiler-smoke
CORE-001-001-kind-widths
COORD-002-001-...
HD-003-001-...
```

命令示例：

```powershell
ctest --test-dir build --output-on-failure
ctest --test-dir build -R CORE
ctest --test-dir build -R COORD-002
ctest --test-dir build -L unit
.\scripts\Test-Module.ps1 -ModuleId CORE
```

测试名称必须能追溯到模块规格和验证计划。编译器烟雾测试不属于水动力验证用例。

## 9. 常用构建命令

```powershell
.\scripts\Configure.ps1
.\scripts\Build.ps1
.\scripts\Test.ps1

# 构建单个目标
cmake --build build --target matrix_hydro_core

# 使用独立目录配置 Release
.\scripts\Configure.ps1 -BuildDir build-release -Configuration Release
.\scripts\Build.ps1 -BuildDir build-release -Configuration Release
.\scripts\Test.ps1 -BuildDir build-release -Configuration Release
```

更换编译器或 CMake 生成器时，必须使用新的构建目录。

## 10. 架构依赖检查集成

默认配置 `MATRIX_HYDRO_ENABLE_ARCHITECTURE_CHECKS=ON`。当 `BUILD_TESTING=ON` 时，CMake 查找 Python 3.8 或更高版本，并注册两个架构测试：

- `ARCH-001-001-architecture-dependency-compliance`：检查当前工程的 Fortran Module 和 CMake Target 依赖；
- `ARCH-001-002-architecture-checker-self-tests`：运行检查器自身的单元测试。

执行全部测试：

```powershell
.\scripts\Test.ps1
```

只执行架构测试：

```powershell
ctest --test-dir build -R ARCH- --output-on-failure
```

独立执行架构检查：

```powershell
.\scripts\Check-Architecture.ps1
```

架构检查的具体规则、配置维护方式和静态分析边界见 `architecture-checker.md`。

## 11. 当前边界

本构建架构尚未定义：

- 最终公共 Fortran API；
- 完整 Fortran Module 依赖图；
- 水动力数值算法；
- OpenFAST 兼容性矩阵；
- 水动力算法验收容差。

这些内容必须在相应模块规格和验证计划中另行定义。
