#!/usr/bin/env bash
# Runs once when the Codespace / dev container is created. Same steps work on any Linux/WSL machine.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"           # where pip puts meson when it installs for the user
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e tools/me5515plot      # course figure style
python -m pip install -e .                     # your own package (src/mycfd)
bash scripts/build_fortran.sh || echo "The Fortran example was not built. It is optional: its test is skipped."
bash scripts/build_cpp.sh || echo "The C++ example was not built. It is optional: its test is skipped."
python -m pytest -q || echo "Tests fail until you write the forward Euler step in src/mycfd/hello.py (Activity 1)."
echo
echo "ME 5515 environment ready.  Try:  python scripts/run_hello.py && python scripts/make_figures.py"
