import json,re,numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
src=open('/home/claude/yt-shorts/pipeline/blocky3d/mix.py').read()
H='/home/claude/why/'
json.dump({'total':14.6,'sentences':[{'t0':0,'t1':1,'words':[]}]},open(H+'tl15.json','w'))
AA=src[:src.index('stop1=a(15)')].replace("W+'timeline.json'","'%stl15.json'"%H)
BB=src[src.index('fx=np.zeros((2,N))'):]; BB=BB[:re.search(r"^P\(pop",BB,re.M).start()]
exec(AA); exec(BB)
import sys
KIND=sys.argv[1]
def mar(m_,d,v): t=T(d); f_=hz(m_); return (np.sin(2*np.pi*f_*t)*np.exp(-t*7)+.35*np.sin(2*np.pi*f_*3.93*t)*np.exp(-t*20)+.12*np.sin(2*np.pi*f_*9.2*t)*np.exp(-t*45))*np.minimum(1,t/.002)*v
def clap(v): t=T(.16); return bp(nz(len(t)),900,3800)*(np.exp(-t*30)+.6*np.exp(-np.abs(t-.012)*400))*v
mus=np.zeros((2,N)); drm=np.zeros((2,N))
if KIND=='A':      # bright and bouncy: plucked strings, marimba, claps
    BPM=112; B_=60/BPM; pr=[([60,64,67,72],36),([57,60,64,69],33),([53,57,60,65],41),([55,59,62,67],43)]
    tune=[[7,None,4,None,7,9,None,4],[4,None,0,None,4,7,None,0],[5,None,9,None,12,9,None,5],[7,None,11,None,14,11,7,None]]
    t0=0;kk=0
    while t0<N/SR:
        ch,bs=pr[kk%4]
        for j in range(8):
            tt=t0+j*B_/2+(.02 if j%2 else 0)
            if j in(1,3,5,7):
                for q,n_ in enumerate(ch[:3]): put(mus,gtr(n_,.16,.16),tt+q*.007,(-.4,.1,.4)[q])
            u=tune[kk%4][j]
            if u is not None: put(mus,mar(72+u,.5,.26),tt,.25*(-1)**j)
            put(drm,hat(.10 if j%2 else .06,.045),tt,.35)
        for x_ in (0,1.5,2): put(mus,bass(bs+(12 if bs<36 else 0),B_*.7,.34),t0+x_*B_)
        for x_ in (0,2): put(drm,kick(.6),t0+x_*B_)
        for x_ in (1,3): put(drm,clap(.30),t0+x_*B_)
        t0+=4*B_; kk+=1
else:              # calm: soft electric piano and a slow beat
    sys.path.insert(0,'/home/claude/yt-shorts/pipeline'); from music_styles import make_music
    x=make_music('lofi',N,SR,np.arange(N)/SR,lambda x,f_:lp(x,f_),lambda x,f_:hp(x,f_),lambda x,a_,b_:bp(x,a_,b_),nz,nm,rng); mus=np.stack([x,x])
for c in (0,1): mus[c]=hp(mus[c],45)
music=mus+drm*.8
music[:,-int(.5*SR):]*=np.linspace(1,.0,int(.5*SR))
VO=[0,.03,2.67,4.03,6.475,9.128,11.84,14.6]; SC=[0,.1,2.7,4.03,6.67,9.375,12.4,15]
P=lambda x,t,pan=0:put(fx,x,float(np.interp(t,SC,VO)),pan)
def clank(g=.5,f=310):
    t=T(1.0); return nm(sum(q*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,q,k in((1,1,7),(1.51,.7,8),(2.33,.6,10),(3.17,.45,13),(4.6,.25,18)))+.5*lp(nz(len(t)),1500)*np.exp(-t*60),g)
def roll(d,g): t=T(d); return nm((lp(nz(len(t)),420)+.4*bp(nz(len(t)),700,1500))*(.6+.4*np.sin(2*np.pi*13*t))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.06),g)
P(roll(.62,.26),0,-.5); P(whoosh(.6,.24),.66); P(thud(.55),1.42); P(clank(.4,300),1.42)
for q,g in ((1.62,.2),(1.78,.16),(1.90,.12),(2.0,.09),(2.08,.06)): P(clank(g,330),q)
P(whoosh(.35,.2),2.12); P(ding(88,.16),2.42)
P(whoosh(.33,.22),2.66); P(thud(.45),2.98); P(clank(.36,235),2.98); P(clank(.14,255),3.16); P(clank(.09,260),3.28)
P(whoosh(.5,.22),3.92); P(pop(.24),4.66); P(pop(.32,1.35),5.56); P(ding(93,.16),5.62)
P(whoosh(.55,.24),6.7); P(squeak(.13),7.52); P(whoosh(.3,.2),7.5); P(slide(86,60,.72,.13),8.36); P(whoosh(.4,.26),8.28)
e=clank(.5,210); P(lp(e,1400),9.02)
P(whoosh(.35,.2),9.26); P(pop(.3,1.3),9.56); P(ding(93,.12),9.64)
for i in range(12): P(blip(76+[0,3,5,7,10,12][i%6],.04,.03),9.85+i*.17)
P(pop(.26),11.06); P(whoosh(.2,.2),12.42); P(clank(.5,340),12.62); P(clank(.2,350),12.81); P(clank(.1,350),13.0)
P(whoosh(.4,.22),13.32); P(thud(.55),13.78); P(clank(.42,300),13.78); P(chime([88,92,95,100],.24,.06),14.02)
v=wavfile.read(H+'voice.wav')[1]/32768.; vo=np.zeros(N); vo[:min(N,len(v))]=v[:N]; vo=hp(vo,75)
env=np.sqrt(np.maximum(0,uniform_filter1d(vo**2,int(.12*SR)))); duck=1-.55*np.clip(env/.05,0,1); duck=uniform_filter1d(duck,int(.1*SR))
mixd=vo/np.abs(vo).max()*.86+music/np.abs(music).max()*(.30 if KIND=="A" else .23)*duck+fx*.62*(.45+.55*duck)
mixd=np.tanh(mixd*1.05); mixd=mixd/np.abs(mixd).max()*.94
wavfile.write(H+'mix_%s.wav'%KIND,SR,(mixd.T*32767).astype(np.int16))
