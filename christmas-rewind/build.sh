#!/bin/bash
# Needs: libembree-dev libtbb-dev, and `pip install oidn` (for the OpenImageDenoise 1.4 library)
set -e; cd "$(dirname "$0")"; mkdir -p bin work
OL=$(python3 -c "import importlib.util,os;print(os.path.dirname(importlib.util.find_spec('oidn').origin))")/lib.linux.x64
ln -sf libOpenImageDenoise.so.1.4.3 $OL/libOpenImageDenoise.so.1
F="-std=c++17 -O3 -march=native -ffast-math -fno-finite-math-only -fopenmp -w"
g++ $F -o bin/sim src/sim.cpp
g++ $F -o bin/render src/render.cpp -lembree4 $OL/libOpenImageDenoise.so.1.4.3 -Wl,-rpath,$OL -ltbb
