program test_core_kinds
    use matrix_hydro_kinds, only: sp, wp, i32, i64
    implicit none

    real(sp) :: value_sp
    real(wp) :: value_wp
    integer(i32) :: value_i32
    integer(i64) :: value_i64

    value_sp = 0.0_sp
    value_wp = 0.0_wp
    value_i32 = 0_i32
    value_i64 = 0_i64

    if (storage_size(value_sp) /= 32) then
        error stop "Expected sp to use a 32-bit real kind."
    end if

    if (storage_size(value_wp) /= 64) then
        error stop "Expected wp to use a 64-bit real kind."
    end if

    if (storage_size(value_i32) /= 32) then
        error stop "Expected i32 to use a 32-bit integer kind."
    end if

    if (storage_size(value_i64) /= 64) then
        error stop "Expected i64 to use a 64-bit integer kind."
    end if

    print '(A)', "Matrix Hydro core kind test: PASS"
end program test_core_kinds
