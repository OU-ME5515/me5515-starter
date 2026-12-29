#!/usr/bin/env bash
# Compile the Fortran kernels in src/mycfd/fortran into importable Python modules (f2py + meson).
set -euo pipefail
cd "$(dirname "$0")/../src/mycfd"
for f in fortran/*.f90; do
  name="_$(basename "${f%.f90}")"
  python -m numpy.f2py -c "$f" -m "$name" --quiet > /dev/null
  echo "built mycfd.$name"
done
