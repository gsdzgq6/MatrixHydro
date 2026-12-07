# 势流是 Physics 分区中的一个物理模型子系统。
# 它消费标准领域数据，不得依赖 Data 的文件解析实现。
# 首个正式势流算法获批后，再将本目标改为 STATIC 库。
add_library(matrix_hydro_potential_flow INTERFACE)
add_library(MatrixHydro::PotentialFlow ALIAS matrix_hydro_potential_flow)

target_link_libraries(matrix_hydro_potential_flow
    INTERFACE
        MatrixHydro::Model
)
