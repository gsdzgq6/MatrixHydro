# Hydro：面向 Matrix 平台及外部调用方的统一公开入口。
# Hydro 是 CMake 聚合目标，不是第六个逻辑架构分区。
add_library(matrix_hydro INTERFACE)
add_library(MatrixHydro::Hydro ALIAS matrix_hydro)

target_link_libraries(matrix_hydro
    INTERFACE
        MatrixHydro::Runtime
)
