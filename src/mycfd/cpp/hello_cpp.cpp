// C++ example kernel: forward Euler for dT/dt = -(T - T_inf)/tau.
// Same pattern as the Fortran example: the hot loop in C++, the driver and plots in Python.
// Build:  bash scripts/build_cpp.sh      Use:  from mycfd.hello import forward_euler_cpp
// extern "C" keeps the function name readable for Python (ctypes).
extern "C" void euler_decay(double T0, double T_inf, double tau, double dt, int n, double* T)
{
    T[0] = T0;                                   // T has n + 1 values, allocated by NumPy
    for (int k = 0; k < n; ++k)
        T[k + 1] = T[k] - dt * (T[k] - T_inf) / tau;
}
