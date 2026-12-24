#!/bin/bash
# Render every chunk on all cores (resumable), then assemble.  build.sh WORKDIR PYTHON
H=$(cd "$(dirname "$0")"; pwd); W=$1; P=$2; mkdir -p $W/clips; cd $W
[ -f librender.so ] || g++ -O3 -march=native -ffast-math -shared -fPIC $H/render.cpp -o librender.so
N=$($P -c "import json;print(round(json.load(open('$H/vo.json'))['dur']*30))"); export OPENBLAS_NUM_THREADS=1
seq 0 50 $((N-1)) | xargs -P$(nproc) -I{} sh -c 'e=$(( {}+50 < '$N' ? {}+50 : '$N' )); [ -f clips/c_$(printf %05d {}).mp4 ] || '$P' '$H'/scene.py . clips clip {} $e' || exit 1
ls clips/c_?????.mp4 | sed "s/.*/file '&'/" > list.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy clean_master.mp4; echo DONE $N
