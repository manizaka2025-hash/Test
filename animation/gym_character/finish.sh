#!/bin/sh
# finish.sh <frames dir> <out.mp4> : 24 fps, bloom + vignette + fine grain, 1080x1920
D=$1; O=$2
FX="format=gbrp,scale=1080:1920:flags=lanczos,split[a][b];[b]curves=all='0/0 0.55/0 1/0.9',gblur=sigma=26[g];[a][g]blend=all_mode=screen:all_opacity=0.55,eq=contrast=1.04:saturation=0.96,vignette=PI/5.5,unsharp=5:5:0.35,noise=alls=4:allf=t,format=yuv420p"
ffmpeg -v error -y -framerate 24 -i $D/A_%04d.png -framerate 24 -i $D/B_%04d.png -filter_complex "[0][1]concat=n=2:v=1[c];[c]$FX" -r 24 -c:v libx264 -preset slow -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart $O
