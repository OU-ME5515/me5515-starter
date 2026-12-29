"""me5515plot — the ME 5515 figure toolkit.

    import me5515plot as mp
    mp.use()                                   # publication style (reports)
    fig, ax = mp.figure("half")                # sized to the LaTeX template
    ax.plot(x, u_num, label="upwind, N = 64")
    ax.plot(x, u_exact, **mp.EXACT, label="exact")
    ax.set(xlabel=r"$x$ [m]", ylabel=r"$u$ [m s$^{-1}$]")
    mp.save(fig, "a1_profiles")                # -> figures/a1_profiles.pdf + .png, audited

See GUIDELINES.md for the rules (sizes, formats, colormaps, 3-D).
"""
from __future__ import annotations

from importlib import resources as _res
from pathlib import Path as _Path

import matplotlib as _mpl
import matplotlib.pyplot as _plt
from matplotlib import font_manager as _fm

from . import colormaps
from .colormaps import check_cmap
from .helpers import convergence, field, label_panels, observed_order, slope_triangle
from .output import audit, save, save_animation
from .palettes import Palette, check as check_palette
from .vtk import write_vtk

__all__ = ["use", "figure", "SIZES", "COLORS", "EXACT", "BENCHMARK", "REFERENCE",
           "save", "save_animation", "audit", "field", "convergence", "slope_triangle",
           "observed_order", "label_panels", "check_cmap", "colormaps", "write_vtk",
           "Palette", "check_palette", "LINES", "ACCENT"]
__version__ = "0.2.0"

# ----------------------------------------------------------------------------------------
# Standard sizes (inches). Text width of templates/report = 6.5 in.
# Include figures at native size so the fonts match the page.
SIZES = {
    "full":   (6.5, 3.6),     # full text width
    "half":   (3.15, 2.5),    # two side by side in the report
    "third":  (2.05, 1.9),
    "column": (3.4, 2.6),     # one column of a two-column AIAA/ASME paper
    "square": (3.15, 3.0),
    "slide":  (6.4, 3.6),     # use with mp.use("slides")
    "wide":   (6.5, 2.4),     # field plots of elongated domains (channels, shock tubes)
}

# Okabe–Ito (colour-blind safe), in cycle order
COLORS = {
    "blue": "#0072B2", "vermillion": "#D55E00", "green": "#009E73", "purple": "#CC79A7",
    "orange": "#E69F00", "sky": "#56B4E9", "yellow": "#F0E442", "ink": "#1F2328",
    "grey": "#8C959F",
}

# Visual conventions for V&V plots — the same everywhere in the course:
#   numerical results  -> coloured lines, in the order of the active palette
#   exact / analytic   -> thin near-black solid line, drawn on top
#   benchmark data     -> near-black open markers, no line (e.g., Ghia et al. 1982, DNS)
#   reference slopes   -> grey dashed (see slope_triangle)
EXACT = dict(color=COLORS["ink"], lw=0.9, ls="-", zorder=5)
BENCHMARK = dict(color=COLORS["ink"], ls="none", marker="o", mfc="white", mec=COLORS["ink"],
                 mew=0.8, ms=4.0, zorder=6)
REFERENCE = dict(color=COLORS["grey"], lw=0.8, ls="--", zorder=1)

_FONTS_REGISTERED = False


def _register_fonts() -> None:
    global _FONTS_REGISTERED
    if _FONTS_REGISTERED:
        return
    fontdir = _res.files(__package__) / "fonts"
    for f in fontdir.iterdir():
        if f.name.endswith(".ttf"):
            _fm.fontManager.addfont(str(f))
    _FONTS_REGISTERED = True


def _style_path(name: str) -> str:
    return str(_res.files(__package__) / "styles" / f"{name}.mplstyle")


LINES: list[str] = list(COLORS.values())[:7]      # line colours of the active palette, in order
ACCENT: list[str] = [COLORS["vermillion"]]        # one colour for highlights, not in the line cycle


def use(variant: str = "paper", palette=None, dark: bool = False) -> None:
    """Activate the course style.

    variant : 'paper' (default) or 'slides'
    palette : a registered name ('northern_lights'), the path of a .toml file, or a Palette.
              None keeps the neutral Okabe–Ito colours with viridis and RdBu_r.
    dark    : light lines and text on the palette's dark background (for slides)
    """
    _register_fonts()
    styles = [_style_path("me5515")]
    if variant == "slides":
        styles.append(_style_path("me5515-slides"))
    elif variant != "paper":
        raise ValueError("variant must be 'paper' or 'slides'")
    _plt.style.use(styles)
    from matplotlib.colors import ListedColormap
    if "okabe_ito" not in _mpl.colormaps:
        _mpl.colormaps.register(ListedColormap(list(COLORS.values())[:7], name="okabe_ito"))
    from .palettes import load
    if palette is None:
        if dark:
            raise ValueError("dark=True needs a palette with dark_colors")
        lines, accent, ink, bg = list(COLORS.values())[:7], COLORS["vermillion"], "#1F2328", "#FFFFFF"
        colormaps.DEFAULTS.update(sequential="viridis", diverging="RdBu_r")
    else:
        p = load(palette)
        if dark and not p.dark_colors:
            raise ValueError(f"palette '{p.name}' has no dark_colors")
        lines, accent = list(p.dark_colors if dark else p.colors), p.accent or p.colors[0]
        ink = p.dark_ink if dark else p.ink
        bg = p.dark_background if dark else (p.light_background if variant == "slides" else "#FFFFFF")
        for cmap, fam, own in zip(p.maps(), ("sequential", "diverging"), (p.sequential, p.diverging)):
            if own:
                for c in (cmap, cmap.reversed()):
                    if c.name in _mpl.colormaps:
                        _mpl.colormaps.unregister(c.name)
                    _mpl.colormaps.register(c)
                colormaps.register_family(cmap.name, fam)
            colormaps.DEFAULTS[fam] = cmap.name
    rc = _mpl.rcParams
    rc["axes.prop_cycle"] = _mpl.cycler(color=lines)
    rc["image.cmap"] = colormaps.DEFAULTS["sequential"]
    for k in ("text.color", "axes.labelcolor", "xtick.labelcolor", "ytick.labelcolor"):
        rc[k] = ink
    if palette is not None:
        for k in ("axes.edgecolor", "xtick.color", "ytick.color"):
            rc[k] = ink
        for k in ("figure.facecolor", "axes.facecolor", "savefig.facecolor"):
            rc[k] = bg
    if dark:
        rc["grid.color"] = "#FFFFFF24"
    # updated in place, so `mp.LINES[0]` and `**mp.EXACT` always follow the active palette
    LINES[:], ACCENT[:] = lines, [accent]
    COLORS["ink"], COLORS["grey"] = ink, "#A9B4BE" if dark else "#8C959F"
    EXACT["color"] = ink
    BENCHMARK.update(color=ink, mec=ink, mfc=bg)
    REFERENCE["color"] = COLORS["grey"]


def figure(size: str | tuple = "full", nrows: int = 1, ncols: int = 1, **kw):
    """plt.subplots with a standard size: 'full', 'half', 'third', 'column', 'square', 'slide', 'wide'.

    A tuple (w, h) in inches is accepted but the audit will warn if w is non-standard.
    """
    figsize = SIZES[size] if isinstance(size, str) else size
    fig, ax = _plt.subplots(nrows, ncols, figsize=figsize, **kw)
    fig._me5515_size = size if isinstance(size, str) else None
    return fig, ax
