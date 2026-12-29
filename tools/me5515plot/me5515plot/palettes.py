"""Personal colour palettes, and the test every ME 5515 palette must pass.

    mp.use(palette="northern_lights")            # the instructor's palette
    mp.use(palette="palette.toml")               # yours (colors and a name are enough; see below)
    mp.use("slides", palette="palette.toml", dark=True)

    python -m me5515plot palette.toml             # optional: test it and draw palette_preview.pdf/.png

Smallest palette.toml:
    name = "My palette"
    colors = ["#RRGGBB", "#RRGGBB", "#RRGGBB", "#RRGGBB"]
Every other entry of `Palette` below can be added the same way.

A palette has 4 to 6 line colours for light backgrounds, optionally the same number for dark
backgrounds, an accent, and two colormaps built from chosen hues (otherwise viridis and RdBu_r):
    <name>       sequential (lightness rises evenly from dark to light)
    <name>_div   diverging  (symmetric about a near-white centre)

The tests (distances are Euclidean in OKLab x 100):
    contrast with the background          >= 3:1  (WCAG 2.1, success criterion 1.4.11)
    any two colours, full colour vision   >= 15
    any two colours, protanopia and deuteranopia (Machado et al. 2009)   >= 8
    any two colours, tritanopia           >= 6
    not close to black or grey            lightness >= 0.40 (light backgrounds), chroma >= 0.08
    the two ends of the diverging map     >= 8 for every type of colour blindness
Grayscale separation below 3 gives a warning: add markers or direct labels.
"""
from __future__ import annotations

import itertools
import re
import sys
from dataclasses import dataclass, field as _f
from pathlib import Path

import numpy as np

# ------------------------------------------------------------------------- colour science
_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])
_M1I, _M2I = np.linalg.inv(_M1), np.linalg.inv(_M2)
_LUM = np.array([0.2126, 0.7152, 0.0722])
CVD = {"protanopia": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
       "deuteranopia": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
       "tritanopia": np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]])}


def _lin(hexes):
    """Hex string(s) -> linear RGB."""
    one = isinstance(hexes, str)
    c = np.array([[int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in ([hexes] if one else hexes)])
    out = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return out[0] if one else out


def _srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.clip(np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.maximum(lin, 1e-12) ** (1 / 2.4) - 0.055), 0, 1)


def _lab(lin):
    return np.cbrt(np.asarray(lin) @ _M1.T) @ _M2.T


def simulate(lin, kind):
    return np.clip(np.asarray(lin) @ CVD[kind].T, 0, 1)


def contrast(a, b):
    """WCAG contrast ratio of two hex colours."""
    hi, lo = sorted((float(_lin(a) @ _LUM), float(_lin(b) @ _LUM)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _hue(h):
    """Hue angle in degrees, from a number or a hex colour."""
    if isinstance(h, (int, float)):
        return float(h) % 360
    _, a, b = _lab(_lin(h))
    return float(np.degrees(np.arctan2(b, a)) % 360)


def _lch(L, C, hue):
    t = np.radians(hue)
    return ((np.array([L, C * np.cos(t), C * np.sin(t)]) @ _M2I.T) ** 3) @ _M1I.T      # linear RGB


def _max_chroma(L, hue):
    """Largest chroma that a screen can show at this lightness and hue."""
    lo, hi = 0.0, 0.4
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        c = _lch(L, mid, hue)
        lo, hi = (lo, mid) if (c.min() < 0 or c.max() > 1) else (mid, hi)
    return lo


def _ramp(L, hue, profiles, chroma):
    """sRGB colours along a path of lightness and hue.

    The chroma is one smooth curve, scaled to stay inside what a screen can show. Clipping it
    instead would leave corners, which are visible as false edges in a field. `profiles` are
    candidate shapes; the one that gives the most colourful map is used."""
    limit = 0.98 * np.array([_max_chroma(a, b) for a, b in zip(L, hue)])
    scaled = [min(chroma / f.max(), (limit / np.maximum(f, 1e-9)).min()) * f for f in profiles]
    best = max(scaled, key=np.mean)
    return np.array([_srgb(_lch(a, c, h)) for a, c, h in zip(L, best, hue)])


def sequential_map(dark_hue, light_hue, name, n=256, chroma=0.17):
    """Colormap whose lightness rises linearly, from a dark colour to a light one."""
    from matplotlib.colors import ListedColormap
    h0, h1 = _hue(dark_hue), _hue(light_hue)
    dh, t = (h1 - h0 + 180) % 360 - 180, np.linspace(0, 1, n)
    u = 0.06 + 0.88 * t
    shapes = [u ** a * (1 - u) ** b for a in np.arange(0.2, 1.7, 0.1) for b in np.arange(0.2, 1.7, 0.1)]
    return ListedColormap(_ramp(0.20 + 0.755 * t, h0 + dh * t, shapes, chroma), name=name)


def diverging_map(negative_hue, positive_hue, name, n=257, chroma=0.19):
    """Colormap symmetric in lightness about a near-white centre."""
    from matplotlib.colors import ListedColormap
    a = np.linspace(0, 1, n // 2 + 1)
    shapes = [a ** q * (1 - r * a) for q in np.arange(0.8, 1.31, 0.1) for r in np.arange(0, 0.75, 0.05)]
    neg, pos = (_ramp(0.97 - 0.61 * a, np.full(a.size, _hue(h)), shapes, chroma) for h in (negative_hue, positive_hue))
    return ListedColormap(np.vstack([neg[:0:-1], pos]), name=name)


def map_steps(cmap, n=129):
    """Perceptual distance between consecutive colours; a good map has no sudden jumps."""
    lab = _lab(_lin([_to_hex(cmap(x)) for x in np.linspace(0, 1, n)]))
    return 100 * np.linalg.norm(np.diff(lab, axis=0), axis=1)


# ------------------------------------------------------------------------------- palettes
@dataclass
class Palette:
    name: str
    colors: list                             # lines on light backgrounds, in order of use
    dark_colors: list = _f(default_factory=list)
    names: list = _f(default_factory=list)
    accent: str = ""                         # highlights and annotations; never in the line cycle
    light_background: str = "#FFFFFF"        # slides only; reports are always white
    dark_background: str = "#16181D"
    ink: str = "#1F2328"                     # text and exact/benchmark data on light backgrounds
    dark_ink: str = "#F2F4F7"                # the same on dark backgrounds
    sequential: list = _f(default_factory=list)      # [dark end, light end]: hex colours or hue angles
    diverging: list = _f(default_factory=list)       # [negative end, positive end]

    @property
    def key(self):
        return re.sub(r"\W+", "_", self.name.strip().lower()).strip("_")

    def maps(self):
        """(sequential, diverging) colormaps; viridis and RdBu_r where the palette defines none."""
        from matplotlib import colormaps as cm
        return (sequential_map(*self.sequential, name=self.key) if self.sequential else cm["viridis"],
                diverging_map(*self.diverging, name=f"{self.key}_div") if self.diverging else cm["RdBu_r"])


REGISTRY = {
    "northern_lights": Palette(           # the instructor's palette: please pick a different one
        name="Northern Lights",
        colors=["#007137", "#6D06BF", "#C28100", "#DE1D8E", "#008ACB"],
        dark_colors=["#02F6AC", "#926DF9", "#FEC201", "#F15AA7", "#24BCFF"],
        names=["Emerald", "Violet", "Gold", "Orchid", "Lagoon"],
        accent="#D95C00",                 # Tangerine: on light backgrounds never next to Gold (see `check`)
        light_background="#FFFFFF", dark_background="#0F2230", ink="#12242F", dark_ink="#F4F1F6",
        sequential=[275, 130], diverging=[300, 160]),
}


def load(source) -> Palette:
    """Palette from a registered name, a .toml file, or a Palette."""
    if isinstance(source, Palette):
        return source
    if str(source) in REGISTRY:
        return REGISTRY[str(source)]
    path = Path(source)
    if not path.exists():
        raise ValueError(f"palette '{source}' is neither a registered name {sorted(REGISTRY)} nor a file")
    import tomllib
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    unknown = set(data) - set(Palette.__dataclass_fields__)
    if unknown:
        raise ValueError(f"{path}: unknown entries {sorted(unknown)}")
    p = Palette(**data)
    fields = [*p.colors, *p.dark_colors, p.light_background, p.dark_background, p.ink, p.dark_ink, *([p.accent] if p.accent else []),
              *[c for c in (*p.sequential, *p.diverging) if isinstance(c, str)]]
    bad = [c for c in fields if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(c))]
    if bad:
        raise ValueError(f"{path}: not six-digit hex colours: {bad}")
    if p.key in REGISTRY or p.key == "okabe_ito":
        raise ValueError(f"{path}: the name '{p.name}' is taken; give your palette its own name")
    return p


def _closest(hexes, kind=None):
    lab = _lab(simulate(_lin(hexes), kind) if kind else _lin(hexes))
    return min((100 * float(np.linalg.norm(lab[i] - lab[j])), hexes[i], hexes[j]) for i, j in itertools.combinations(range(len(hexes)), 2))


def check(palette, verbose=True) -> bool:
    """Run the tests. Returns True if nothing fails (warnings are allowed)."""
    p = load(palette)
    rows = []

    def add(ok, what, detail, warn=False):
        rows.append(("PASS" if ok else "WARN" if warn else "FAIL", what, detail))

    add(4 <= len(p.colors) <= 6, "number of colours", f"{len(p.colors)} (needs 4 to 6)")
    if p.dark_colors:
        add(len(p.dark_colors) == len(p.colors), "dark set", f"{len(p.dark_colors)} colours for {len(p.colors)} light ones")
    for label, cols, bgs in (("light", p.colors, ["#FFFFFF", p.light_background]), ("dark", p.dark_colors, [p.dark_background])):
        if len(cols) < 2:
            continue
        c, worst, bg = min((contrast(x, b), x, b) for x in cols for b in bgs)
        add(c >= 3, f"{label}: contrast", f"lowest {c:.2f}:1, {worst} on {bg} (needs 3:1)")
        d, a, b = _closest(cols)
        add(d >= 15, f"{label}: full colour vision", f"closest {a} and {b}: {d:.1f} (needs 15)")
        for kind, need in (("protanopia", 8), ("deuteranopia", 8), ("tritanopia", 6)):
            d, a, b = _closest(cols, kind)
            add(d >= need, f"{label}: {kind}", f"closest {a} and {b}: {d:.1f} (needs {need})")
        lab = _lab(_lin(cols))
        chroma = np.hypot(lab[:, 1], lab[:, 2])
        add(chroma.min() >= 0.08, f"{label}: not grey", f"lowest chroma {chroma.min():.2f}, {cols[int(chroma.argmin())]} (needs 0.08)")
        if label == "light":
            add(lab[:, 0].min() >= 0.40, "light: not near black", f"darkest {cols[int(lab[:, 0].argmin())]}, lightness {lab[:, 0].min():.2f} (needs 0.40; near-black is for exact data)")
        gap = 100 * np.diff(np.sort(np.cbrt(_lin(cols) @ _LUM))).min()
        add(gap >= 3, f"{label}: grayscale", f"smallest step {gap:.1f} (3 recommended; otherwise rely on markers or labels)", warn=True)
    seq, div = p.maps()
    if p.sequential:
        L = _lab(_lin([_to_hex(seq(x)) for x in np.linspace(0, 1, 33)]))[:, 0]
        add(bool((np.diff(L) > 0).all()), f"colormap {seq.name}", "lightness rises from end to end")
    if p.diverging:
        d, kind = min((_closest([_to_hex(div(0.06)), _to_hex(div(0.94))], k)[0], k) for k in CVD)
        add(d >= 8, f"colormap {div.name}", f"ends differ by {d:.1f} with {kind} (needs 8)")
    if p.accent:
        for cols, bg, label in ((p.colors, "#FFFFFF", "light"), (p.dark_colors, p.dark_background, "dark")):
            if cols:
                c = contrast(p.accent, bg)
                add(c >= 3, f"accent on {label}", f"contrast {c:.2f}:1 (needs 3:1)")
                near = [x for x in cols if min(_closest([p.accent, x])[0] / 15, *(_closest([p.accent, x], k)[0] / n for k, n in (("protanopia", 8), ("deuteranopia", 8), ("tritanopia", 6)))) < 1]
                add(not near, f"accent on {label}: neighbours", "can be a sixth line" if not near else f"don't use it in the same plot as {', '.join(near)}", warn=True)
    ok = all(r[0] != "FAIL" for r in rows)
    if verbose:
        print(f"\n{p.name}")
        for r in rows:
            print(f"  [{r[0]}] {r[1]:30s} {r[2]}")
        print("  ->", "palette accepted" if ok else "fix the lines marked FAIL", "\n")
    return ok


def _to_hex(rgba):
    from matplotlib.colors import to_hex
    return to_hex(rgba).upper()


# -------------------------------------------------------------------------------- preview
def preview(palette, out="palette_preview"):
    """One-page picture of a palette: swatches, lines on light and dark, maps, colour-blind views."""
    import matplotlib as mpl
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    import me5515plot as mp
    p = load(palette)
    seq, div = p.maps()
    before = mpl.rcParams.copy()
    mp.use(palette=p)
    n = len(p.colors)
    fig = plt.figure(figsize=(6.5, 5.6))
    gs = fig.add_gridspec(4, 2, height_ratios=[1.0, 1.7, 1.7, 0.75])
    ax = fig.add_subplot(gs[0, :]); ax.axis("off")
    sets = [(p.colors, p.ink)] + ([(p.dark_colors, p.dark_ink)] if p.dark_colors else [])
    ax.set(xlim=(0, n + 1), ylim=(0, len(sets)))
    for r, (cols, ink) in enumerate(sets):
        y = len(sets) - 1 - r
        if r:
            ax.add_patch(Rectangle((0, y), n + 1, 1, color=p.dark_background, lw=0))
        for i, c in enumerate(cols + ([p.accent] if p.accent else [])):
            ax.add_patch(Rectangle((i + 0.06, y + 0.42), 0.88, 0.46, color=c, lw=0))
            lab = p.names[i] + " " if i < len(p.names) else ("accent " if i == len(cols) else "")
            ax.text(i + 0.5, y + 0.2, lab + c, ha="center", va="center", fontsize=6.3, color=ink)
    ax.set_title(p.name, fontsize=13)
    x = np.linspace(0, 1, 200)
    for k, (cols, bg, ink) in enumerate(((p.colors, "#FFFFFF", p.ink), (p.dark_colors, p.dark_background, p.dark_ink))):
        if not cols:
            continue
        ax = fig.add_subplot(gs[1, k]); ax.set_facecolor(bg); ax.grid(False)
        for i, c in enumerate(cols):
            ax.plot(x, np.exp(-(i + 1) * x) * np.cos(2 * np.pi * x * (1 + 0.15 * i)), color=c, lw=1.6)
        ax.set(xticks=[], yticks=[], xlabel="lines on light" if k == 0 else "lines on dark")
    X, Y = np.meshgrid(np.linspace(0, 2 * np.pi, 161), np.linspace(0, np.pi, 81))
    for k, (q, cm, t) in enumerate(((np.hypot(np.sin(X) * np.cos(Y), np.cos(X) * np.sin(Y)), seq, seq.name), (np.sin(X) * np.sin(Y), div, div.name))):
        ax = fig.add_subplot(gs[2, k]); m = ax.pcolormesh(X, Y, q, cmap=cm, shading="gouraud", rasterized=True)
        ax.set(xticks=[], yticks=[], xlabel=f'cmap="{t}"'); fig.colorbar(m, ax=ax, pad=0.02, aspect=14)
    ax = fig.add_subplot(gs[3, :]); ax.axis("off"); ax.set(xlim=(-1.2, n), ylim=(0, 5))
    lin = _lin(p.colors)
    for r, (t, l) in enumerate([("full colour vision", lin)] + [(k, simulate(lin, k)) for k in CVD] + [("grayscale", np.repeat((lin @ _LUM)[:, None], 3, 1))]):
        ax.text(-1.18, 4.5 - r, t, va="center", fontsize=6.5)
        for i in range(n):
            ax.add_patch(Rectangle((i, 4 - r + 0.06), 0.97, 0.88, color=_srgb(l[i]), lw=0))
    paths = [f"{out}.pdf", f"{out}.png"]
    fig.savefig(paths[0]); fig.savefig(paths[1], dpi=200)
    plt.close(fig)
    mpl.rcParams.update(before)
    return paths


def _main(argv):
    if not argv:
        print("usage: python -m me5515plot palette.toml | " + " | ".join(REGISTRY)); return 2
    ok = check(argv[0])
    print("preview:", *preview(argv[0]))
    return 0 if ok else 1
