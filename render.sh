#!/bin/bash
set -eo pipefail
test -f serif.otf || curl -fLsS https://raw.githubusercontent.com/notofonts/noto-cjk/main/Serif/OTF/Japanese/NotoSerifCJKjp-Bold.otf -o serif.otf
test -f music.wav || python music.py
python film.py 1920 60 0 150 | ffmpeg -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -i music.wav -vf "scale=out_color_matrix=bt709,format=yuv420p,noise=c0s=6:c0f=u" -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -threads 3 -preset veryfast -crf 16 -c:a aac -b:a 256k -movflags +faststart -y TYPOGRAPHIC-OVERDOSE.mp4
