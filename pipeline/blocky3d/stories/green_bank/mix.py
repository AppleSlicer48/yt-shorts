import json,glob,numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt,resample_poly,lfilter
SR=48000; W='/home/claude/wt/'
TL=json.load(open(W+'timeline.json')); S=TL['sentences']; N=int(round(TL['total']*30)/30*SR); rng=np.random.default_rng(5)
a=lambda i:S[i]['t0']-.05 if i else 0
w=lambda i,k:S[i]['words'][k]['t0']-.04
f=lambda x,lo,hi,t,o=2:sosfilt(butter(o,[lo,hi] if t=='bp' else (lo or hi),t,fs=SR,output='sos'),x)
bp=lambda x,lo,hi:f(x,lo,hi,'bp'); lp=lambda x,c:f(x,None,c,'lp'); hp=lambda x,c:f(x,c,None,'hp')
nz=lambda n:rng.uniform(-1,1,n); T=lambda d:np.arange(int(d*SR))/SR; nm=lambda x,g:x/(np.abs(x).max()+1e-9)*g
hz=lambda m:440*2**((m-69)/12)
def put(bus,x,t,pan=0,g=1):
    i=int(t*SR); x=np.asarray(x)*g
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n<=0: return
    l,r=np.cos((pan+1)*np.pi/4)*1.414,np.sin((pan+1)*np.pi/4)*1.414
    bus[0,i:i+n]+=x[:n]*l; bus[1,i:i+n]+=x[:n]*r
# ------------------------------------------------ music: an original bouncy small-town loop (G, 120 bpm)
BPM=120; B=60/BPM; BAR=4*B; mus=np.zeros((2,N)); drm=np.zeros((2,N))
def epiano(m,d,v=1):
    t=T(d+.5); fr=hz(m); idx=1.5*np.exp(-t*5)+.25
    s=np.sin(2*np.pi*fr*t+idx*np.sin(2*np.pi*fr*t))+.25*np.sin(2*np.pi*fr*2*t)*np.exp(-t*6)
    return s*np.exp(-t*1.5)*np.minimum(1,t/.006)*np.where(t>d,np.exp(-(t-d)*9),1)*v
def gtr(m,d,v=1):
    t=T(min(d+.25,.5)); fr=hz(m); return (np.sin(2*np.pi*fr*t)*np.exp(-t*9)+.35*np.sin(2*np.pi*fr*3.93*t)*np.exp(-t*26)+.12*np.sin(2*np.pi*fr*9.2*t)*np.exp(-t*60))*np.minimum(1,t/.002)*np.minimum(1,(t[-1]-t)/.03)*v
def lead(m0,m1,d,v=1):
    t=T(d+.12); k=np.minimum(1,t/.05); fr=hz(m0)*(hz(m1)/hz(m0))**k*(1+.006*np.sin(2*np.pi*5.3*t)*np.minimum(1,t/.25)); ph=2*np.pi*np.cumsum(fr)/SR
    s=np.sin(ph)+.32*np.sin(2*ph)+.14*np.sin(3*ph)+.05*nz(len(t))
    return lp(s,2600)*np.minimum(1,t/.03)*np.where(t>d,np.exp(-(t-d)*30),1)*np.exp(-t*.7)*v
def bass(m,d,v=1):
    t=T(d); fr=hz(m); s=np.sin(2*np.pi*fr*t)+.35*np.sin(4*np.pi*fr*t)*np.exp(-t*5); return np.tanh(s*1.3)*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.04)*v
def kick(v=1): t=T(.3); return np.sin(2*np.pi*(48*t+75*(1-np.exp(-t*32))/32))*np.exp(-t*12)*v
def snap(v=1):
    t=T(.2); return (bp(nz(len(t)),1100,4200)*np.exp(-t*34)+.5*np.sin(2*np.pi*205*t)*np.exp(-t*38))*v
def hat(v=1,d=.05): t=T(d); return hp(nz(len(t)),7000)*np.exp(-t*(3.2/d))*v
CH=[([55,59,62,66],43),([52,55,59,62],40),([60,64,67,71],36),([57,60,62,66],38)]          # Gmaj7  Em7  Cmaj7  D7
ARP=[0,1,2,3,1,2,3,2]
M1=[(0,74,.5),(.5,74,.5),(1,79,1),(2.5,78,.5),(3,74,.9),(4,71,.5),(4.5,74,.5),(5,76,1),(6.5,74,1.2),(8,72,.75),(9,76,.5),(9.5,79,1),(11,76,.9),(12,74,.5),(12.5,76,.5),(13,78,.75),(14,81,1.5)]
M2=[(0,83,.5),(1,81,.5),(1.5,79,1),(3,74,.8),(4,79,.75),(5,78,.5),(5.5,76,1.2),(7,71,.7),(8,76,.5),(8.5,79,.5),(9,84,1),(10.5,83,.5),(11,79,.9),(12,78,.75),(13,76,.5),(13.5,74,.5),(14,78,1.5)]
def loop(t0,t1,energy=1,mel=None,oct=0):
    """fill t0..t1 with the groove, bar 1 on t0"""
    seg=np.zeros((2,N)); dr=np.zeros((2,N)); k=0; t=t0
    while t<t1-.02:
        c,b=CH[k%4]
        for j,m in enumerate(c): put(seg,epiano(m,BAR*.92,.2),t+j*.012,(-.5,.5,-.2,.3)[j]); put(seg,epiano(m,B*.8,.10),t+2.5*B+j*.006,(.5,-.5,.2,-.3)[j])
        for j in range(8): put(seg,gtr(c[ARP[j]]+12,B*.45,.17 if j%2 else .22),t+j*B/2+(B*.06 if j%2 else 0),.55 if j%2 else -.45)
        for x,m,d in ((0,b,.9),(1.5,b,.4),(2,b+(7 if k%2 else 12),.8),(3,b,.45),(3.5,b+2,.4)): put(seg,bass(m,B*d,.42),t+x*B)
        for x in ((0,1.75,2.5) if energy>=1 else (0,2)): put(dr,kick(.8),t+x*B)
        for x in (1,3): put(dr,snap(.42),t+x*B+.006)
        for j in range(8): put(dr,hat(.13 if j%2 else .08,.07 if j%4==3 else .04),t+j*B/2+(B*.07 if j%2 else 0),.3)
        if energy>1:
            for j in range(16): put(dr,hat(.05,.03),t+j*B/4,-.4)
            put(dr,snap(.2),t+3.5*B)
        t+=BAR; k+=1
    if mel:
        L=(t1-t0); q=0; rep=0; pm=None
        while rep*4*BAR<L:
            for x,m,d in mel[rep%len(mel)]:
                tt=t0+rep*4*BAR+x*B; put(seg,lead((pm or m)+oct,m+oct,d*B*.95,.2),tt,.1); pm=m
            rep+=1
    i0,i1=int(t0*SR),min(N,int(t1*SR)); g=np.zeros(N); g[i0:i1]=1; n=int(.025*SR); g[i0:i0+240]*=np.linspace(0,1,240); g[max(i0,i1-n):i1]*=np.linspace(1,0,len(g[max(i0,i1-n):i1]))
    return seg*g,dr*g

for args in [(0,a(13)-.02,1,[M1,M2]),(a(14),a(21)-.02,1,[M2,M1]),(a(22),a(27)+.3,1.2,[M1,M2]),(a(32),a(40)-.02,1,[M2,M1])]:
    s,d=loop(*args); mus+=s; drm+=d
# tape wobble and warmth
t=np.arange(N); wob=(.0011*np.sin(2*np.pi*.55*t/SR)+.00022*np.sin(2*np.pi*5.1*t/SR))*SR
for c in (0,1): mus[c]=np.interp(t-60+wob*(1 if c==0 else .85),t,mus[c]); mus[c]=lp(mus[c],7600); mus[c]=hp(mus[c],45)
dl=int(.75*B*SR); 
for c in (0,1): e=np.zeros(N); e[dl:]=lp(mus[1-c],2600)[:-dl]*.22; mus[c]+=e
music=mus+drm*.95
# ------------------------------------------------ effects
fx=np.zeros((2,N))
def whoosh(d=.35,g=.3): n=int(d*SR); x=np.arange(n)/n; s=nz(n); return nm((lp(s,600)*(1-x)+bp(s,1200,6500)*np.sin(np.pi*x))*np.sin(np.pi*x)**2,g)
def pop(g=.3,p=1): t=T(.09); fr=(280+950*t/.09)*p; return nm(np.sin(2*np.pi*np.cumsum(fr)/SR)*np.sin(np.pi*t/.09)**1.5,g)
def thud(g=.5): t=T(.5); return nm(np.sin(2*np.pi*(45*t+70*(1-np.exp(-t*18))/18))*np.exp(-t*8)+lp(nz(len(t)),700)*np.exp(-t*32),g)
def boom(g=.6): t=T(1.1); return nm(np.tanh(1.6*(np.sin(2*np.pi*(38*t+75*(1-np.exp(-t*10))/10))*np.exp(-t*4)+lp(nz(len(t)),1800)*np.exp(-t*8))),g)
def ding(m=95,g=.3,d=1.1): t=T(d); fr=hz(m); return nm(sum(q*np.sin(2*np.pi*fr*r*t)*np.exp(-t*k) for r,q,k in((1,1,3.4),(2,.25,5),(2.76,.3,7)))*np.minimum(1,t/.002),g)
def chime(ms,g=.25): x=np.zeros(int(1.5*SR)); 
def chime(ms,g=.25,st=.05):
    x=np.zeros(int((1.3+st*len(ms))*SR))
    for i,m in enumerate(ms): d=ding(m,1,1.2); k=int(i*st*SR); x[k:k+len(d)]+=d
    return nm(x,g)
def blip(m,d=.07,g=.12): t=T(d); return np.sign(np.sin(2*np.pi*hz(m)*t))*np.minimum(1,(d-t)/.01)*g
def squeak(g=.14,p=1): t=T(.13); fr=(850+520*np.sin(np.pi*t/.13))*p; return nm(np.sin(2*np.pi*np.cumsum(fr)/SR)*np.sin(np.pi*t/.13)**1.3,g)
def shh(d=.55,g=.2): t=T(d); return nm(bp(nz(len(t)),2600,8500)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.18),g)
def wind(d,g=.2): t=T(d); return nm(bp(nz(len(t)),220,1100)*np.sin(np.pi*t/d)**.8*(.7+.3*np.sin(2*np.pi*1.3*t)),g)
def slide(m0,m1,d,g=.16): t=T(d); fr=hz(m0)*(hz(m1)/hz(m0))**(t/d)*(1+.01*np.sin(2*np.pi*7*t)); return nm((np.sin(2*np.pi*np.cumsum(fr)/SR))*np.sin(np.pi*np.minimum(1,t/d))**.5,g)
def engine(d,g=.12): t=T(d); fr=62+5*np.sin(2*np.pi*.7*t); s=np.sign(np.sin(2*np.pi*np.cumsum(fr)/SR))*.6+np.sin(2*np.pi*np.cumsum(fr*.5)/SR); return nm(lp(s,420)*np.minimum(1,t/.08)*np.minimum(1,(d-t)/.12),g)
def horn(ms,d,g): t=T(d); s=sum(np.sin(h*2*np.pi*hz(m)*t)/h for m in ms for h in range(1,10)); return nm(lp(s,2300)*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.12),g)
def scratch(g=.3): t=T(.42); return nm(bp(nz(len(t)),900,4200)*(.55+.45*np.sin(2*np.pi*(18*t+30*t*t)))*np.minimum(1,(.42-t)/.08),g)
def knock(g=.6): t=T(.22); return nm(np.sin(2*np.pi*(120*t+80*(1-np.exp(-t*60))/60))*np.exp(-t*24)+bp(nz(len(t)),500,2500)*np.exp(-t*70)*.7,g)
def screech(d=.5,g=.16): t=T(d); fr=1250-300*t/d+30*np.sin(2*np.pi*38*t); return nm((np.sin(2*np.pi*np.cumsum(fr)/SR)+.5*bp(nz(len(t)),900,3500))*np.sin(np.pi*t/d)**.6,g)

def rockhit(g=.4,p=1): t=T(.2); return nm(np.sin(2*np.pi*(150*p*t+60*(1-np.exp(-t*50))/50))*np.exp(-t*28)+hp(nz(len(t)),1800)*np.exp(-t*60)*.6+.4*np.sin(2*np.pi*2350*p*t)*np.exp(-t*30),g)
def clink(g=.35): t=T(.9); return nm(sum(q*np.sin(2*np.pi*f_*t)*np.exp(-t*k) for f_,q,k in((2637,1,6),(3951,.6,8),(5274,.5,10),(7040,.3,14))),g)
def rubble(d=1.,g=.4,n=40,seed=1):
    r=np.random.default_rng(seed); x=np.zeros(int((d+.4)*SR))
    for i in range(n):
        h=rockhit(1,.5+r.random()*1.1)[:int(.15*SR)]*r.uniform(.2,1); k=int((r.random()**1.4)*d*SR); x[k:k+len(h)]+=h
    return nm(x,g)
def snore(d=.8,g=.4,p=1):
    t=T(d); k=t/d; inh=np.sin(np.pi*np.minimum(1,k/.62))**.8*(k<.62); fl=np.abs(np.sin(2*np.pi*(17+5*k)*p*t))**1.5
    s=lp(nz(len(t)),900)*fl*2.2+np.sign(np.sin(2*np.pi*62*p*t))*fl*.22; ex=np.sin(np.pi*np.clip((k-.66)/.34,0,1)); wh=np.sin(2*np.pi*np.cumsum(900*p-420*p*np.clip((k-.66)/.34,0,1))/SR)*.10*ex+bp(nz(len(t)),700,2600)*.10*ex
    return nm(lp(s,1500)*inh+wh,g)
def echoed(x,n=5,dt=.21,k=.6):
    y=np.zeros(len(x)+int(n*dt*SR)+10)
    for i in range(n): q=lp(x,max(700,5200*.6**i)) if i else x; j=int(i*dt*SR); y[j:j+len(x)]+=q*k**i
    return y
def crowdish(t0,n=8,g=.05):
    yy=sorted(glob.glob(W+'crowd/yay*.wav'))+sorted(glob.glob(W+'crowd/woo*.wav'))
    for j in range(n):
        x=wavfile.read(yy[(j*5)%len(yy)])[1].astype(np.float32)/32768; put(fx,nm(x,1),t0+rng.uniform(0,.25),rng.uniform(-.8,.8),g)
P=lambda x,t,pan=0:put(fx,x,t,pan)
def psst(g=.16): t=T(.45); return nm(hp(nz(len(t)),3500)*(np.exp(-t*60)+np.where(t>.07,np.sin(np.pi*np.clip((t-.07)/.38,0,1))**.7,0)),g)
def moo(g=.2,p=1,d=.75): t=T(d); k=t/d; fr=(135+45*np.sin(np.pi*np.minimum(1,k*1.15))-20*k)*p; ph=2*np.pi*np.cumsum(fr)/SR; x=sum(np.sin(h*ph)/h**.8 for h in range(1,14)); return nm(lp(x,420+500)*np.sin(np.pi*k)**.6,g)
def bark(g=.4,p=1): t=T(.17); fr=(520-330*t/.17)*p; ph=2*np.pi*np.cumsum(fr)/SR; x=np.sign(np.sin(ph))*.5+np.sin(ph)+.5*nz(len(t)); return nm(bp(x,300,2600)*np.sin(np.pi*t/.17)**.5,g)
def chomp(g=.4): t=T(.16); return nm(bp(nz(len(t)),600,5000)*np.exp(-t*30)*(1+np.sin(2*np.pi*70*t))+np.sin(2*np.pi*150*t)*np.exp(-t*35),g)
def zap(d=.3,g=.16): t=T(d); return nm(bp(nz(len(t))*(rng.random(len(t))>.93)*3+np.sign(np.sin(2*np.pi*118*t))*.5,900,6500)*(np.sin(2*np.pi*23*t)>-.2)*np.minimum(1,(d-t)/.05),g)
def saucer(d=1.,g=.12): t=T(d); fr=620+170*np.sin(2*np.pi*7*t); return nm(np.sin(2*np.pi*np.cumsum(fr)/SR)*np.minimum(1,t/.08)*np.minimum(1,(d-t)/.15),g)
def ringt(g=.1): t=T(.32); return nm((np.sin(2*np.pi*440*t)+np.sin(2*np.pi*480*t))*np.minimum(1,t/.01)*np.minimum(1,(.32-t)/.02),g)
def err(g=.3): t=T(.5); s=np.sign(np.sin(2*np.pi*np.where(t<.2,233,175)*t)); return nm(lp(s,1500)*((t<.17)|(t>.22))*np.minimum(1,(.5-t)/.05),g)
def drone(d,g): t=T(d); return nm(lp(np.sign(np.sin(2*np.pi*41*t))*.5+np.sin(2*np.pi*43.5*t),260)*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.1),g)
def crick(t0,d): 
    t=T(d); P(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*26*t)>.1)*((t%.27)<.17)*.03,t0,.4)
P(pop(.3),.0); P(whoosh(.3,.09),0); P(whoosh(.3,.25),w(0,3)-.08); P(moo(.16,1.1,.5),S[0]['t1']-.02,.3)
P(whoosh(.6,.34),a(1)-.05); P(boom(.55),w(1,1)+.02); P(chime([79,83,86],.12,.05),w(1,1)+.3)
for k in (0,1,2): P(blip(84,.04,.06),a(2)+.1+k*.24)
P(pop(.3,.7),w(2,3)-.02); P(slide(50,62,.5,.06),w(2,3)+.05)
P(pop(.22,.8),a(3)); P(pop(.26,1.1),S[3]['t1']-.2)
P(whoosh(.3,.25),a(4)-.15); P(boom(.5),a(4)+.1); P(slide(60,79,.2,.12),w(4,3)); P(moo(.2,1.25,.55),S[4]['t1']-.05,.4)
P(pop(.2),a(5)); P(whoosh(.7,.4),w(5,5)-.08); P(boom(.6),w(5,5)+.2)
P(thud(.45),a(6)+.17); P(pop(.3,1),w(6,2)+.36); P(pop(.3,.7),w(6,2)+.57); P(slide(67,60,.3,.07),S[6]['t1'])
P(pop(.3,.8),a(7)+.06); P(pop(.3,1.1),a(7)+.14); P(slide(70,62,.3,.07),w(7,3)+.42)
P(pop(.42,.6),a(8)+.14); P(pop(.3,.9),a(8)+.22); P(chime([84,88,91],.12,.05),a(8)+.3)
P(whoosh(.4,.18),a(9)-.1); P(chime([88,93,95,100],.12,.08),a(9)+.05); P(psst(.16),S[9]['t1']-.02,.4)
for i in range(4): P(thud(.12),a(10)+.08+i*.2,.3*(-1)**i)
P(shh(.4,.16),S[10]['t1']-.02); 
P(pop(.2),a(11)); P(boom(.45),a(11)+.34); P(horn([60,64,67,72],.5,.1),w(11,5)-.02); crowdish(w(11,5)+.1,9,.04)
P(whoosh(.5,.16),a(12)-.1); crick(a(12),.9); P(ding(76,.14,.6),w(12,3)+.02); P(slide(60,72,.3,.06),w(12,3)+.5)
for k in range(3): P(boom(.28),w(13,k)+.0); P(zap(.3,.10),w(13,k)+.05)
P(drone(2.4,.10),a(13)); P(whoosh(.3,.2),a(14)-.1); P(slide(64,76,.9,.05),a(14)+.1); P(moo(.10,1.15,.5),S[14]['t1']-.05,.4)
P(saucer(1.0,.13),a(15)); P(boom(.3),a(15)+.2); P(chime([91,95,98,103],.1,.05),a(15)+.3)
P(whoosh(.5,.12),a(16)); P(pop(.16),a(16)+.28); P(chime([84,88,91,96],.14,.05),w(16,4)+.05); P(whoosh(.2,.2),a(17)); P(pop(.3,.8),a(17)+.15)
for i in range(7): P(pop(.2,.7+.08*i),a(18)+.13+.07*i)
P(chime([79,84,88],.16,.05),w(18,5)+.05)
P(engine(1.2,.16),a(19)); P(screech(.3,.05),a(19)+.5); P(whoosh(.3,.2),w(19,5)-.1)
for i in range(4): P(blip(79+i*2,.05,.05),w(19,5)+.1+i*.19)
P(whoosh(.7,.22),a(20)+.1,.3); P(squeak(.14),a(20)+.45); P(pop(.3),w(20,4)-.05)
for i in range(4): P(squeak(.10,1+.12*i),w(20,4)+.2+i*.16,.6*(-1)**i)
for i in range(3): P(blip(93,.05,.06),a(21)+.1+i*.3)
crick(a(21)+.1,.8); P(squeak(.16,1.2),S[21]['t1']+.02)
P(pop(.22),a(22)); P(clink(.16),a(22)+.2); 
for i in range(4): P(blip(93,.05,.055),w(22,3)+.05+i*.2)
P(engine(a(28)-a(23)-.5,.13),a(23))
for i in range(14):
    if a(23)+.1+i*.3<a(27): P(blip(81+i%2*4,.05,.05+.002*i),a(23)+.1+i*.3)
for j in (24,25,26): P(whoosh(.5,.3),a(j)-.1,(-1)**j*.4)
P(moo(.2,1.1,.45),w(25,2)+.2,-.3); P(moo(.14,1.35,.4),w(25,2)+.38,.4)
P(screech(.4,.16),a(27)); P(thud(.3),a(27)+.35); P(boom(.35),w(27,3)+.05)
P(drone(a(32)-a(28),.16),a(28)); P(zap(.5,.10),a(28)+.1); P(zap(.4,.10),a(28)+.7); P(chime([72,76,79,84],.14,.04),w(28,4)+.02)
P(zap(.25,.07),a(29)+.05); P(shh(.25,.16),a(29)+.38); P(pop(.3,.6),a(29)+.47); P(shh(.2,.1),a(29)+.8); P(pop(.16,1.4),a(29)+1.0)
for i in range(9): P(blip(45,.03,.03),a(30)+.1+i*.13)
P(whoosh(.3,.25),w(31,4)-.25); P(chomp(.55),w(31,4)+.22); P(chomp(.4),w(31,4)+.45); P(chomp(.3),w(31,4)+.64)
P(ding(84,.24),a(32)); P(bark(.34),S[32]['t1']-.36+.38); P(bark(.3,1.1),S[32]['t1']+.2); P(scratch(.16),a(32)-.15)
for i in range(3): P(zap(.3,.12),a(33)+.1+i*.45)
P(boom(.3),w(33,3)); P(whoosh(.3,.2),w(33,3)-.1)
for i in range(4): P(zap(.25,.09),a(34)+.05+i*.5)
P(boom(.5),w(34,3)+.02); P(saucer(1.2,.05),w(34,3)+.2)
P(pop(.22),a(35)); P(pop(.22,1.2),w(35,4)+.1); P(ding(95,.24),w(35,4)+.38); P(bark(.24),S[35]['t1']+.04)
P(whoosh(.25,.25),a(36)); P(thud(.45),a(36)+.22); P(squeak(.12),a(36)+.35); P(chime([76,79,84,88],.16,.05),a(36)+.5)
P(chime([88,84,79,76],.12,.12),a(37)); P(shh(.5,.06),S[37]['t1'])
for i in range(7): P(thud(.14),a(38)+.05+i*.17,.3*(-1)**i)
P(ringt(.09),a(39)+.02); P(ringt(.14),S[39]['t1']-.02)
P(err(.30),S[40]['t1']+.0); P(boom(.4),a(40)); P(whoosh(.35,.18),TL['total']-.33)
# ------------------------------------------------ mix
hum=lp(nz(N),380); hum=hp(hum,70); hum*=.0035/np.sqrt((hum**2).mean()); fx+=hum      # faint room tone so the comic stops are not dead digital silence
sr,v=wavfile.read(W+'voice.wav'); v=v.astype(np.float32)/32768; v=np.pad(v,(0,max(0,N-len(v))))[:N]
env=np.sqrt(np.convolve(v**2,np.ones(3600)/3600,'same')); act=np.clip(env/.05,0,1); act=np.convolve(act,np.ones(19200)/19200,'same')
vr=np.sqrt((v[env>.03]**2).mean()); mr=np.sqrt((music[:,np.abs(music).sum(0)>.01]**2).mean())
music*=vr*10**(-7.2/20)/mr; mg=1-.30*act
g=1-.42*act; mix=music*mg+fx*.82*g+v[None]*.98
mix=np.stack([hp(m,32) for m in mix]); mix/=np.sqrt((mix**2).mean())/10**(-15.8/20)
# soft limiter
pk=np.abs(mix).max(0); L=480; from scipy.ndimage import maximum_filter1d,uniform_filter1d
gr=np.minimum(1,.93/np.maximum(maximum_filter1d(pk,L*2),1e-6)); HOT=[(round(i/SR,2),round(float(gr[i]),2)) for i in range(0,N,SR//10) if gr[i]<.8]; print('limited moments',HOT[:20],len(HOT),'of',N//(SR//10)); mix*=uniform_filter1d(gr,L); mix=np.clip(mix,-.97,.97)
n=int(.03*SR); mix[:,-n:]*=np.linspace(1,0,n)
wavfile.write(W+'mix.wav',SR,(mix.T*.83*32767).astype(np.int16)); mm=music*mg+fx*.82*g
wavfile.write(W+'music.wav',SR,(np.clip(mm.T/np.abs(mm).max()*.8,-1,1)*32767).astype(np.int16))
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1); sp=env>.03
print('voice',db(v[sp]),'music while talking',db((music*mg)[:,sp]),'fx while talking',db((fx*.82*g)[:,sp]),'min limiter gain',round(float(gr.min()),2))
