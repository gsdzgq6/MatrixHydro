# Runtime：负责运行生命周期、模型调度和平台集成。
# 当前尚无正式运行时源码，因此先使用接口目标。
add_library(matrix_hydro_runtime INTERFACE)
add_library(MatrixHydro::Runtime ALIAS matrix_hydro_runtime)

target_link_libraries(matrix_hydro_runtime
    INTERFACE
        MatrixHydro::Data
        MatrixHydro::Physics
        MatrixHydro::Model
)
