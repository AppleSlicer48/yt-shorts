import json
from script_data import HOOK_TEXT
p='/home/claude/vid4/voice/timeline.json'; T=json.load(open(p)); T['hook']=HOOK_TEXT; T['hook_secs']=2.95
json.dump(T,open(p,'w'),indent=1)
