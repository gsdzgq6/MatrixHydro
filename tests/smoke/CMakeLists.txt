add_executable(test_compiler_smoke
    compiler_smoke.f90
)

matrix_hydro_configure_fortran_target(test_compiler_smoke)

add_test(
    NAME TOOLCHAIN-000-001-compiler-smoke
    COMMAND test_compiler_smoke
)

set_tests_properties(TOOLCHAIN-000-001-compiler-smoke
    PROPERTIES LABELS "toolchain;smoke"
)
