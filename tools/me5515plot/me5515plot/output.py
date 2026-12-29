"""Standard outputs: figures (PDF + PNG), animations (MP4 + optional GIF), and the figure audit."""
from __future__ import annotations

import datetime as _dt
import inspect
import shutil
import subprocess
import warnings
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable

from .colormaps import check_cmap

FIGDIR = Path("figures")
STANDARD_WIDTHS = {6.5, 3.15, 2.05, 3.4, 6.4}


# ---------------------------------------------------------------------------------- utils
def _git_stamp() -> str:
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                           text=True, timeout=5).stdout.strip()
        # "-dirty" means that code is not committed; regenerated figures and reports do not count
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no", "--", ":(top)",
                                ":(top,exclude)figures", ":(top,exclude)report"],
                               capture_output=True, text=True, timeout=5).stdout.strip()
        return f"{h}{'-dirty' if dirty else ''}" if h else "no-git"
    except Exception:
        return "no-git"


def _caller_script() -> str:
    for frame in inspect.stack()[2:]:
        fn = frame.filename
        if "me5515plot" not in fn:
            return Path(fn).name
    return "?"


# ---------------------------------------------------------------------------------- audit
def _has_units(label: str) -> bool:
    return any(t in label for t in ("[", "/", "(-)", "%"))


def audit(fig, strict: bool = False) -> list[str]:
    """Check a figure against the automatable parts of the ME 5515 figure checklist.

    Returns the list of issues (and warns). strict=True raises instead.
    Checked: axis labels present and with units, colour fields have a labelled colorbar,
    colormaps acceptable, legend present when several labelled lines share an axis,
    standard figure width.
    Not checkable by code (you still own these): caption states case + grid, log–log for
    convergence, physically sensible ranges.
    """
    from matplotlib.contour import ContourSet
    issues = []
    w = round(float(fig.get_size_inches()[0]), 2)
    if w not in STANDARD_WIDTHS:
        issues.append(f"figure width {w} in is non-standard; use me5515plot.figure('full'|'half'|...)")
    for k, ax in enumerate(fig.axes):
        cb = getattr(ax, "_colorbar", None)
        if cb is not None:                          # this axes IS a colorbar
            if not (ax.get_ylabel() or ax.get_xlabel()):
                issues.append(f"colorbar on axes {k}: missing label (quantity + units)")
            continue
        if not ax.axison:
            continue
        for which, lab in (("x", ax.get_xlabel()), ("y", ax.get_ylabel())):
            if not lab:
                issues.append(f"axes {k}: missing {which}-label")
            elif not _has_units(lab):
                issues.append(f"axes {k}: {which}-label '{lab}' has no units "
                              "(use [unit], or write it as a ratio, e.g. $x/L$)")
        lines = [l for l in ax.get_lines() if not l.get_label().startswith("_")]
        if len(lines) >= 2 and ax.get_legend() is None and not fig.legends:
            issues.append(f"axes {k}: {len(lines)} labelled lines but no legend")
        for m in list(ax.collections) + list(ax.images):
            if not isinstance(m, ScalarMappable) or m.get_array() is None:
                continue
            if isinstance(m, ContourSet) and not m.filled:
                continue                             # contour-line overlays
            with warnings.catch_warnings(record=True) as rec:
                warnings.simplefilter("always")
                check_cmap(m.get_cmap(), expected=getattr(m, "_me5515_kind", None))
            issues += [f"axes {k}: {r.message}" for r in rec]
            if getattr(m, "colorbar", None) is None:
                issues.append(f"axes {k}: colour field without a colorbar")
    issues = list(dict.fromkeys(issues))
    if issues:
        msg = "[ME5515 figure audit]\n  - " + "\n  - ".join(issues)
        if strict:
            raise ValueError(msg)
        warnings.warn(msg, stacklevel=3)
    return issues


# ----------------------------------------------------------------------------------- save
def save(fig, name: str, formats=("pdf", "png"), figdir: str | Path = FIGDIR,
         check: bool = True, close: bool = False, **kw) -> list[Path]:
    """Save `fig` as figures/<name>.pdf (vector; rasterised fields at 600 dpi) and .png (300 dpi).

    The git commit and the generating script are written into the file metadata, so every
    figure in a report can be traced back to the code that made it.
    """
    if check:
        audit(fig)
    figdir = Path(figdir)
    figdir.mkdir(parents=True, exist_ok=True)
    stamp = _git_stamp()
    script = _caller_script()
    when = _dt.datetime.now().isoformat(timespec="seconds")
    out = []
    for fmt in formats:
        path = figdir / f"{name}.{fmt}"
        if fmt == "pdf":
            meta = {"Title": name, "Creator": f"me5515plot / {script}",
                    "Subject": f"git {stamp}", "Keywords": f"ME5515 {stamp} {when}"}
            fig.savefig(path, format="pdf", metadata=meta, **kw)
        elif fmt == "png":
            meta = {"Title": name, "Software": f"me5515plot / {script}",
                    "Comment": f"git {stamp} {when}"}
            fig.savefig(path, format="png", dpi=kw.pop("dpi", 300), metadata=meta, **kw)
        elif fmt == "svg":
            fig.savefig(path, format="svg", metadata={"Title": name,
                        "Description": f"git {stamp} / {script}"}, **kw)
        else:
            raise ValueError("formats: pdf, png, svg (no jpg for plots)")
        out.append(path)
    if close:
        plt.close(fig)
    return out


# ------------------------------------------------------------------------------ animation
def _ffmpeg() -> str | None:
    exe = mpl.rcParams.get("animation.ffmpeg_path", "ffmpeg")
    if shutil.which(exe):
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return None


def save_animation(anim, name: str, fps: int = 30, gif: bool = False, gif_fps: int = 12,
                   gif_width_px: int = 800, figdir: str | Path = FIGDIR, dpi: int = 200) -> list[Path]:
    """Save a matplotlib Animation as figures/<name>.mp4 (H.264, yuv420p: plays everywhere).

    gif=True also writes a lighter GIF for the README gallery (≤ 800 px wide, ~12 fps).
    Keep animations ≤ ~20 s and ≤ ~20 MB.
    """
    figdir = Path(figdir)
    figdir.mkdir(parents=True, exist_ok=True)
    out = []
    exe = _ffmpeg()
    if exe is None:
        raise RuntimeError("ffmpeg not found. Install it with `conda install -c conda-forge ffmpeg` "
                           "or `pip install imageio-ffmpeg`.")
    mpl.rcParams["animation.ffmpeg_path"] = exe
    from matplotlib.animation import FFMpegWriter, PillowWriter
    fig = anim._fig
    w, h = fig.get_size_inches() * dpi
    if int(w) % 2 or int(h) % 2:   # H.264 needs even pixel dimensions
        dpi = dpi + 1
    writer = FFMpegWriter(fps=fps, codec="h264", bitrate=-1,
                          # convert to and label as BT.709 (HD): unlabelled files make players shift the colours
                          extra_args=["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709",
                                      "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                                      "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow"],
                          metadata={"title": name, "comment": f"git {_git_stamp()}"})
    p = figdir / f"{name}.mp4"
    anim.save(p, writer=writer, dpi=dpi)
    out.append(p)
    if gif:
        gdpi = gif_width_px / fig.get_size_inches()[0]
        g = figdir / f"{name}.gif"
        anim.save(g, writer=PillowWriter(fps=gif_fps), dpi=gdpi)
        out.append(g)
    return out
