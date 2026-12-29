"""Compute step: run the hello solver on a sequence of time steps and save raw results.

Writes results/hello.npz and results/hello.json. Plotting is a separate step
(scripts/make_figures.py), so you never re-run a solver just to restyle a plot.
"""
import json
import subprocess
from pathlib import Path

import numpy as np

from mycfd.hello import exact, forward_euler

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(exist_ok=True)

params = dict(T0=1.0, T_inf=0.0, tau=1.0, t_end=1.0, dts=[0.2, 0.1, 0.05, 0.025, 0.0125])
data = {}
errors = []
for i, dt in enumerate(params["dts"]):
    t, T = forward_euler(dt, params["t_end"], params["T0"], params["T_inf"], params["tau"])
    data[f"t_{i}"], data[f"T_{i}"] = t, T
    errors.append(abs(T[-1] - exact(params["t_end"], params["T0"], params["T_inf"], params["tau"])))
data["dt"] = np.array(params["dts"])
data["err"] = np.array(errors)
np.savez(OUT / "hello.npz", **data)

try:
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True).stdout.strip() or "no-git"
except OSError:
    commit = "no-git"
(OUT / "hello.json").write_text(json.dumps({**params, "git": commit}, indent=2))
print("wrote", OUT / "hello.npz")
