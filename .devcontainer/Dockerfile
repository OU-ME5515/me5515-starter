# ME 5515 Codespace / dev container image
# Python 3.12 (Debian bookworm) + gfortran (f2py) + ffmpeg (MP4 animations)
FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

RUN apt-get update \
 && export DEBIAN_FRONTEND=noninteractive \
 && apt-get install -y --no-install-recommends gfortran ffmpeg \
 && apt-get clean && rm -rf /var/lib/apt/lists/*
