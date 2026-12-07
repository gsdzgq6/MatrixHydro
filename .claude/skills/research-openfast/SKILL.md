---
name: research-openfast
description: 研究指定 OpenFAST HydroDyn 功能，并在 Matrix 实现前形成可追溯的源码分析记录。
disable-model-invocation: true
---

# 研究 OpenFAST HydroDyn

参数：Matrix Hydro 模块编号，例如 `HD-003`。

## 执行步骤

1. 阅读 `CLAUDE.md`、模块目录清单和已有规格。
2. 确认 OpenFAST 参考基线。如果版本、标签或提交哈希尚未锁定，将其列为未解决的项目决策。
3. 查找官方文档和源码文件；如有已锁定的本地 OpenFAST 副本，优先使用该副本。
4. 跟踪相关过程及调用关系，尽可能记录精确路径和行号。
5. 提取方程、变量定义、单位、坐标约定、输入输出行为和数值细节。
6. 明确区分：
   - 从源码直接观察到的行为；
   - 官方文档中的说明；
   - 独立推导的数学关系；
   - 假设和未解决问题。
7. 识别潜在边界情况和候选验证测试。
8. 不得修改 Matrix 生产代码。

## 交付物

在 `docs/module-specifications/<MODULE_ID>/source-analysis.md` 下创建或更新分析草案，至少包含：

- 研究范围及 OpenFAST 版本/提交哈希；
- 源码文件索引；
- 过程与调用关系图；
- 方程和约定；
- 输入输出映射；
- 边界情况；
- 未解决问题；
- 来源引用（网址和本地路径/行号）。

不得声称源码研究本身就能证明程序正确。
