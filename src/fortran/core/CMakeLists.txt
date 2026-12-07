# Foundation：当前唯一包含已实现生产源码的静态库。
add_library(matrix_hydro_core STATIC
    matrix_hydro_kinds.f90
)

add_library(MatrixHydro::Core ALIAS matrix_hydro_core)

matrix_hydro_configure_fortran_target(matrix_hydro_core)
