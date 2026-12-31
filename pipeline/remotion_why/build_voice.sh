#!/bin/bash
# usage: build_voice.sh <saved result of creative_get_flow_run_status>
# Adam's recording -> /home/claude/why/voice.wav + src/timeline.json. script_data.py must be in /home/claude/why.
set -e
R=/home/claude/yt-shorts/pipeline; W=/home/claude/why; mkdir -p $W
sed "s#/home/claude/wt/#$W/#; s#/home/claude/vid4/script_data.py#$W/script_data.py#" $R/blocky3d/voice_eleven.py > $W/voice_eleven.py
cd $W && python3 voice_eleven.py build "$1" && python3 - <<'P'
import json
d=json.load(open('/home/claude/why/timeline.json'))
json.dump({'total':round(d['total'],2),'s':[{'t0':s['t0'],'t1':s['t1'],'words':[{'w':w['w'],'t0':w['t0']} for w in s['words']]} for s in d['sentences']]},open('/home/claude/why/app/src/timeline.json','w'),indent=0)
for s in d['sentences']: print(s['t0'],s['t1'],[(w['w'],w['t0']) for w in s['words']])
P
