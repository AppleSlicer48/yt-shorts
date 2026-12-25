# sentence 1: real word starts measured from the waveform ('Nope!' ends at 5.05, 'It wasn't...' starts at 5.49)
import json
p='/home/claude/vid4/voice/timeline.json'; T=json.load(open(p)); w=T['sentences'][1]['words']
for k,(a,b) in {2:(4.18,4.42),3:(4.43,4.76),4:(4.79,5.06)}.items(): w[k]['t0'],w[k]['t1']=a,b
ts=[5.49,5.62,5.94,6.13,6.30,6.45,6.55,6.75]
for i in range(7): w[5+i]['t0'],w[5+i]['t1']=ts[i],ts[i+1]
from script_data import HOOK_TEXT
T['hook']=HOOK_TEXT; T['hook_secs']=2.95
json.dump(T,open(p,'w'),indent=1)
