import json
from script_data import HOOK_TEXT
p='/home/claude/vid4/voice/timeline.json'; T=json.load(open(p)); T['hook']=HOOK_TEXT; T['hook_secs']=2.95
s=T['sentences'][1]; w=s['words']; a=s['t0']
w[0]['t1']=a+.55; w[1]['t0']=a+.57; w[1]['t1']=a+.84; w[2]['t0']=a+1.07
json.dump(T,open(p,'w'),indent=1)
