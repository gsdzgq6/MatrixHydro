add_test(
    NAME ARCH-001-001-architecture-dependency-compliance
    COMMAND
        "${Python3_EXECUTABLE}"
        "${PROJECT_SOURCE_DIR}/scripts/check_architecture.py"
        --root "${PROJECT_SOURCE_DIR}"
)

set_tests_properties(ARCH-001-001-architecture-dependency-compliance
    PROPERTIES LABELS "architecture;static-analysis"
)

add_test(
    NAME ARCH-001-002-architecture-checker-self-tests
    COMMAND
        "${Python3_EXECUTABLE}" -m unittest discover
        -s "${PROJECT_SOURCE_DIR}/tests/architecture"
        -p "test_*.py"
)

set_tests_properties(ARCH-001-002-architecture-checker-self-tests
    PROPERTIES
        WORKING_DIRECTORY "${PROJECT_SOURCE_DIR}"
        LABELS "architecture;unit"
)
