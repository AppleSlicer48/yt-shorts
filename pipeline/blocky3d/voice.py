import json,numpy as np,subprocess,sys
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt
R=1.38; SR=48000
sr,v=wavfile.read('/home/claude/vid4/voice/voice.wav'); v=v.astype(np.float32)/32768
TL=json.load(open('/home/claude/vid4/voice/timeline.json'))
gap={4:.16,6:.12,10:.14,14:.2,16:.14,20:.5,26:.16,27:.12,28:.3,29:.6,30:.3,31:.55,33:.16,34:.4,35:.16,36:.12}
t=.03; parts=[]; out=[]
for s in TL['sentences']:
    c=v[int(s['t0']*sr):int(s['t1']*sr)]
    # speed and pitch move together, like the narrators in these videos
    c=resample_poly(c,100*2,int(R*100)).astype(np.float32)
    parts.append((t,c)); d=len(c)/SR
    out.append({'i':s['i'],'t0':round(t,3),'t1':round(t+d,3),'words':[{'w':w['w'],'t0':round(t+(w['t0']-s['t0'])/R,3),'t1':round(t+(w['t1']-s['t0'])/R,3)} for w in s['words']]})
    t+=d+gap.get(s['i'],.09)
tot=out[-1]['t1']+.75
x=np.zeros(int(tot*SR),np.float32)
for a,c in parts: k=int(a*SR); x[k:k+len(c)]+=c[:len(x)-k]
x=sosfilt(butter(2,85,'hp',fs=SR,output='sos'),x)
pres=sosfilt(butter(2,[2500,6000],'bp',fs=SR,output='sos'),x); x=x+.35*pres
e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')+1e-9); g=np.minimum(1,(.11/np.maximum(e,1e-4))**.45); x=x*g; x=x/np.abs(x).max()*.86
wavfile.write('/home/claude/wt/voice.wav',SR,(x*32767).astype(np.int16)); wavfile.write('/home/claude/wt/voice24.wav',24000,(resample_poly(x,1,2)*32767).astype(np.int16))
json.dump({'total':tot,'sentences':out},open('/home/claude/wt/timeline.json','w'))
n=sum(len(s['words']) for s in out); print('total',round(tot,2),'words',n,'wps speaking',round(n/sum(s['t1']-s['t0'] for s in out),2))
