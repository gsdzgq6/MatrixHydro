cmake_minimum_required(VERSION 3.24)

project(MatrixHydro
    VERSION 0.4.0
    DESCRIPTION "Matrix Hydro 水动力模块"
    LANGUAGES Fortran
)

# ---------------------------------------------------------------------------
# 项目构建选项
# ---------------------------------------------------------------------------
option(BUILD_TESTING "构建 Matrix Hydro 测试程序" ON)
option(MATRIX_HYDRO_ENABLE_ARCHITECTURE_CHECKS "在 CTest 中启用静态架构依赖检查" ON)
option(MATRIX_HYDRO_ENABLE_RUNTIME_CHECKS
    "在 Debug 配置下启用 GNU Fortran 运行时检查" ON)
option(MATRIX_HYDRO_ENABLE_FPE_TRAPS
    "在 Debug 配置下捕获无效运算、除零和溢出异常" OFF)
option(MATRIX_HYDRO_WARNINGS_AS_ERRORS
    "将 GNU Fortran 编译警告视为错误" OFF)

set(CMAKE_Fortran_STANDARD 2008)
set(CMAKE_Fortran_STANDARD_REQUIRED ON)
set(CMAKE_Fortran_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

if(NOT CMAKE_Fortran_COMPILER_ID STREQUAL "GNU")
    message(FATAL_ERROR
        "当前工程基线要求使用 GNU Fortran（gfortran）。"
        "检测到的编译器：${CMAKE_Fortran_COMPILER_ID}")
endif()

message(STATUS "==================================================")
message(STATUS " Matrix Hydro ${PROJECT_VERSION}")
message(STATUS "==================================================")
message(STATUS "Fortran 编译器       : ${CMAKE_Fortran_COMPILER}")
message(STATUS "编译器标识           : ${CMAKE_Fortran_COMPILER_ID}")
message(STATUS "编译器版本           : ${CMAKE_Fortran_COMPILER_VERSION}")
message(STATUS "Fortran 标准         : ${CMAKE_Fortran_STANDARD}")
message(STATUS "构建配置             : ${CMAKE_BUILD_TYPE}")
message(STATUS "构建测试             : ${BUILD_TESTING}")
message(STATUS "运行时检查           : ${MATRIX_HYDRO_ENABLE_RUNTIME_CHECKS}")
message(STATUS "浮点异常捕获         : ${MATRIX_HYDRO_ENABLE_FPE_TRAPS}")
message(STATUS "警告视为错误         : ${MATRIX_HYDRO_WARNINGS_AS_ERRORS}")

# ---------------------------------------------------------------------------
# 公共编译选项
# 此目标属于构建基础设施，不属于五个生产架构分区。
# ---------------------------------------------------------------------------
add_library(matrix_hydro_build_options INTERFACE)
add_library(MatrixHydro::BuildOptions ALIAS matrix_hydro_build_options)

target_compile_options(matrix_hydro_build_options INTERFACE
    "$<$<COMPILE_LANG_AND_ID:Fortran,GNU>:-Wall>"
    "$<$<COMPILE_LANG_AND_ID:Fortran,GNU>:-Wextra>"
    "$<$<COMPILE_LANG_AND_ID:Fortran,GNU>:-Wimplicit-interface>"
    "$<$<COMPILE_LANG_AND_ID:Fortran,GNU>:-Wsurprising>"
)

if(MATRIX_HYDRO_WARNINGS_AS_ERRORS)
    target_compile_options(matrix_hydro_build_options INTERFACE
        "$<$<COMPILE_LANG_AND_ID:Fortran,GNU>:-Werror>"
    )
endif()

if(MATRIX_HYDRO_ENABLE_RUNTIME_CHECKS)
    target_compile_options(matrix_hydro_build_options INTERFACE
        "$<$<AND:$<CONFIG:Debug>,$<COMPILE_LANG_AND_ID:Fortran,GNU>>:-fcheck=all>"
        "$<$<AND:$<CONFIG:Debug>,$<COMPILE_LANG_AND_ID:Fortran,GNU>>:-fbacktrace>"
    )
endif()

if(MATRIX_HYDRO_ENABLE_FPE_TRAPS)
    target_compile_options(matrix_hydro_build_options INTERFACE
        "$<$<AND:$<CONFIG:Debug>,$<COMPILE_LANG_AND_ID:Fortran,GNU>>:-ffpe-trap=invalid,zero,overflow>"
    )
endif()

# 为每个实际编译的 Fortran 目标设置独立的 .mod 输出目录。
# 同时将该目录作为构建阶段的公共包含目录传递给依赖方。
function(matrix_hydro_configure_fortran_target target_name)
    set(_module_dir "${CMAKE_CURRENT_BINARY_DIR}/fortran-modules/${target_name}")
    file(MAKE_DIRECTORY "${_module_dir}")

    set_target_properties(${target_name} PROPERTIES
        Fortran_MODULE_DIRECTORY "${_module_dir}"
    )

    target_include_directories(${target_name}
        PUBLIC
            "$<BUILD_INTERFACE:${_module_dir}>"
    )

    target_link_libraries(${target_name}
        PRIVATE
            MatrixHydro::BuildOptions
    )
endfunction()

# ---------------------------------------------------------------------------
# 生产代码：按依赖方向先声明底层分区，再声明上层分区。
# ---------------------------------------------------------------------------
add_subdirectory(src/fortran)

# ---------------------------------------------------------------------------
# 测试程序
# ---------------------------------------------------------------------------
if(BUILD_TESTING)
    include(CTest)
    enable_testing()

    if(MATRIX_HYDRO_ENABLE_ARCHITECTURE_CHECKS)
        # 架构检查只使用 Python 标准库，不引入第三方 Python 包。
        find_package(Python3 3.8 REQUIRED COMPONENTS Interpreter)
        message(STATUS "Python 解释器        : ${Python3_EXECUTABLE}")
        message(STATUS "架构依赖检查         : ON")
    else()
        message(STATUS "架构依赖检查         : OFF")
    endif()

    add_subdirectory(tests)
endif()
