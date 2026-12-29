"""Plot step: read results/ and write figures/ (PDF + PNG, git commit in metadata)."""
from pathlib import Path

import numpy as np

import me5515plot as mp
from mycfd.hello import exact

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
d = np.load(ROOT / "results" / "hello.npz")
mp.use()

# 1. solution vs exact (half width)
fig, ax = mp.figure("half")
tf = np.linspace(0, 1, 200)
ax.plot(tf, exact(tf), **mp.EXACT, label="exact")
for i, mk in ((0, "o"), (2, "s")):
    ax.plot(d[f"t_{i}"], d[f"T_{i}"], marker=mk, ms=3, lw=1.0,
            label=f"forward Euler, $\\Delta t = {d['dt'][i]:g}\\,\\tau$")
ax.set(xlabel=r"$t/\tau$", ylabel=r"$(T-T_\infty)/(T_0-T_\infty)$")
ax.legend()
mp.save(fig, "hello_solution", figdir=FIG)

# 2. convergence (half width)
fig, ax = mp.figure("half")
mp.convergence(ax, d["dt"], d["err"], label="forward Euler", order=1)
ax.set(xlabel=r"time step $\Delta t/\tau$", ylabel=r"error at $t=\tau$ [–]")
ax.legend(loc="upper left")
mp.save(fig, "hello_convergence", figdir=FIG)
print("wrote figures to", FIG)
