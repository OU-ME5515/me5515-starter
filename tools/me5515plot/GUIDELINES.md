# ME 5515 figure guidelines

Your figures are part of your portfolio. Treat each one like it is going into a journal paper,
because in this course it effectively is. From **A2 onward** the figure checklist (end of this
file) is part of *Meets*.

## 1. Which tool for which plot

| What you're plotting | Tool | Why |
|---|---|---|
| 1-D profiles, convergence plots, residual histories, any x–y data | **Matplotlib + `me5515plot`** | Best-in-class 2-D, vector output, exact control. |
| 2-D fields (contours, colour maps, streamlines, vectors), 2-D grids | **Matplotlib + `me5515plot`** | Also for 2-D slices of 3-D results. Covers most figures of the course. |
| Animations of 1-D/2-D results | **Matplotlib `FuncAnimation` + `mp.save_animation`** | MP4 for quality, GIF for the README. |
| 3-D fields, iso-surfaces, slices, 3-D streamlines, large or curvilinear meshes | **Write VTK (`mp.write_vtk`) → ParaView** to explore, **PyVista** for scripted, reproducible figures | Real 3-D rendering (depth buffer, lighting), fast on millions of cells. |

**Why not Matplotlib for 3-D?** `mpl_toolkits.mplot3d` projects 3-D onto 2-D and draws
objects back-to-front (a "painter's algorithm"). It has no true depth buffer, so intersecting or
overlapping surfaces are drawn in the wrong order. It is slow beyond ~10⁴ faces, and it cannot do
iso-surfaces or volume rendering. It's acceptable for a quick `z = f(x, y)` surface on a slide,
but **never for quantitative results in a report**. A 3-D surface hides values that a 2-D
colour map with contours shows exactly.

**3-D workflow (projects):**
1. Your solver writes one VTK file per output step: `results/case_0000.vtk`, `case_0001.vtk`, …
   (use `mp.write_vtk`, or `meshio` for XML formats). ParaView opens numbered files as a time series.
2. Explore in ParaView. When the view is right, save the **state file** (`File → Save State…`,
   `.pvsm`) in `figures/` so it can be reproduced.
3. For the final figure, script it in PyVista (`pip install pyvista`):
   ```python
   import pyvista as pv
   mesh = pv.read("results/case_0100.vtk")
   pl = pv.Plotter(off_screen=True, window_size=(1950, 1080))   # 6.5 in × 300 dpi wide
   pl.add_mesh(mesh, scalars="p", cmap="viridis",
               scalar_bar_args=dict(title="p [Pa]", fmt="%.2g"))
   pl.set_background("white"); pl.camera_position = "xy"
   pl.screenshot("figures/case_pressure.png")
   ```
   The same colormap rules apply. Export PNG at ≥ 300 dpi equivalent and add the colorbar with units.

*(The PyVista snippet hasn't been tested on the course setup yet; check it on your machine.)*

## 2. Setup

```bash
pip install -e tools/me5515plot        # already installed if you followed the README of the repository
```

```python
import me5515plot as mp
mp.use()            # reports;  mp.use("slides") for presentations
```

The style bundles the **Inter** font (SIL Open Font License), so your figures look identical on
Windows, macOS and Linux. Fortran users: write your results to files (`.csv`, or raw binary +
a reader), then plot in Python with the same style.

## 3. Standard sizes

The report template's text width is **6.5 in**. Make the figure the size it will be printed,
then include it **without** `width=` or `scale=`, so 8.5-pt figure text is 8.5 pt on the page.

| `mp.figure(...)` | Size (in) | Use |
|---|---|---|
| `"full"` | 6.5 × 3.6 | one figure across the page |
| `"half"` | 3.15 × 2.5 | two side by side (`\hfill` between them) |
| `"third"` | 2.05 × 1.9 | three across |
| `"wide"` | 6.5 × 2.4 | elongated domains: shock tube, channel |
| `"column"` | 3.4 × 2.6 | one column of an AIAA/ASME two-column paper (grad) |
| `"slide"` | 6.4 × 3.6 | with `mp.use("slides")` |

You may change the **height** (e.g. `mp.figure((6.5, 2.95), 1, 2)` for two square panels), but
keep a standard **width**.

## 4. Standard output formats

| Output | Format | Notes |
|---|---|---|
| Report figures | **PDF** (vector) | `mp.save(fig, "a2_convergence")`. Colour fields are rasterised at 600 dpi inside the PDF, while text and lines stay vector. |
| README, slides, web | **PNG**, 300 dpi | written alongside the PDF by `mp.save` |
| Animations | **MP4** (H.264, yuv420p), 25–30 fps, ≤ 20 s, ≤ 20 MB | `mp.save_animation(anim, "a4_cavity", gif=True)` |
| README previews | **GIF**, ≤ 800 px wide, ~12 fps, ≤ 10 MB | from the same call (`gif=True`) |
| 3-D figures | PNG ≥ 300 dpi equivalent + ParaView `.pvsm` or PyVista script | see §1 |
| Field data for visualisation | **VTK** (`.vtk` via `mp.write_vtk`; `.vtr/.vts/.vtu` via `meshio`) | one file per time step |
| Raw results | **`.npz`** (NumPy) + a small **JSON** with the run parameters | the plotting scripts read these; never re-run the solver to replot |
| Tables | CSV → LaTeX `booktabs` + `siunitx` | |

**Not allowed:** JPG for plots (it blurs lines and text), screenshots of figures, figures copied
out of a notebook without the script that made them, and rescaled `\includegraphics`.

**Every figure has a script.** Keep the compute and plot steps separate:
`scripts/run_*.py` writes `results/`, and `scripts/make_figures.py` writes `figures/`.
`mp.save` stamps the git commit and the script name into each file's metadata, so any figure
in your report can be traced to the exact code that produced it.

## 5. Visual conventions (same across the whole class)

- **Numerical results:** coloured lines in the order of **your own palette** (`mp.use(palette="palette.toml")`, see the one-page palette guide). `mp.use()` alone gives neutral colours.
- **Highlights:** `mp.ACCENT[0]` for one point or region. It is not part of the line order.
- **Exact/analytic solution:** thin near-black line: `ax.plot(x, u_ex, **mp.EXACT)`.
- **Benchmark data** (Ghia et al., DNS, experiments): near-black open markers, no line: `**mp.BENCHMARK`.
- **Convergence plots:** log–log, markers at every grid, a reference-slope triangle, and the
  observed order in the legend. `mp.convergence(ax, h, err, label="CDS", order=2)` does all of this.
- **Labels:** quantity + units in brackets, `r"$u$ [m s$^{-1}$]"`. Write dimensionless quantities
  as ratios (`$x/L$`, `$u/U$`) or mark them `[–]`.
- **Panels:** `(a)`, `(b)` labels via `mp.label_panels(axs)`. The caption explains each panel.
- **Titles** are optional in reports (the caption carries the information) and useful on slides
  and in the README.
- **The caption** states the case, the parameters, and the grid. A reader should be able to
  re-run the figure from the caption plus your repo.

## 6. Colormaps

You may choose any colormap **from the acceptable lists**. `mp.field` and `mp.save` warn you if
you don't.

**Step 1: pick the family from the data.**

| Data | Family | Examples of acceptable maps |
|---|---|---|
| Has a natural minimum: \|u\|, T, k, ε, pressure magnitude, error magnitude | **sequential** | `viridis` (default), `cividis` (best for colour-blind readers), `magma`, `inferno`, `plasma`, `cmo.thermal`, `cmc.batlow` |
| Signed with a meaningful zero: ω, v, p − p_ref, signed error | **diverging, centred at 0** | `RdBu_r` (default), `coolwarm`, `PuOr`, `cmo.balance`, `cmc.vik` |
| Angles or phases | **cyclic** | `twilight`, `cmo.phase`, `cmc.romaO` |
| Categories (zones, partitions, labels) | **qualitative** | your palette's line colours (`mp.LINES`); never for continuous data |

**Step 2: the rules.**
- **Not acceptable:** `jet`, `rainbow`, `turbo`, `hsv`, `nipy_spectral`, `gist_rainbow`,
  `gist_ncar`, `Spectral`, `terrain`, `gnuplot*`, `CMRmap`, `cubehelix`, `prism`, `flag`, and other
  rainbow-like maps (full list: `me5515plot/colormaps.py`). Their lightness rises and falls, which
  draws bands that look like physics (false shocks, fake boundary layers) and hides real gradients.
  They also fail for colour-blind readers and in greyscale. See `ex_colormap_lightness.pdf`.
- **Diverging maps must be centred** on the meaningful zero (`mp.field(..., kind="diverging")` uses a
  `CenteredNorm`). A diverging map on strictly positive data, or an off-centre zero, is wrong.
- **Errors spanning decades:** a sequential map with `log=True` (LogNorm).
- **Filled contours:** ≤ ~15 levels. More levels look like a continuous map anyway, and fewer hide structure.
- **FV data:** cell averages are drawn as flat cells (`mp.field` does this when you pass cell-face
  coordinates). Don't smooth away the grid you computed on.
- **Self-test:** look at the figure in greyscale (or a colour-blindness simulator). If you can still
  read it, the map is fine.
- Optional packages: `pip install cmocean cmcrameri cmasher`. Their maps are on the list as
  `cmo.*`, `cmc.*` and `cmr.*`.

## 7. Animations

- Use `FuncAnimation`, then `mp.save_animation(anim, name, fps=25, gif=True)`.
- Fix the axis limits and the colour limits (`vmin`/`vmax`) for the whole animation, so the
  colours mean the same thing in every frame.
- Show the time (`t U/L = …`) in a corner.
- Keep it to ≤ 20 s. Show the physics, not every time step.
- `ffmpeg` comes with the course environment (`environment.yml`). Otherwise `pip install imageio-ffmpeg`.

## 8. The figure checklist (part of *Meets* from A2)

`mp.save()` runs `mp.audit()` and checks the items marked ✱ automatically.

- [ ] ✱ Every axis labelled, with units or as a ratio
- [ ] ✱ Legend, or a labelled colorbar, wherever needed
- [ ] ✱ Colormap from the acceptable list and of the right family
- [ ] ✱ Standard width, vector PDF, included at native size
- [ ] Caption states the case, the parameters and the grid
- [ ] Convergence plots are log–log with a reference slope
- [ ] Exact/benchmark data in near-black; numerical results in palette colours
- [ ] The figure is regenerated by a script in the repo
