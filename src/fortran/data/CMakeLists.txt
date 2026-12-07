# Data：只依赖领域契约和基础设施，不得依赖 Physics。
# 首个正式数据处理实现获批后，再将本目标改为 STATIC 库。
add_library(matrix_hydro_data INTERFACE)
add_library(MatrixHydro::Data ALIAS matrix_hydro_data)

target_link_libraries(matrix_hydro_data
    INTERFACE
        MatrixHydro::Model
)
