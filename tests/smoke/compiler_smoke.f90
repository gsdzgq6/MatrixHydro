program compiler_smoke
    use, intrinsic :: iso_fortran_env, only: real64
    implicit none

    real(real64) :: sample_value

    sample_value = 1.25_real64

    if (storage_size(sample_value) /= 64) then
        error stop "Expected real64 to have 64 bits."
    end if

    if (abs(sample_value - 1.25_real64) > epsilon(sample_value)) then
        error stop "Unexpected floating-point arithmetic result."
    end if

    print '(A)', "Matrix Hydro compiler smoke test: PASS"
end program compiler_smoke
