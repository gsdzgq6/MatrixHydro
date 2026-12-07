module matrix_hydro_kinds
    use, intrinsic :: iso_fortran_env, only: real32, real64, int32, int64
    implicit none
    private

    ! Project-wide numerical kinds.
    ! Physical algorithms must still document units and numerical assumptions.
    integer, parameter, public :: sp  = real32
    integer, parameter, public :: wp  = real64
    integer, parameter, public :: i32 = int32
    integer, parameter, public :: i64 = int64

end module matrix_hydro_kinds
