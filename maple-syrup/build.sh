#!/bin/bash
set -e; cd "$(dirname "$0")"; mkdir -p bin
F="-O3 -march=native -ffast-math -w"
g++ $F -o bin/sim_drop src/sim_drop.cpp
g++ $F -fopenmp -o bin/sim_pour src/sim_pour.cpp
g++ -std=c++17 $F -fopenmp -o bin/render src/render.cpp
