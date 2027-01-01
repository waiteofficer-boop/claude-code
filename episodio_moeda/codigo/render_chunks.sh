#!/usr/bin/env bash
# renderiza em blocos de 100 quadros (retoma do bloco que faltar se a máquina reiniciar); renomeia pra q%04d
cd "$(dirname "$0")"; mkdir -p out/frames
for a in $(seq 0 100 1099); do
  b=$((a+99)); [ $b -gt 1099 ] && b=1099
  if [ -f out/frames/.ok_$a ]; then continue; fi
  rm -rf out/tmp_$a; mkdir -p out/tmp_$a
  npx remotion render src/index.ts HatTown out/tmp_$a --sequence --image-format=jpeg --jpeg-quality=92 --gl=swangle --concurrency 4 --timeout 240000 --frames=$a-$b > out/render_$a.log 2>&1 || continue
  for f in out/tmp_$a/element-*.jpeg; do n=${f##*element-}; n=${n%.jpeg}; mv "$f" "out/frames/$(printf 'q%04d.jpeg' $((10#$n)))"; done
  rm -rf out/tmp_$a; touch out/frames/.ok_$a; echo "bloco $a ok"
done
echo RENDER_FIM
