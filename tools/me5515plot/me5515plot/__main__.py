"""python -m me5515plot palette.toml   ->   test a palette and draw its preview."""
import sys

from .palettes import _main

sys.exit(_main(sys.argv[1:]))
