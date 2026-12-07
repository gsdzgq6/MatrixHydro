# Domain Model：当前尚无经评审的领域类型源码，因此使用接口目标。
# 首个正式领域类型模块获批后，再将本目标改为 STATIC 库。
add_library(matrix_hydro_model INTERFACE)
add_library(MatrixHydro::Model ALIAS matrix_hydro_model)

target_link_libraries(matrix_hydro_model
    INTERFACE
        MatrixHydro::Core
)
