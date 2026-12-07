# 子 Agent 规划

在首个端到端模块试点完成之前，不建议建立规模过大的 Agent 团队。

后续可考虑以下只读或专业审查 Agent：

- `openfast-analyst`：研究 OpenFAST 源码和算法，只读。
- `hydro-theory-reviewer`：独立审查物理理论、公式和量纲，只读。
- `verification-engineer`：执行已批准的测试并整理证据，不得修改生产代码或已批准的预言机。
- `code-reviewer`：审查实现、接口、错误处理和可维护性。

初期由主 Agent 负责实现。引入子 Agent 时，必须在各自配置中限定工具权限、可写文件范围和交付物。

## 架构检查要求

代码审查 Agent 在审查 Fortran Module 或 CMake Target 变更时，必须检查架构依赖报告。执行入口为 `scripts/Check-Architecture.ps1`，规则配置为 `docs/architecture/architecture-check-config.json`。架构检查通过不代表物理算法正确。
