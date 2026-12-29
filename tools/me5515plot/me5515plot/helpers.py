"""Plot helpers for the plots every CFD report needs."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import CenteredNorm, LogNorm

from .colormaps import DEFAULTS, check_cmap


# ----------------------------------------------------------------------------- convergence
def observed_order(h, err):
    """Observed order between consecutive grids: p_i = log(e_i/e_{i+1}) / log(h_i/h_{i+1})."""
    h, err = np.asarray(h, float), np.asarray(err, float)
    return np.log(err[:-1] / err[1:]) / np.log(h[:-1] / h[1:])


def slope_triangle(ax, order, x0, y0, size=0.5, flip=False, label=True, **kw):
    """Draw a reference-slope triangle on a log–log axis.

    x0, y0 : corner of the right angle's horizontal leg start, in data coordinates.
    size   : horizontal leg length in decades (log10).
    flip   : put the right angle on the upper-left (triangle above the line).
    """
    from . import COLORS
    color = kw.pop("color", COLORS["grey"])
    x1, y1 = x0 * 10**size, y0 * 10**(order * size)
    fs = plt.rcParams["xtick.labelsize"]
    if not flip:      # right angle at (x1, y0)
        ax.plot([x0, x1, x1, x0], [y0, y0, y1, y0], color=color, lw=0.8, zorder=1, **kw)
        if label:
            ax.annotate("1", (np.sqrt(x0 * x1), y0), xytext=(0, -2), textcoords="offset points",
                        ha="center", va="top", color=color, fontsize=fs)
            ax.annotate(f"{order:g}", (x1, np.sqrt(y0 * y1)), xytext=(2.5, 0),
                        textcoords="offset points", ha="left", va="center", color=color, fontsize=fs)
    else:             # right angle at (x0, y1)
        ax.plot([x0, x0, x1, x0], [y0, y1, y1, y0], color=color, lw=0.8, zorder=1, **kw)
        if label:
            ax.annotate("1", (np.sqrt(x0 * x1), y1), xytext=(0, 2), textcoords="offset points",
                        ha="center", va="bottom", color=color, fontsize=fs)
            ax.annotate(f"{order:g}", (x0, np.sqrt(y0 * y1)), xytext=(-2.5, 0),
                        textcoords="offset points", ha="right", va="center", color=color, fontsize=fs)
    return ax


def convergence(ax, h, err, label=None, order=None, annotate=True, marker="o", **kw):
    """Log–log error vs grid spacing with markers; optional reference slope and observed order.

    order    : expected formal order -> draws a slope triangle near the finest grids.
    annotate : append the observed order on the two finest grids to the legend label.
    """
    h, err = np.asarray(h, float), np.asarray(err, float)
    idx = np.argsort(h)[::-1]
    h, err = h[idx], err[idx]
    if annotate and len(h) >= 2:
        p = observed_order(h, err)[-1]
        label = f"{label}  ($p_\\mathrm{{obs}}$ = {p:.2f})" if label else f"$p_\\mathrm{{obs}}$ = {p:.2f}"
    line, = ax.loglog(h, err, marker=marker, label=label, **kw)
    if order is not None:
        # triangle below the finest two points, one third of a decade wide
        size = min(0.45, np.log10(h[0] / h[-1]) / 2.5)
        x0 = np.sqrt(h[0] * h[-1]) * 10**(-size / 2)       # centred in the data range
        y_line = err[-1] * (x0 / h[-1])**order              # where a slope-`order` line would be
        slope_triangle(ax, order, x0, y_line * 10**(-0.4), size=size)  # offset below the data
    ax.grid(True, which="major")
    ax.grid(True, which="minor", alpha=0.35, lw=0.35)
    return line


# ----------------------------------------------------------------------------------- fields
def field(ax, x, y, q, kind="sequential", cmap=None, label=None, cells=None, levels=None,
          log=False, colorbar=True, contours=0, equal=True, **kw):
    """Plot a 2-D field the ME 5515 way.

    x, y   : 1-D or 2-D coordinates. If they have one more point than q in each direction
             they are cell FACES -> FV cell averages are shown as flat cells (honest for FV data).
             Otherwise they are nodes -> smooth (Gouraud) shading.
    kind   : 'sequential' | 'diverging' (centred at zero) | 'cyclic'
    levels : int or array -> filled contours instead of a mesh plot (use ≤ ~15 levels).
    contours : overlay this many thin contour lines (0 = none).
    label  : colorbar label WITH units, e.g. r"$\\omega$ [s$^{-1}$]".
    """
    cmap = cmap or DEFAULTS[kind]
    check_cmap(cmap, expected=kind, stacklevel=3)
    q = np.asarray(q)
    norm = kw.pop("norm", None)
    if norm is None:
        if kind == "diverging":
            norm = CenteredNorm(0.0)
        elif log:
            norm = LogNorm()
    X, Y = (np.meshgrid(x, y, indexing="xy") if np.ndim(x) == 1 else (x, y))
    is_faces = X.shape[0] == q.shape[0] + 1 and X.shape[1] == q.shape[1] + 1
    if cells is None:
        cells = is_faces
    if levels is not None:
        if is_faces:  # contour needs nodes: use cell centres
            X = 0.25 * (X[:-1, :-1] + X[1:, :-1] + X[:-1, 1:] + X[1:, 1:])
            Y = 0.25 * (Y[:-1, :-1] + Y[1:, :-1] + Y[:-1, 1:] + Y[1:, 1:])
        m = ax.contourf(X, Y, q, levels=levels, cmap=cmap, norm=norm, **kw)
    else:
        m = ax.pcolormesh(X, Y, q, cmap=cmap, norm=norm,
                          shading="flat" if cells else "gouraud", rasterized=True, **kw)
    if contours:
        Xc, Yc = X, Y
        if is_faces and levels is None:
            Xc = 0.25 * (X[:-1, :-1] + X[1:, :-1] + X[:-1, 1:] + X[1:, 1:])
            Yc = 0.25 * (Y[:-1, :-1] + Y[1:, :-1] + Y[:-1, 1:] + Y[1:, 1:])
        ax.contour(Xc, Yc, q, levels=contours, colors="k", linewidths=0.35, alpha=0.55)
    if equal:
        ax.set_aspect("equal")
    ax.grid(False)
    if colorbar:
        cax = ax.inset_axes([1.03, 0.0, 0.035, 1.0])      # exactly as tall as the axes
        cb = ax.figure.colorbar(m, cax=cax)
        cb.outline.set_linewidth(0.4)
        cb.ax.tick_params(width=0.5, length=2.5)
        if label:
            cb.set_label(label)
        m._me5515_cbar = cb
    m._me5515_kind = kind
    return m


def label_panels(axes, labels="abcdefghij", fmt="({})", loc=(-0.02, 1.02)):
    """Add (a), (b), ... panel labels in the top-left corner of each axis."""
    for ax, l in zip(np.ravel(axes), labels):
        ax.text(*loc, fmt.format(l), transform=ax.transAxes, ha="right", va="bottom",
                fontweight="semibold", fontsize=plt.rcParams["axes.titlesize"])
