#!/usr/bin/env bash
# junta: quadros do Remotion + cartões de meme por cima nas pausas + legendas (alpha) + mix -14 LUFS
set -euo pipefail
cd "$(dirname "$0")"; FF=../ff; MM=../memes_chuva/cards
read T1 U1 T2 U2 T3 U3 < <(python3 -c "import json;M=json.load(open('$FF/vo_chuva/memes_tempos.json'));print(' '.join('%.3f %.3f'%(m['t0'],m['t1']) for m in M))")
mkdir -p out/final
ffmpeg -y -v error -framerate 30 -i out/frames/q%04d.jpeg \
  -itsoffset $T1 -i $MM/r1.mp4 -itsoffset $T2 -i $MM/r2.mp4 -itsoffset $T3 -i $MM/r3.mp4 \
  -i out/captions/captions_alpha.mov -i $FF/audio_chuva/mix_chuva.wav \
  -filter_complex "[0:v]setpts=PTS-STARTPTS[b0];[b0][4:v]overlay=format=auto[b];[b][1:v]overlay=enable='between(t,$T1,$U1)':eof_action=pass[m1];[m1][2:v]overlay=enable='between(t,$T2,$U2)':eof_action=pass[m2];[m2][3:v]overlay=enable='between(t,$T3,$U3)':eof_action=pass[v];[5:a]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,aresample=48000[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest -movflags +faststart out/final/CIDADE_DA_CHUVA.mp4
echo ok
