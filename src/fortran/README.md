# Fortran 首期实现

首期 Fortran 源码按五个逻辑架构分区组织：

- `core/`：基础与数值；
- `model/`：领域模型与契约；
- `data/`：数据读取、解析和标准化；
- `potential_flow/`、`physics/`：势流子模型及物理模型聚合；
- `runtime/`：运行与平台集成；
- `hydro/`：对外聚合入口。

当前工程采用 GNU Fortran 和 Fortran 2008 暂定基线，使用 CMake 构建。具体约束见 `docs/architecture/`。
