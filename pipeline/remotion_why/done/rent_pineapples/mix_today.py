import json,re,numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
src=open('/home/claude/yt-shorts/pipeline/blocky3d/mix.py').read()
H='/home/claude/why/'
json.dump({'total':37.0333,'sentences':[{'t0':0,'t1':1,'words':[]}]},open(H+'tl15.json','w'))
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
P=lambda x,t,pan=0:put(fx,x,t,pan)
def clank(g=.5,f=310):
    t=T(1.0); return nm(sum(q*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,q,k in((1,1,7),(1.51,.7,8),(2.33,.6,10),(3.17,.45,13),(4.6,.25,18)))+.5*lp(nz(len(t)),1500)*np.exp(-t*60),g)
def roll(d,g): t=T(d); return nm((lp(nz(len(t)),420)+.4*bp(nz(len(t)),700,1500))*(.6+.4*np.sin(2*np.pi*13*t))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.06),g)

P(pop(.26),.02); P(squeak(.1),.62); P(whoosh(.2,.16),.6); P(whoosh(.35,.26),1.34); P(thud(.3),1.66); P(ding(88,.2),1.68)
P(whoosh(.28,.22),2.26); P(pop(.24),2.46,-.5); P(pop(.24,1.2),2.72,.5); P(whoosh(.2,.2),3.34); P(squeak(.1),3.5)
P(whoosh(.28,.2),4.1); P(clank(.4,520),4.62); P(clank(.2,610),4.68); P(whoosh(.35,.18),4.72)
P(whoosh(.3,.22),5.04); P(chime([76,80,83,88],.1,.05),5.12); P(pop(.1,1.2),6.2,-.4)
P(wind(3.1,.2),6.45); P(whoosh(.25,.18),7.68)
for q in range(7): P(blip(96+(q%2)*3,.02,.03),7.0+q*.09)
P(chime([100,103,107],.16,.05),8.34); P(squeak(.08,1.3),8.06)
P(whoosh(.28,.2),9.6); P(pop(.3),9.95); P(thud(.25),10.1); P(whoosh(.28,.2),10.92); P(shh(.5,.16),11.1); P(shh(.5,.14),11.6)
P(whoosh(.25,.18),11.86)
for q in range(13): P(ding(90+(q*5)%9,.085,.4),12.0+q*.125,.5*(-1)**q)
P(thud(.35),12.54); P(chime([84,88,91,96],.28,.05),12.56)
P(whoosh(.25,.18),14.18); P(ding(95,.2,.5),14.68); P(whoosh(.2,.16),14.72); P(pop(.22),14.92); P(slide(60,76,.3,.1),15.0); P(whoosh(.35,.2),15.3)
P(whoosh(.45,.24),15.98,-.3); P(pop(.3),16.46); P(whoosh(.45,.24),16.52,.3); P(pop(.3,1.2),16.99)
P(whoosh(.25,.16),17.06); P(slide(74,58,.6,.12),17.3)
for q in range(9): P(blip(52+(q%2),.07,.016),17.3+q*.11,.5*(-1)**q)
P(whoosh(.28,.2),18.3); P(squeak(.1),18.5); P(whoosh(.24,.18),18.85); P(pop(.28),19.09); P(ding(91,.18),19.12)
P(whoosh(.28,.18),19.68); P(chime([96,100],.18,.04),19.8); P(slide(86,70,.36,.06),20.3); P(clank(.07,900),20.71); P(pop(.12),20.72)
P(whoosh(.25,.18),21.15); P(chime([84,88,91,96,100],.26,.05),21.26)
P(whoosh(.3,.18),21.9); P(thud(.22),21.98); P(shh(.45,.16),22.0); P(chime([79,83,86],.18,.08),22.34); P(pop(.24),23.2)
P(whoosh(.28,.2),23.94); P(ding(91,.15),24.2); P(whoosh(.22,.16),25.02); P(shh(.35,.22),25.14); P(pop(.3),25.26)
P(slide(66,84,.42,.13),25.92); P(slide(80,64,.28,.08),25.99); P(thud(.25),26.3); P(thud(.45),26.42); P(chime([88,92,95,100],.24,.05),26.44)
P(horn([62,66,69],.34,.1),27.0); P(horn([67,71,74],.4,.1),27.34+.0); P(whoosh(.25,.18),28.48)
P(whoosh(.4,.2),28.95,-.4); P(whoosh(.4,.2),29.1,.4); P(ding(96,.2),29.42,-.4); P(ding(98,.2),29.56,.4)
P(whoosh(.25,.18),29.76); P(chime([91,95,98,103],.24,.05),29.86); P(clank(.14,900),30.25)
P(whoosh(.25,.16),30.76); P(knock(.22),31.0); P(knock(.2),31.35); P(whoosh(.2,.16),31.48); P(slide(70,58,.5,.12),32.02); P(thud(.3),32.3)
P(whoosh(.28,.2),32.62); P(whoosh(.22,.14),32.92); P(pop(.2),33.12); P(whoosh(.22,.14),33.26); P(pop(.2,1.2),33.48); P(whoosh(.24,.16),33.62); P(slide(92,76,.28,.1),33.92)
for q,x_ in enumerate((34.2,34.3,34.4)): P(ding(91+q*4,.22),x_,(0,-.4,.4)[q]); P(pop(.22),x_)
P(whoosh(.25,.18),34.62); P(squeak(.14,1.2),34.96); P(slide(60,86,.3,.15),35.26); P(whoosh(.3,.2),35.46); P(thud(.5),35.8); P(pop(.2),35.82); P(whoosh(.25,.2),36.28); P(pop(.28),36.5)
v=wavfile.read(H+'voice.wav')[1]/32768.; vo=np.zeros(N); vo[:min(N,len(v))]=v[:N]; vo=hp(vo,75)
env=np.sqrt(np.maximum(0,uniform_filter1d(vo**2,int(.12*SR)))); duck=1-.55*np.clip(env/.05,0,1); duck=uniform_filter1d(duck,int(.1*SR))
mixd=vo/np.abs(vo).max()*.86+music/np.abs(music).max()*(.30 if KIND=="A" else .23)*duck+fx*.62*(.45+.55*duck)
mixd=np.tanh(mixd*1.05); mixd=mixd/np.abs(mixd).max()*.94
wavfile.write(H+'mix_%s.wav'%KIND,SR,(mixd.T*32767).astype(np.int16))
