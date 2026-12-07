# ADR-0001：Windows Fortran 构建工具链

- **状态：** 已批准用于初始工程；最低支持版本仍待确定
- **日期：** 2026-12-07
- **决策负责人：** Matrix Hydro 项目负责人

## 背景

Matrix Hydro 初始开发环境为 Windows、GNU Fortran、CMake 和本地 Git。

## 决策

- 初始 Fortran 编译器采用 GNU Fortran（`gfortran`）。
- 构建系统采用 CMake。
- 首选 CMake 生成器为 Ninja。
- Windows 项目命令行采用 PowerShell。
- 使用本地 Git，不假定存在远程仓库。
- Fortran 2008 作为暂定语言基线。
- 起始工程要求 CMake 3.24 或更高版本。

## 已验证开发环境

验证日期：2026-12-07。

| 组件 | 实测版本/路径 |
|---|---|
| 操作系统/命令行 | Windows PowerShell |
| gfortran | GNU Fortran 16.1.0（MSYS2 构建） |
| gfortran 路径 | `D:\\msys64\\mingw64\\bin\\gfortran.exe` |
| CMake | 4.4.3 |
| CMake 路径 | `D:\\Program Files\\CMake\\bin\\cmake.exe` |
| Ninja | 1.13.2 |
| Ninja 路径 | `X:\\Fortran运行环境配置\\tools\\mingw64\\bin\\ninja.exe` |
| Git | 已检测到 |

以上绝对路径仅用于记录当时的开发环境，不得复制为其他开发者的固定配置。

## 验证证据

- CMake 配置：通过；
- Fortran 编译器识别：通过；
- Fortran 编译和链接：通过；
- CTest 编译器烟雾测试：通过（1/1）。

这些是单台开发机上的实测版本，不代表项目最低支持版本。

## 影响

- PowerShell 必须能够找到 `cmake` 和 `gfortran`。
- Ninja 是首选生成器。
- 更换编译器或生成器必须使用新的 CMake 构建目录。
- 应避免因 PATH 顺序错误而选择其他 `gfortran.exe`。
- 编译器发行版和运行时库必须保持一致。已验证编译器来自 MSYS2 MINGW64；Ninja 来自单独工具目录。

## 待确定事项

- 最低支持的 gfortran 版本；
- Fortran 标准的最终批准；
- 是否为所有开发者统一锁定编译器发行版和版本。
