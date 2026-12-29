# ME 5515 Codespace / dev container image
# Python 3.12 (Debian bookworm) + gfortran (f2py) + ffmpeg (MP4 animations)
FROM mcr.microsoft.com/devcontainers/python:3-3.12-bookworm

# The Yarn package source of some base images has an expired key, which makes apt-get update fail.
RUN rm -f /etc/apt/sources.list.d/yarn.list \
 && apt-get update \
 && export DEBIAN_FRONTEND=noninteractive \
 && apt-get install -y --no-install-recommends gfortran ffmpeg \
 && apt-get clean && rm -rf /var/lib/apt/lists/*
