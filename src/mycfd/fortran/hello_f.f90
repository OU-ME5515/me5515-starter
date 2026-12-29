! f2py example kernel: forward Euler for dT/dt = -(T - T_inf)/tau.
! Pattern used all term: the hot loop in Fortran, the driver and plots in Python.
! Build:  bash scripts/build_fortran.sh      Use:  from mycfd import _hello_f
subroutine euler_decay(T0, T_inf, tau, dt, steps, T)
  implicit none
  integer, intent(in)           :: steps
  double precision, intent(in)  :: T0, T_inf, tau, dt
  double precision, intent(out) :: T(steps + 1)
  integer :: n
  T(1) = T0
  do n = 1, steps
     T(n + 1) = T(n) - dt * (T(n) - T_inf) / tau
  end do
end subroutine euler_decay
