#!/bin/bash
# mix.sh DIR : VO chain, ducked bed, -14 LUFS master
cd "$1"; ffmpeg -y -loglevel error -i vo_raw.wav -af "aresample=48000,highpass=f=65,bass=g=3:f=130,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3400:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=3.5:attack=6:release=120:makeup=3,aecho=0.9:0.5:23|41:0.07|0.05,alimiter=limit=0.89,aformat=channel_layouts=stereo" -c:a pcm_s24le vo.wav
ffmpeg -y -loglevel error -i vo.wav -i music.wav -i sfx.wav -filter_complex "[0]asplit[v][k];[1]volume=0.75[m];[2]volume=0.8[f];[m][f]amix=2:normalize=0[b];[b][k]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=380[d];[v][d]amix=2:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000" -c:a pcm_s24le mix.wav
ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|LRA:|Peak:"
