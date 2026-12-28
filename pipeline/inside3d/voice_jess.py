# Adam (ElevenLabs connector) -> voice.wav + timeline.json in /home/claude/wt.
# usage: python3 voice_eleven.py text            prints the exact prompt to record
#        python3 voice_eleven.py build S.json    S.json = saved result of creative_get_flow_run_status (has the word times)
# script_data.py: SENTENCES = [[(shown, spoken), ...], ...]; optional GAPS = {sentence number: seconds} for longer breaths.
import json,re,sys,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt
R=1.0; TEMPO=1.1; SR=48000; W='/home/claude/cw/www/'
d={}; exec(open('/home/claude/cw/script_data.py').read(),d); L=[[w for w,_ in s] for s in d['SENTENCES']]
text='\n'.join(' '.join(s) for s in L)
if sys.argv[1]=='text': print(text); print(f'[{len(text)} characters, about {len(text)//2+1} credits for 1 take]',file=sys.stderr); sys.exit()
m=json.load(open(sys.argv[2])); assert m['all_completed'] and not m['has_failures'],'recording not finished'
m=m['media'][0]; assert m['voice']['voice_id']=='cgSgspJ2msm6clMCkdW9','not Jessica'
subprocess.run(['curl','-sSf','-m','90','--retry','2','-o',W+'adam.mp3',m['url']],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',W+'adam.mp3','-af',f'rubberband=tempo={TEMPO}:pitch=1.0:formant=preserved','-ac','1','-ar',str(SR),W+'adam_raw.wav'],check=True)
v=wavfile.read(W+'adam_raw.wav')[1].astype(np.float32)/32768
toks=[[w['text'].strip(),w['start']/TEMPO,w['end']/TEMPO] for w in m['words'] if w['type']=='word']
norm=lambda s:re.sub(r"[^a-z0-9']",'',s.lower().replace('’',"'"))
flat=[w for s in L for w in s]
assert [norm(a) for a in flat]==[norm(t[0]) for t in toks],[(a,t[0]) for a,t in zip(flat,toks) if norm(a)!=norm(t[0])][:5] or (len(flat),len(toks))
h=int(.01*SR); env=np.sqrt(np.convolve(v**2,np.ones(h)/h,'same')); TH=max(.004,.03*np.percentile(env,95))
def quiet_mid(a,b):
    """middle of the longest silence between a and b seconds (falls back to the quietest point)"""
    A,B=int(max(0,a)*SR),int(min(len(v)/SR,b)*SR); q=env[A:B]<TH; e=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0])); runs=list(zip(e[::2],e[1::2]))
    if not runs: return (A+int(np.argmin(env[A:B])))/SR,0.
    x,y=max(runs,key=lambda r:r[1]-r[0]); return (A+(x+y)/2)/SR,(y-x)/SR
G=d.get('GAPS',{}); t=.03; parts=[]; out=[]; k=0; cut=0; bad=[]
for i,s in enumerate(L):
    ws_=toks[k:k+len(s)]; k+=len(s)
    if k<len(toks):
        nxt,sil=quiet_mid((ws_[-1][1]+ws_[-1][2])/2,toks[k][1]+.25)
        if sil<.06: bad.append((i,' '.join(s[-2:]),round(sil,2)))
    else: nxt=len(v)/SR
    A,B=int(cut*SR),int(nxt*SR); q=np.flatnonzero(env[A:B]>TH); a=max(A,A+q[0]-int(.03*SR)); b=min(B,A+q[-1]+int(.05*SR)); cut=nxt
    c=v[a:b].copy(); n=int(.012*SR); c[:n]*=np.linspace(0,1,n); n=int(.03*SR); c[-n:]*=np.linspace(1,0,n)
    c=resample_poly(c,100,int(R*100)).astype(np.float32); parts.append((t,c)); D=len(c)/SR; base=a/SR
    ws=[{'w':w,'t0':round(t+(min(D-.06,max(0,x[1]-base)/R) if j else 0),3),'t1':round(t+min(D,max(.05,(x[2]-base)/R)),3)} for j,(w,x) in enumerate(zip(s,ws_))]
    for u,y in zip(ws,ws[1:]): u['t1']=max(u['t0']+.03,min(u['t1'],y['t0']))
    gap=G.get(i,.27+.03*(len(s)>7)+.03*(s[-1][-1] in '!?')) if i<len(L)-1 else 0
    out.append({'i':i,'t0':round(t,3),'t1':round(t+D,3),'words':ws}); t+=D+gap
tot=out[-1]['t1']+1.3; x=np.zeros(int(tot*SR),np.float32)
for a,c in parts: j=int(a*SR); x[j:j+len(c)]+=c[:len(x)-j]
x=sosfilt(butter(2,80,'hp',fs=SR,output='sos'),x); x=x+.15*sosfilt(butter(2,[2500,6000],'bp',fs=SR,output='sos'),x)
e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same')+1e-9); x=x*np.minimum(1,(.11/np.maximum(e,1e-4))**.35); x=x/np.abs(x).max()*.86
wavfile.write(W+'voice.wav',SR,(x*32767).astype(np.int16)); json.dump({'total':tot,'sentences':out},open(W+'timeline.json','w'))
N=len(flat); sp=sum(s['t1']-s['t0'] for s in out); print('total',round(tot,2),'speaking',round(sp,1),'words/s',round(N/sp,2))
print('sentence joins with almost no silence in the recording (listen to these):',bad)
