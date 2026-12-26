import json,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt
R=1.38; SR=48000
sr,v=wavfile.read('/home/claude/vid4/voice/voice.wav'); v=v.astype(np.float32)/32768
TL=json.load(open('/home/claude/vid4/voice/timeline.json'))['sentences']
# breath after each sentence (seconds, final speed); longer where the story turns
GAP=[.34,.28,.32,.26,.44, .28,.38,.32,.38,.36, .42,.32,.24,.38,.50, .32,.48,.40,.30,.32, .85,.38,.32,.36,.38, .42,.48,.38,.50,.85, .42,.75,.36,.42,.62, .38,.40,0]
PAUSE={',':.17,'.':.34,'!':.34,'?':.34}
t=.03; parts=[]; out=[]; rep=[]
def quiet(a,b):
    """middle of the quietest 20 ms between a and b (source seconds)"""
    h=int(.005*sr); best=None
    for k in range(int(a*sr),max(int(a*sr)+1,int(b*sr)),h):
        e=np.sqrt((v[k:k+4*h]**2).mean()+1e-12)
        if best is None or e<best[0]: best=(e,k+2*h)
    return best
for s in TL:
    W=s['words']; segs=[]; p=int(s['t0']*sr); marks=[]
    for k,w in enumerate(W[:-1]):
        if w['w'][-1] in PAUSE:
            have=(W[k+1]['t0']-w['t1'])/R; e,c=quiet(w['t1']-.12,W[k+1]['t0']+.12); pk=np.abs(v[int(s['t0']*sr):int(s['t1']*sr)]).max()
            need=max(0,PAUSE[w['w'][-1]]-have); assert 20*np.log10(e/pk)<-34,('not quiet',s['i'],w['w'],20*np.log10(e/pk))
            segs.append((p,c,need)); marks.append((k,c/sr)); p=c; rep.append((s['i'],w['w'],round(have+need,2),round(20*np.log10(e/pk),0)))
    segs.append((p,int(s['t1']*sr),0)); a0=t; wt=[None]*len(W); T0=t; shift=0; j=0; words=[]
    for q,(x,y,need) in enumerate(segs):
        c=resample_poly(v[x:y],200,int(R*100)).astype(np.float32)          # speed and pitch rise together
        n=int(.004*SR); c[:n]*=np.linspace(0,1,n); c[-n:]*=np.linspace(1,0,n); parts.append((t,c))
        for w in W:
            m=(w['t0']+w['t1'])/2*sr
            if x<=m<y: words.append({'w':w['w'],'t0':round(t+max(0,w['t0']-x/sr)/R,3),'t1':round(t+(min(w['t1'],y/sr)-x/sr)/R,3)})
        t+=len(c)/SR+need
    assert len(words)==len(W),(s['i'],len(words),len(W))
    out.append({'i':s['i'],'t0':round(a0,3),'t1':round(t,3),'words':words}); t+=GAP[s['i']]
tot=out[-1]['t1']+1.3
x=np.zeros(int(tot*SR),np.float32)
for a,c in parts: k=int(a*SR); x[k:k+len(c)]+=c[:len(x)-k]
x=sosfilt(butter(2,85,'hp',fs=SR,output='sos'),x); x=x+.35*sosfilt(butter(2,[2500,6000],'bp',fs=SR,output='sos'),x)
e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')+1e-9); x=x*np.minimum(1,(.11/np.maximum(e,1e-4))**.45); x=x/np.abs(x).max()*.86
wavfile.write('/home/claude/wt/voice.wav',SR,(x*32767).astype(np.int16))
json.dump({'total':tot,'sentences':out},open('/home/claude/wt/timeline.json','w'))
n=sum(len(s['words']) for s in out); sp=sum(s['t1']-s['t0'] for s in out)
print('total',round(tot,2),'speaking',round(sp,1),'words/s speaking',round(n/sp,2),'overall wpm',round(n/tot*60)); print('comma pauses (sentence, word, secs, level dB):',rep)
