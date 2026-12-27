# Adam (ElevenLabs through vidIQ) -> voice.wav + timeline.json. Word times come from vidIQ's transcript.
import json,re,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt
R=1.38; SR=48000; W='/home/claude/wt/'
sr,v=wavfile.read('adam.wav'); v=v.astype(np.float32)/32768; assert sr==SR
toks=[]
for l in json.load(open('tr.json'))['result']['lines']:
    p=l['words'].split(' ')
    for t,w in zip(p[::2],p[1::2]): a,*b=t.split('-'); toks.append([w,float(a),float(b[0]) if b else None])
for k,x in enumerate(toks):
    if x[2] is None: x[2]=toks[k+1][1]
d={}; exec(open('/home/claude/vid4/script_data.py').read(),d); L=[[w for w,_ in s] for s in d['SENTENCES']]
assert sum(map(len,L))==len(toks),(sum(map(len,L)),len(toks))
h=int(.01*SR); env=np.sqrt(np.convolve(v**2,np.ones(h)/h,'same'))
GAP=[.34,.28,.32,.26,.44, .28,.38,.32,.38,.36, .42,.32,.24,.38,.50, .32,.48,.40,.30,.32, .85,.38,.32,.36,.38, .42,.48,.38,.50,.85, .42,.75,.36,.42,.62, .38,.40,0]
GAP=[g*.88 for g in GAP]
t=.03; parts=[]; out=[]; k=0; prev=0; n=len(toks)
norm=lambda s:{'twenty':'20'}.get(re.sub(r"[^a-z0-9']",'',s.lower()),re.sub(r"[^a-z0-9']",'',s.lower()))
for i,s in enumerate(L):
    W_=toks[k:k+len(s)]
    for a,b in zip(s,W_): assert norm(a)==norm(b[0]),(i,a,b[0])
    k+=len(s); nx=toks[k][1] if k<n else len(v)/SR
    # sentence edges: first and last sound, never past the neighbours
    a0=max(prev,W_[0][1]-.12); b0=min(nx,W_[-1][2]+.22) if nx>W_[-1][2]+.02 else nx
    A,Bx=int(a0*SR),int(b0*SR); q=np.where(env[A:Bx]>.012)[0]; a=max(A,A+q[0]-int(.03*SR)); b=min(Bx,A+q[-1]+int(.05*SR)); prev=b/SR
    c=v[a:b].copy(); m=int(.012*SR); c[:m]*=np.linspace(0,1,m); m=int(.03*SR); c[-m:]*=np.linspace(1,0,m)
    c=resample_poly(c,100,int(R*100)).astype(np.float32); parts.append((t,c)); D=len(c)/SR; base=a/SR; ws=[]
    for j_,(w,x) in enumerate(zip(s,W_)): ws.append({'w':w,'t0':round(t+(min(D*R-.08,x[1]+.07-base) if j_ else 0)/R,3),'t1':round(t+min(D,(x[2]+.07-base)/R),3)})
    for u,y in zip(ws,ws[1:]): u['t1']=min(u['t1'],y['t0'])
    out.append({'i':i,'t0':round(t,3),'t1':round(t+D,3),'words':ws}); t+=D+GAP[i]
tot=out[-1]['t1']+1.3; x=np.zeros(int(tot*SR),np.float32)
for a,c in parts: j=int(a*SR); x[j:j+len(c)]+=c[:len(x)-j]
x=sosfilt(butter(2,80,'hp',fs=SR,output='sos'),x); x=x+.15*sosfilt(butter(2,[2500,6000],'bp',fs=SR,output='sos'),x)
e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')+1e-9); x=x*np.minimum(1,(.11/np.maximum(e,1e-4))**.35); x=x/np.abs(x).max()*.86
wavfile.write(W+'voice.wav',SR,(x*32767).astype(np.int16)); json.dump({'total':tot,'sentences':out},open(W+'timeline.json','w'))
N=sum(map(len,L)); sp=sum(s['t1']-s['t0'] for s in out); print('total',round(tot,2),'speaking',round(sp,1),'wps',round(N/sp,2))
