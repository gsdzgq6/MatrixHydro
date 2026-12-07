# CMake 与构建系统规则

- 常规工程构建必须使用 CMake Target，不得用临时编译器命令替代项目构建。
- 源文件必须显式添加到所属 Target，不使用递归文件通配符。
- 遵循 `docs/architecture/cmake-build-architecture.md` 规定的依赖方向。
- 使用 Fortran Module 的目标必须链接生成该 Module 的生产 Target，不得手工硬编码 `.mod` 路径。
- 编译器选项集中配置在 CMake Target 中，不写入 Fortran 源码。
- 除非有记录在案的理由，Debug 运行时检查必须保持开启。
- 每个测试使用稳定 ID，并注册到 CTest。
- 测试名称必须能追溯到模块和验证用例。
- 不得把编译器烟雾测试标记为物理或水动力验证测试。
- 不得仅为填充计划中的 Target 而创建空源码文件。
- 不得手工修改 CMake 缓存内部内容。
- 更换编译器或生成器时，必须使用新的构建目录。
- Data 与 Physics 的 CMake Target 不得互相链接。
- `MatrixHydro::Hydro` 是对外聚合入口，不是独立的第六个逻辑分区。

- 修改 Fortran Module、CMake Target 或跨分区依赖后，必须执行 `powershell -ExecutionPolicy Bypass -File .\scripts\Check-Architecture.ps1`。
- 默认保持 `MATRIX_HYDRO_ENABLE_ARCHITECTURE_CHECKS=ON`；不得为了绕过架构违规而关闭检查。
- 新增生产 Target 必须登记到 `docs/architecture/architecture-check-config.json`，并符合已批准的依赖矩阵。
