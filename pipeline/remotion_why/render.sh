#!/bin/bash
# usage: render.sh stills "0,30,90"   -> /home/claude/why/stills/*.jpeg
#        render.sh part 0 299         -> /home/claude/why/parts/00000.mp4 (about 1.1 s per frame on 2 cores)
#        render.sh join               -> /home/claude/why/video.mp4 (picture only)
set -e
W=/home/claude/why; cd $W/app
B=$(find /opt/pw-browsers /root/.cache/ms-playwright /ms-playwright -type f \( -name chrome-headless-shell -o -name headless_shell \) 2>/dev/null | head -1)
[ -z "$B" ] && B=$(command -v google-chrome || command -v chromium)
O="--gl=swangle --browser-executable=$B --timeout=120000 --concurrency=2 --jpeg-quality=95"
case $1 in
 stills) rm -rf $W/stills; npx remotion render WhyVideo $W/stills --frames=$2 --image-format=jpeg $O | tail -2; ls $W/stills;;
 part) mkdir -p $W/parts; f=$(printf %05d $2); npx remotion render WhyVideo $W/parts/tmp_$f.mp4 --frames=$2-$3 --muted --crf=17 --color-space=bt709 $O | tail -2 && mv $W/parts/tmp_$f.mp4 $W/parts/$f.mp4;;
 join) cd $W/parts; rm -f tmp_* l.txt; for f in $(ls [0-9]*.mp4); do echo "file '$f'"; done > l.txt; ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy $W/video.mp4; ffprobe -v error -show_entries format=duration -of csv=p=0 $W/video.mp4;;
esac
