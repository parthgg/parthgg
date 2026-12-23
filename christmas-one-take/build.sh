#!/bin/bash
set -e; cd "$(dirname "$0")"; mkdir -p bin work
OL=$(python3 -c "import importlib.util,os;print(os.path.dirname(importlib.util.find_spec('oidn').origin))")/lib.linux.x64
ln -sf libOpenImageDenoise.so.1.4.3 $OL/libOpenImageDenoise.so.1
g++ -std=c++17 -O3 -march=native -ffast-math -fno-finite-math-only -fopenmp -w -o bin/render src/render.cpp -lembree4 $OL/libOpenImageDenoise.so.1.4.3 -Wl,-rpath,$OL -ltbb
g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp -w -o bin/fire src/fire.cpp
