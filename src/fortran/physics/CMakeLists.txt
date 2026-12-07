# Physics 聚合目标：组织势流及未来其他物理模型。
# Data 与 Physics 保持并列，二者不得建立直接依赖。
add_library(matrix_hydro_physics INTERFACE)
add_library(MatrixHydro::Physics ALIAS matrix_hydro_physics)

target_link_libraries(matrix_hydro_physics
    INTERFACE
        MatrixHydro::PotentialFlow
)
