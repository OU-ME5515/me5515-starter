"""Verification tests. A test here is a *claim about your numerics* that CI checks on every push.

Pattern for every assignment: run on a sequence of grids/time steps, compute the observed
order, and assert it matches the formal order.
"""
import numpy as np
import pytest

from mycfd.hello import exact, forward_euler


def observed_order(dts, errs):
    dts, errs = np.asarray(dts), np.asarray(errs)
    return np.log(errs[:-1] / errs[1:]) / np.log(dts[:-1] / dts[1:])


def test_forward_euler_is_first_order():
    dts = [0.1, 0.05, 0.025, 0.0125]
    errs = [abs(forward_euler(dt)[1][-1] - exact(1.0)) for dt in dts]
    p = observed_order(dts, errs)
    assert p[-1] == pytest.approx(1.0, abs=0.05)


def test_fortran_kernel_matches_python():
    pytest.importorskip("mycfd._hello_f", reason="run scripts/build_fortran.sh first")
    from mycfd.hello import forward_euler_fortran
    _, T_py = forward_euler(0.01)
    _, T_f = forward_euler_fortran(0.01)
    np.testing.assert_allclose(T_f, T_py, rtol=1e-14)
