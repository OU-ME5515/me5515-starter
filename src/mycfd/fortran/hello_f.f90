! f2py example kernel: forward Euler for dT/dt = -(T - T_inf)/tau.
! Pattern used all term: the hot loop in Fortran, the driver and plots in Python.
! Build:  bash scripts/build_fortran.sh      Use:  from mycfd import _hello_f
subroutine euler_decay(T0, T_inf, tau, dt, n, T)
  implicit none
  integer, intent(in)           :: n
  double precision, intent(in)  :: T0, T_inf, tau, dt
  double precision, intent(out) :: T(n + 1)
  integer :: k
  T(1) = T0
  do k = 1, n
     T(k + 1) = T(k) - dt * (T(k) - T_inf) / tau
  end do
end subroutine euler_decay
