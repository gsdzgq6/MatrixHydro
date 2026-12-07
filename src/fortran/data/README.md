# 数据层（Data）

本目录用于外部水动力数据输入、WAMIT 文件解析、量纲转换、坐标/参考点适配、插值和数据验证。

当前已建立 CMake 接口目标，尚未实现生产级解析器。Data 只能依赖 Domain Model 和 Foundation，不得依赖 Physics。
