# 测试体系

- `unit/`：小型函数和数据变换测试；
- `analytical/`：解析解和制造解测试；
- `benchmark/`：锁定版本的 OpenFAST 及其他软件基准对比；
- `convergence/`：时间步、频率离散和截断误差研究；
- `integration/`：多个已批准模块之间的交互测试；
- `regression/`：此前已验收用例的回归测试。
- `architecture/`：架构依赖检查工具自身的单元测试；架构合规扫描也通过 CTest 在此测试分类中注册。

每个用例必须有唯一编号，并能追溯到模块规格和验证计划。架构检查用例编号以 `ARCH-` 开头，具体规则见 `docs/architecture/architecture-checker.md`。
