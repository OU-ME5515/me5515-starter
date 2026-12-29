#!/usr/bin/env bash
# Compile the C++ kernels in src/mycfd/cpp into shared libraries that Python loads with ctypes.
set -euo pipefail
cd "$(dirname "$0")/../src/mycfd"
CXX="${CXX:-$(command -v g++ || command -v clang++ || true)}"
[ -n "$CXX" ] || { echo "No C++ compiler found. Install one: conda install -c conda-forge cxx-compiler"; exit 1; }
for f in cpp/*.cpp; do
  name="_$(basename "${f%.cpp}")"
  "$CXX" -O2 -std=c++17 -shared -fPIC "$f" -o "$name.so"
  echo "built mycfd/$name.so"
done
