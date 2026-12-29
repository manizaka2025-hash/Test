#!/bin/bash
# usage: OIDN=/path/to/oidn ./build.sh   (needs libembree-dev)
g++ -O3 -march=native -ffast-math -std=c++20 -w render.cpp -o "${BW_WORK:-work}/render" -I"$OIDN/include" -L"$OIDN/lib" -Wl,-rpath,"$OIDN/lib" -lembree4 -lOpenImageDenoise -lpthread
