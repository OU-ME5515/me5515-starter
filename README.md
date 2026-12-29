# My ME 5515 CFD library

This one repository holds **all your work for the semester**. Each assignment adds to your own
CFD library in `src/mycfd/`, and by April it contains a Navier–Stokes solver you wrote yourself.

## Create your repository

1. On the page of the [starter](https://github.com/OU-ME5515/me5515-starter), choose **Use this template → Create a new repository**.
2. Name it `me5515-` followed by your last name, and select **Private**.
3. In **Settings → Collaborators**, add me, Professor Francisco Cepeda, with my GitHub account: `Francisco-Cepeda`.

GitHub runs the tests on the new repository at once. They fail, and you may get an email about it, until you write the forward Euler step in `src/mycfd/hello.py`.

## Getting started (pick one)

### A. In the browser: GitHub Codespaces (works on any computer, including a Chromebook or lab PC)
1. Optional: verify your student status at <https://education.github.com>, which raises your free
   time from 120 to 180 core-hours per month. A 2-core codespace uses 2 core-hours per hour.
2. On your repository's page: **Code → Codespaces → Create codespace on main**.
3. Wait for the first build (several minutes, only once). The setup script installs everything and runs the
   tests. You'll see `ME 5515 environment ready.`
4. Write LaTeX on [Overleaf](https://www.overleaf.com): run `bash scripts/pack_report.sh` and
   upload `report_upload.zip`.

**Save your quota:** stop the codespace when you're done (it also stops itself after 30 min idle),
and delete codespaces you no longer use. Large output belongs in `results/`, which isn't committed.

### B. On your own computer
1. Install [Miniforge](https://github.com/conda-forge/miniforge), Git and the
   [GitHub CLI](https://cli.github.com). **Windows:** use WSL (Ubuntu).
2. Run (the first three lines only once per computer):
   ```bash
   gh auth login
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   git clone https://github.com/<you>/<repo>.git && cd <repo>
   conda env create -f environment.yml && conda activate me5515
   python -m pytest -q
   ```
3. Optional: install a compiler, only if you plan to write Fortran or C++. The test of an example that you do not build is skipped.
   ```bash
   conda install -c conda-forge gfortran && bash scripts/build_fortran.sh   # Fortran
   conda install -c conda-forge cxx-compiler && bash scripts/build_cpp.sh   # C++
   ```

## Try it
The tests fail until you write the forward Euler step in `src/mycfd/hello.py` (one line).

```bash
python scripts/run_hello.py      # compute  -> results/hello.npz (+ .json with parameters and commit)
python scripts/make_figures.py   # plot     -> figures/hello_*.pdf/.png
python -m pytest -q              # verification tests (also run by GitHub on every push)
```

## Layout
```
src/mycfd/          your library (Python, plus optional kernels in fortran/ via f2py and in cpp/ via ctypes)
scripts/            run_*.py (compute) and make_figures.py (plot): keep these separate
tests/              verification tests: observed order of accuracy, MMS, conservation
results/            raw output (.npz + .json). Not committed; regenerate it from the scripts
figures/            PDF/PNG/MP4 made by me5515plot (see tools/me5515plot/GUIDELINES.md)
report/             LaTeX (me5515report class). Worked example: report/example.pdf
tools/me5515plot/   course figure style (don't edit)
.devcontainer/      Codespace setup (don't edit unless you know why)
```

## Rules of the road
- **Solvers live in `.py`, `.f90` or `.cpp` files**, not notebooks. Notebooks are for post-processing only.
- **Write the core algorithm yourself.** Library calls are fine for I/O and plotting, and as a
  reference inside tests.
- **Submit with a tag:** `git tag a1-submit && git push origin a1-submit`. A revision is a new tag:
  `a1-rev1`.
- **Every figure is made by a script**, with `mp.save`, which stamps the commit into the file.
- **Slow code?** Vectorise with NumPy first, then try `numba.njit`, or a Fortran or C++ kernel
  (`src/mycfd/fortran/hello_f.f90` and `src/mycfd/cpp/hello_cpp.cpp` show the pattern). Every assignment runs in ≤ 15 min on a
  2-core Codespace when the inner loops aren't pure Python.

## Gallery
<!-- Your showcase figure/animation from each assignment goes here (PNG/GIF from figures/). -->
| A1 | A2 | A3 | A4 | A5 |
|---|---|---|---|---|
| | | | | |
