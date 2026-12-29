"""Minimal, dependency-free VTK writer (legacy ASCII format) for structured 2-D/3-D grids.

ParaView, VisIt and PyVista all read these files. Use them for anything matplotlib
should not do: 3-D fields, iso-surfaces, 3-D streamlines, large curvilinear grids.

    write_vtk("results/cavity_0100.vtk", x, y,                     # node coordinates
              point_data={"psi": psi},                            # shape (ny, nx) at nodes
              cell_data={"p": p, "velocity": (u_c, v_c)})         # shape (ny-1, nx-1)

x, y (, z): 1-D arrays -> rectilinear grid; 2-D/3-D arrays (same shape) -> curvilinear grid
(e.g., a body-fitted grid). Array index order is (k, j, i) = (z, y, x),
i.e. numpy's natural `q[j, i]` for 2-D.

For time series, write one file per output step (case_0000.vtk, case_0001.vtk, ...).
ParaView loads the numbered files as a time series automatically.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np


def _fmt(a) -> str:
    return "\n".join(" ".join(f"{v:.9g}" for v in row) for row in np.atleast_2d(a))


def write_vtk(path, x, y, z=None, point_data=None, cell_data=None, title="ME5515 output"):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    x, y = np.asarray(x, float), np.asarray(y, float)
    curvilinear = x.ndim > 1
    if curvilinear:
        z = np.zeros_like(x) if z is None else np.asarray(z, float)
        shape = x.shape                                   # (ny, nx) or (nz, ny, nx)
        if x.ndim == 2:
            shape = (1,) + shape
            x, y, z = (a[None] for a in (x, y, z))
        nz, ny, nx = shape
    else:
        z = np.zeros(1) if z is None else np.asarray(z, float)
        nx, ny, nz = len(x), len(y), len(z)
    npts = nx * ny * nz
    ncells = max(nx - 1, 1) * max(ny - 1, 1) * max(nz - 1, 1)

    lines = ["# vtk DataFile Version 3.0", title[:250], "ASCII"]
    if curvilinear:
        lines += ["DATASET STRUCTURED_GRID", f"DIMENSIONS {nx} {ny} {nz}", f"POINTS {npts} double"]
        pts = np.column_stack([x.ravel(), y.ravel(), z.ravel()])
        lines.append(_fmt(pts))
    else:
        lines += ["DATASET RECTILINEAR_GRID", f"DIMENSIONS {nx} {ny} {nz}",
                  f"X_COORDINATES {nx} double", _fmt(x[None]),
                  f"Y_COORDINATES {ny} double", _fmt(y[None]),
                  f"Z_COORDINATES {nz} double", _fmt(z[None])]

    def block(data, n, kind):
        out = [f"{kind}_DATA {n}"]
        for name, arr in data.items():
            if isinstance(arr, (tuple, list)):             # vector field
                comps = [np.asarray(a, float).ravel() for a in arr]
                while len(comps) < 3:
                    comps.append(np.zeros_like(comps[0]))
                if comps[0].size != n:
                    raise ValueError(f"{name}: {comps[0].size} values, expected {n}")
                out += [f"VECTORS {name} double", _fmt(np.column_stack(comps))]
            else:
                a = np.asarray(arr, float).ravel()
                if a.size != n:
                    raise ValueError(f"{name}: {a.size} values, expected {n}")
                out += [f"SCALARS {name} double 1", "LOOKUP_TABLE default", _fmt(a[:, None])]
        return out

    if cell_data:
        lines += block(cell_data, ncells, "CELL")
    if point_data:
        lines += block(point_data, npts, "POINT")
    path.write_text("\n".join(lines) + "\n")
    return path
