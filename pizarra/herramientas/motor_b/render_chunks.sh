#!/bin/bash
# Renderiza por tramos de 10 s (permite rehacer solo lo que cambia) y une el video mudo.
cd /home/claude/sim3d; P=$1; HTML=$2; mkdir -p $P/tramos
for i in 0 1 2 3 4 5 6 7 8; do
  a=$((i*10)); b=$(((i+1)*10)); f=$P/tramos/t$i.mp4
  if [ ! -f $f ]; then python3 cap.py $HTML $P/tl.json video $f 30 $a $b 2>&1 | grep -v 'GPU stall' | tail -1; fi
  echo "tramo $i listo"
done
ls $P/tramos/t?.mp4 | sed 's/^/file /' | sed "s|file $P/tramos/|file |" > $P/tramos/lista.txt
ffmpeg -v error -y -f concat -safe 0 -i $P/tramos/lista.txt -c copy $P/video_mudo.mp4 && echo UNIDO
