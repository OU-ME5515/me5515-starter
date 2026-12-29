"""Colormap policy for ME 5515.

Students choose their own colormap, but it must come from the *acceptable* lists below.
`check_cmap` is called automatically by `me5515plot.field` and by the audit in
`me5515plot.save`, so a banned map produces a warning before the figure goes in a report.

Why:
  * Rainbow-type maps (jet, rainbow, hsv, turbo, nipy_spectral, ...) are not perceptually
    uniform. Their lightness goes up and down, which creates false features (bands that look
    like shocks or boundary layers) and hides real ones. They also fail for colour-blind
    readers and in greyscale print.
  * Perceptually uniform maps change lightness steadily, so equal steps in data look like
    equal steps in colour.

Rule of thumb (which family to use):
  sequential  — a quantity with a natural minimum (|u|, T, k, ε, a positive error magnitude)
  diverging   — a signed quantity with a meaningful zero (vorticity ω, v, p − p_ref, signed error)
                -> centre it at zero (`me5515plot.field(..., kind="diverging")` does this)
  cyclic      — angles and phases (flow direction, Fourier phase)
  qualitative — categories only (labels, zones, partitions), never continuous data
"""
from __future__ import annotations

import warnings

# --- acceptable (perceptually uniform or close to it, and CVD-friendly) ---------------------
SEQUENTIAL = {
    # matplotlib built-ins
    "viridis", "cividis", "magma", "inferno", "plasma", "Greys", "gray", "binary",
    # cmocean (pip install cmocean) — registered as "cmo.<name>"
    "cmo.thermal", "cmo.haline", "cmo.dense", "cmo.deep", "cmo.amp", "cmo.tempo",
    "cmo.speed", "cmo.ice", "cmo.matter", "cmo.turbid", "cmo.algae", "cmo.gray",
    # Crameri scientific colour maps (pip install cmcrameri) — "cmc.<name>"
    "cmc.batlow", "cmc.batlowW", "cmc.batlowK", "cmc.lajolla", "cmc.lapaz", "cmc.davos",
    "cmc.oslo", "cmc.devon", "cmc.imola", "cmc.hawaii", "cmc.nuuk", "cmc.tokyo",
    "cmc.acton", "cmc.bamako", "cmc.bilbao", "cmc.turku", "cmc.grayC",
    # cmasher (pip install cmasher) — "cmr.<name>"
    "cmr.rainforest", "cmr.ember", "cmr.arctic", "cmr.ocean", "cmr.amber", "cmr.lavender",
}
DIVERGING = {
    "RdBu", "RdBu_r", "coolwarm", "PuOr", "PuOr_r", "BrBG", "BrBG_r", "PRGn", "PRGn_r",
    "bwr",  # acceptable but harsh; RdBu_r is preferred
    "cmo.balance", "cmo.curl", "cmo.delta", "cmo.diff", "cmo.tarn",
    "cmc.vik", "cmc.roma", "cmc.berlin", "cmc.broc", "cmc.cork", "cmc.lisbon", "cmc.bam",
    "cmc.vanimo", "cmc.managua", "cmr.iceburn", "cmr.redshift", "cmr.fusion", "cmr.waterlily",
}
CYCLIC = {"twilight", "twilight_shifted", "cmo.phase", "cmc.romaO", "cmc.vikO",
          "cmc.corkO", "cmc.bamO", "cmc.brocO"}
QUALITATIVE = {"okabe_ito", "tab10", "Set2", "Dark2"}   # categories only

# --- not acceptable in ME 5515 figures -----------------------------------------------------
BANNED = {
    "jet", "rainbow", "gist_rainbow", "hsv", "turbo", "nipy_spectral", "gist_ncar",
    "gist_stern", "gist_earth", "gist_heat", "flag", "prism", "Spectral", "Spectral_r",
    "terrain", "ocean", "brg", "gnuplot", "gnuplot2", "CMRmap", "cubehelix", "afmhot",
    "Paired", "Accent", "Set1", "Set3", "Pastel1", "Pastel2",
}

_FAMILY_OF = {**{n: "sequential" for n in SEQUENTIAL}, **{n: "diverging" for n in DIVERGING},
              **{n: "cyclic" for n in CYCLIC}, **{n: "qualitative" for n in QUALITATIVE}}


def register_family(name: str, fam: str) -> None:
    """Add a colormap (e.g., one built from a student's palette) to the acceptable list."""
    _FAMILY_OF[name] = fam


def _base(name: str) -> str:
    return name[:-2] if name.endswith("_r") and name not in _FAMILY_OF and name not in BANNED else name


def family(name: str) -> str | None:
    """Return 'sequential' | 'diverging' | 'cyclic' | 'qualitative' | 'banned' | None (unknown)."""
    if name in BANNED or _base(name) in BANNED:
        return "banned"
    return _FAMILY_OF.get(name) or _FAMILY_OF.get(_base(name))


def check_cmap(cmap, expected: str | None = None, stacklevel: int = 2) -> str | None:
    """Warn if `cmap` (name or Colormap) is banned, unknown, or the wrong family.

    expected : 'sequential' | 'diverging' | 'cyclic', optional
    """
    name = cmap if isinstance(cmap, str) else getattr(cmap, "name", str(cmap))
    fam = family(name)
    if fam == "banned":
        warnings.warn(f"[ME5515] colormap '{name}' is not acceptable (not perceptually uniform). "
                      "Use e.g. 'viridis'/'cividis' (sequential) or 'RdBu_r'/'cmo.balance' "
                      "(diverging). See me5515plot.colormaps.", stacklevel=stacklevel)
    elif fam is None:
        warnings.warn(f"[ME5515] colormap '{name}' is not on the ME 5515 list. Check it is "
                      "perceptually uniform and justify it in the caption, or pick a listed map.",
                      stacklevel=stacklevel)
    elif expected and fam != expected and fam != "qualitative":
        warnings.warn(f"[ME5515] colormap '{name}' is {fam}, but this field was declared "
                      f"{expected}.", stacklevel=stacklevel)
    elif fam == "qualitative" and expected:
        warnings.warn(f"[ME5515] '{name}' is qualitative; never use it for continuous fields.",
                      stacklevel=stacklevel)
    return fam


DEFAULTS = {"sequential": "viridis", "diverging": "RdBu_r", "cyclic": "twilight"}
