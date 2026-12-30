import json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import resample_poly
sr,x=wavfile.read('mix.wav'); m=x.mean(1)/32768.; S=json.load(open('timeline.json'))['sentences']; print('secs',round(len(m)/sr,2),'peak',round(np.abs(m).max(),2))
v=wavfile.read('voice.wav')[1]/32768.
db=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
g=[round(db(m[int((a['t1'])*sr):int(b['t0']*sr)])-db(m[int(a['t0']*sr):int(a['t1']*sr)]),1) for a,b in zip(S,S[1:])]
print('loudness in each pause compared with the line before it (dB):',g,'median',np.median(g))
for i in range(0,len(S),6):
    j=min(len(S)-1,i+5); q=m[max(0,int((S[i]['t0']-.1)*sr)):int((S[j]['t1']+.15)*sr)]; wavfile.write('/tmp/a.wav',24000,(resample_poly(q,1,2)*32767).astype(np.int16)); print(subprocess.run(['python3','/home/claude/vid4/asr_check.py','/tmp/a.wav'],capture_output=True,text=True).stdout.strip())
