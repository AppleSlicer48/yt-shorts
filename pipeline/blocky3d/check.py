import json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import resample_poly
sr,x=wavfile.read('/home/claude/wt/voice.wav'); x=x/32768.; S=json.load(open('/home/claude/wt/timeline.json'))['sentences']
f=int(.01*sr); e=np.sqrt(np.convolve(x**2,np.ones(f)/f,'same'))
def quietrun(a,b,th=.02):
    best=c=0
    for q in e[int(a*sr):int(b*sr)]<th: c=c+1 if q else 0; best=max(best,c)
    return round(best/sr,2)
g=[quietrun(a['t1']-.15,b['t0']+.15) for a,b in zip(S,S[1:])]
print('silence between sentences: min',min(g),'median',np.median(g),'max',max(g))
for s in S:
    for w,n in zip(s['words'],s['words'][1:]):
        if w['w'][-1] in ',.': print('  comma pause',s['i'],w['w'],quietrun(w['t1']-.1,n['t0']+.1))
d=np.abs(np.diff(x)); print('largest jump between samples',round(float(d.max()),3))
# any word swallowed? loudness of every word
low=[(s['i'],w['w'],round(20*np.log10(np.sqrt((x[int(w['t0']*sr):int(w['t1']*sr)]**2).mean())+1e-9),1)) for s in S for w in s['words']]
print('quietest words',sorted(low,key=lambda q:q[2])[:6])
for i in range(0,len(S),8):
    j=min(len(S)-1,i+7); q=x[max(0,int((S[i]['t0']-.1)*sr)):int((S[j]['t1']+.15)*sr)]; wavfile.write('/tmp/a.wav',24000,(resample_poly(q,1,2)*32767).astype(np.int16)); print(subprocess.run(['python3','/home/claude/vid4/asr_check.py','/tmp/a.wav'],capture_output=True,text=True).stdout.strip())
