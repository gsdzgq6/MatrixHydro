add_executable(test_core_kinds
    test_core_kinds.f90
)

target_link_libraries(test_core_kinds
    PRIVATE
        MatrixHydro::Core
)

matrix_hydro_configure_fortran_target(test_core_kinds)

add_test(
    NAME CORE-001-001-kind-widths
    COMMAND test_core_kinds
)

set_tests_properties(CORE-001-001-kind-widths
    PROPERTIES LABELS "unit;core"
)
