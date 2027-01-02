"""Verification tests. A test here is a *claim about your numerics* that CI checks on every push.

Pattern for every assignment: run on a sequence of grids/time steps, compute the observed
order, and assert it matches the formal order.
"""
from pathlib import Path

import numpy as np
import pytest

import mycfd
from mycfd.hello import exact, forward_euler


def observed_order(dts, errs):
    dts, errs = np.asarray(dts), np.asarray(errs)
    return np.log(errs[:-1] / errs[1:]) / np.log(dts[:-1] / dts[1:])


def test_forward_euler_is_first_order():
    dts = [0.1, 0.05, 0.025, 0.0125]
    case = dict(T0=5.0, T_inf=1.0, tau=2.0)      # with T_inf = 0 and tau = 1, some wrong formulas would pass
    errs = [abs(forward_euler(dt, **case)[1][-1] - exact(1.0, **case)) for dt in dts]
    p = observed_order(dts, errs)
    assert p[-1] == pytest.approx(1.0, abs=0.05)


def test_fortran_kernel_matches_python():
    pytest.importorskip("mycfd._hello_f", reason="run scripts/build_fortran.sh first")
    from mycfd.hello import forward_euler_fortran
    _, T_py = forward_euler(0.01)
    _, T_f = forward_euler_fortran(0.01)
    np.testing.assert_allclose(T_f, T_py, rtol=1e-14)


@pytest.mark.skipif(not Path(mycfd.__file__).with_name("_hello_cpp.so").exists(),
                    reason="run scripts/build_cpp.sh first")
def test_cpp_kernel_matches_python():
    from mycfd.hello import forward_euler_cpp
    _, T_py = forward_euler(0.01)
    _, T_c = forward_euler_cpp(0.01)
    np.testing.assert_allclose(T_c, T_py, rtol=1e-12)
