"""Hello solver (Activity 1): forward Euler for Newtonian cooling, dT/dt = -(T - T_inf)/tau.

This is the smallest possible "CFD code": a discretization, a time loop, and a check
against the exact solution. Every assignment follows the same pattern.
"""
from __future__ import annotations

import ctypes
from pathlib import Path

import numpy as np


def exact(t, T0=1.0, T_inf=0.0, tau=1.0):
    return T_inf + (T0 - T_inf) * np.exp(-np.asarray(t) / tau)


def forward_euler(dt, t_end=1.0, T0=1.0, T_inf=0.0, tau=1.0):
    """Return times t^n and temperatures T^n with T^{n+1} = T^n - dt (T^n - T_inf)/tau."""
    steps = int(round(t_end / dt))
    t = np.linspace(0.0, steps * dt, steps + 1)
    T = np.empty(steps + 1)
    T[0] = T0
    for n in range(steps):
        # Activity 1: replace the next line with Equation (2) of the handout, written in Python.
        # Use T[n + 1], T[n], dt, T_inf and tau, and write * for every product.
        raise NotImplementedError("write the forward Euler step in src/mycfd/hello.py")
    return t, T


def forward_euler_fortran(dt, t_end=1.0, T0=1.0, T_inf=0.0, tau=1.0):
    """Same scheme, time loop in Fortran via f2py (build with scripts/build_fortran.sh)."""
    from mycfd import _hello_f  # compiled extension
    steps = int(round(t_end / dt))
    T = _hello_f.euler_decay(T0, T_inf, tau, dt, steps)
    return np.linspace(0.0, steps * dt, steps + 1), T


def forward_euler_cpp(dt, t_end=1.0, T0=1.0, T_inf=0.0, tau=1.0):
    """Same scheme, time loop in C++ via ctypes (build with scripts/build_cpp.sh)."""
    f = ctypes.CDLL(str(Path(__file__).with_name("_hello_cpp.so"))).euler_decay
    f.restype = None
    f.argtypes = [ctypes.c_double] * 4 + [ctypes.c_int, np.ctypeslib.ndpointer(np.float64, flags="C")]
    steps = int(round(t_end / dt))
    T = np.empty(steps + 1)
    f(T0, T_inf, tau, dt, steps, T)
    return np.linspace(0.0, steps * dt, steps + 1), T
