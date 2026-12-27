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
# ------------------------------------------------ music: an original dreamy, wobbly loop
BPM=104; B=60/BPM; BAR=4*B; mus=np.zeros((2,N)); drm=np.zeros((2,N))
def epiano(m,d,v=1):
    t=T(d+.5); fr=hz(m); idx=1.5*np.exp(-t*5)+.25
    s=np.sin(2*np.pi*fr*t+idx*np.sin(2*np.pi*fr*t))+.25*np.sin(2*np.pi*fr*2*t)*np.exp(-t*6)
    return s*np.exp(-t*1.5)*np.minimum(1,t/.006)*np.where(t>d,np.exp(-(t-d)*9),1)*v
def gtr(m,d,v=1):
    p=int(SR/hz(m)); n=int((d+.4)*SR); ex=np.zeros(n); ex[:p]=lp(nz(p),4200); 
    s=lfilter([1],np.r_[1,np.zeros(p-1),-.498,-.498],ex); t=np.arange(n)/SR
    return nm(s,1)*np.where(t>d,np.exp(-(t-d)*12),1)*v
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
CH=[([62,66,69,73],38),([61,64,68,71],37),([59,62,66,69],35),([64,66,68,74],40)]          # Dmaj7  C#m7  Bm7  E9
ARP=[0,2,1,3,2,1,3,2]
M1=[(0,78,1),(1,76,.5),(1.5,73,1.5),(3.5,71,.5),(4,73,1.5),(6,68,1),(7,71,1),(8,69,1),(9,66,.5),(9.5,69,1),(11,71,1),(12,73,.75),(13,71,.75),(14,68,1.6)]
M2=[(0,81,.75),(1,78,.75),(2,76,1.5),(4,80,.75),(5,76,.75),(6,73,1.5),(8,78,.5),(8.5,76,.5),(9,73,1),(10.5,74,1),(12,76,1),(13,78,.5),(13.5,80,1.8)]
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
stop1=a(15)-.02; res1=a(17); stop2=S[20]['t1']+.02; res2=a(21); stop3=w(29,2); sur=S[31]['t0']-.02; bang=S[37]['t1']-.04; end=N/SR
for args in [(0,stop1,1,[M1,M2]),(res1,stop2,.8,[M1]),(res2,stop3,1.1,[M2,M1]),(sur,end,1.2,[M2,M1])]:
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
P=lambda x,t,pan=0:put(fx,x,t,pan)
P(pop(.32),.02); P(whoosh(.4,.24),w(0,3)-.12)
for i in range(26): P(pop(.10+.05*rng.random(),.8+.9*rng.random()),w(0,3)+.03+i*.024+.02*rng.random(),rng.uniform(-.8,.8))
P(whoosh(.75,.34),a(1)+.35); P(whoosh(.5,.42)[::-1],a(2)+.0); P(thud(.3),a(2)+.5); P(pop(.22,.7),a(3)+.75)
G=[76,79,83,88,86,83,79,86]
for i in range(9): P(blip(G[i%8],.06,.055),a(4)+i*.075,.35)
for k in range(17,20):
    q=k*np.pi/8
    if a(4)<q<w(4,4): P(thud(.32),q)
P(horn([33,40],.6,.24),w(4,5)); P(pop(.25,.8),a(5)+.55)
P(slide(98,74,.32,.13),a(6)); P(boom(.5),a(6)+.32); P(wind(1.2,.12),a(6)); P(whoosh(.35,.3),a(7)-.1)
for i in range(14): P(blip([57,61,64,69,73,76,81][i%7]+(12 if i>6 else 0),.045,.06),w(7,2)+i*.62/14)
P(ding(93,.26),w(7,2)+.62); P(whoosh(.45,.28),a(8))
for i in range(12): P(pop(.09,1+.05*i),a(8)+i*.045,rng.uniform(-.6,.6))
P(ding(97,.2),a(8)+.55)
for k in range(3): P(thud(.38),a(9)+.12+.4*k,.2)
P(pop(.2),w(9,5)); P(chime([88,95],.26,.09),w(9,7)); P(horn([57,61,64,69],1.0,.13),w(9,9)+.02); P(ding(81,.14,1.4),w(9,11))
P(slide(70,88,.55,.10),a(10)); P(whoosh(.7,.3),w(10,4)-.1); P(squeak(.16),w(10,4)+.05); P(squeak(.14,1.2),w(10,4)+.35)
P(wind(1.7,.3),a(11)); P(slide(52,76,1.0,.09),a(11)+.12); P(pop(.34,.7),a(11)+1.12); P(shh(.25,.1),a(11)+1.1)
for k in range(56,68):
    q=k*np.pi/9.5
    if a(12)<q<a(14): P(squeak(.075 if q<a(13) else .05,1+.12*(k%2)),q,.25*(-1)**k)
P(whoosh(.3,.22),w(12,4)); P(slide(86,72,.8,.10),a(14)+.05); P(ding(100,.10,.5),a(14)+.9); P(scratch(.36),stop1-.05)
for i in range(10): P(knock(.24),a(16)+.12+i*.045,.7*(-1)**i); P(pop(.12,1+.06*i),a(16)+.2+i*.045,.7*(-1)**(i+1))
P(whoosh(.25,.2),a(17)); P(shh(.5,.17),a(17)+1.0); P(chime([92,96],.14,.07),a(18)-.2); P(pop(.3,.7),a(18)+.42); P(whoosh(.25,.16),a(19)-.24)
for i in range(6): P(shh(.16,.07),a(19)+.25+i*.13,.6*(-1)**i); P(pop(.12,.9+.1*i),a(19)+.25+i*.13,.6*(-1)**(i+1))
P(whoosh(.3,.24),a(20)-.27); P(slide(60,72,.18,.14),a(20)+.2); P(ding(96,.16,.6),w(20,3))
P(pop(.16,1.6),w(20,6)+.35)
t=T(.8); cr=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*26*t)>.1)*((t%.27)<.17); P(cr*.05,S[20]['t1']+.03,.4)
P(engine(a(23)-a(21),.15),a(21)); P(horn([69,73],.11,.16),a(21)+.03); P(horn([69,73],.16,.16),a(21)+.2); P(pop(.2,.8),w(21,6)+.45); P(whoosh(.4,.25),a(22)-.12)
P(engine(w(23,6)-a(23),.05),a(23)); 
for i in range(3): P(whoosh(.2,.05),a(23)+i*.173,.7*(-1)**i)
P(horn([63,66,70,75],.36,.30),S[23]['t1']+.0,.15)
for i in range(9): P(thud(.06),w(23,6)+.12+i*.11)
P(wind(1.2,.14),a(24)); P(boom(.68),w(24,5)+.03); P(knock(.4),w(24,5)+.05); P(wind(1.4,.10),a(25))
for i in range(26): P(bp(nz(240),2200,6000)*np.exp(-np.arange(240)/50)*.13,a(25)+.05+i*.046,.4*(-1)**i)
P(engine(1.0,.24),a(26)); P(screech(.38,.10),a(26)+.02); P(whoosh(.55,.4),a(26)+.3,.4); P(boom(.45),a(26)+1.13)
for i in range(8): P(bp(nz(1200),2500,8000)*np.exp(-np.arange(1200)/130)*.3,a(26)+i*.14)
for i in range(7): P(gtr([57,60,57,61,58,62,59][i]+12,.09,.2),a(27)+.05+i*.2,.3*(-1)**i)
P(pop(.3,.8),a(28)+.12); P(chime([81,85,88,93],.15,.07),a(28)+.2); P(pop(.22,.6),a(28)+.62); P(whoosh(.35,.2),a(29)-.36); P(chime([85,90,93],.13,.05),w(29,3)+.02)
P(slide(69,45,.5,.12),stop3); P(pop(.10,1.7),S[29]['t1']+.3); P(pop(.10,1.7),S[29]['t1']+.54)
P(ding(88,.34,1.0),a(30)+.0); P(ding(84,.3,1.2),a(30)+.13); t=T(.8); P(nm(lp(nz(len(t)),500)*np.sin(np.pi*t/.8),.2),a(30)+.12)
# the crowd
room=np.zeros((2,N)); R=lambda n:wavfile.read(n)[1].astype(np.float32)/32768
def vox(p,semi): x=R(p); q=2**(semi/12); return nm(resample_poly(x,200,max(1,int(100*q))),1)
for j,p in enumerate(sorted(glob.glob(W+'crowd/[ab][fm]_*.wav'))*3):
    x=vox(p,rng.uniform(-1.5,3.5)); on=np.argmax(np.abs(x)>.06); put(room,x[on:],S[31]['t0']-.03+rng.uniform(0,.07),rng.uniform(-.9,.9),.10)
yy=sorted(glob.glob(W+'crowd/yay*.wav'))+sorted(glob.glob(W+'crowd/woo*.wav'))
for j in range(70):
    x=vox(yy[j%len(yy)],rng.uniform(-2,5)); put(room,x,S[31]['t0']+.5+abs(rng.normal(0,.75)),rng.uniform(-.95,.95),.055)
for c in (0,1):                                                              # small hall reverb
    ir=nz(int(.7*SR))*np.exp(-np.arange(int(.7*SR))/SR*7); from_=np.fft.irfft(np.fft.rfft(room[c],N+len(ir))*np.fft.rfft(ir,N+len(ir)))[:N]; room[c]+=from_*.018
fx+=room*1.15
P(boom(.5),S[31]['t0']-.02); 
for q,p_ in((.02,-.6),(.12,.6),(.34,-.3)): P(horn([79 if q<.1 else 82],.5,.13),S[31]['t0']+q,p_)
for i in range(4): P(chime([88+i*2,95+i*2],.17,.04),a(33)+i*(a(34)-a(33))/4+.1)
P(slide(76,70,.4,.06),a(34)+.05); P(chime([81,85,88,93],.18,.06),a(34)+.42); P(whoosh(.3,.25),a(35)); P(pop(.26),a(35)+.3)
for i,m in enumerate([69,73,76,81,85,88]): P(blip(m,.07,.09),w(35,6)+i*.065)
P(whoosh(.25,.2),a(36)-.03); P(shh(.4,.15),w(36,3)+.05)
for i in range(int((bang+.1-a(37))/.075)): P(blip(G[i%8],.06,.05),a(37)+i*.075,.35)
for k in range(4): P(knock(.75),bang+.14+k*.2856)
# ------------------------------------------------ mix
hum=lp(nz(N),380); hum=hp(hum,70); hum*=.0035/np.sqrt((hum**2).mean()); fx+=hum      # faint room tone so the comic stops are not dead digital silence
sr,v=wavfile.read(W+'voice.wav'); v=v.astype(np.float32)/32768; v=np.pad(v,(0,max(0,N-len(v))))[:N]
lift=np.ones(N); lift[int((S[23]['words'][4]['t0']-.03)*SR):int((S[23]['words'][7]['t1'])*SR)]=1.0; v=v*uniform_filter1d(lift,int(.05*SR)); env=np.sqrt(np.convolve(v**2,np.ones(3600)/3600,'same')); act=np.clip(env/.05,0,1); act=np.convolve(act,np.ones(19200)/19200,'same')
vr=np.sqrt((v[env>.03]**2).mean()); mr=np.sqrt((music[:,np.abs(music).sum(0)>.01]**2).mean())
tun=np.ones(N); tun[int(a(23)*SR):int((S[23]['t1']-.05)*SR)]=.58; tun=uniform_filter1d(tun,int(.12*SR)); music*=tun*vr*10**(-6.4/20)/mr; mg=1-.30*act
i=int((bang+.12)*SR); mu=np.stack([lp(m,520) for m in music]); music[:,i:]=mu[:,i:]*.9                      # "keep it down": the music goes muffled
g=1-.38*act; mix=music*mg+fx*.82*g+v[None]*.98
mix=np.stack([hp(m,32) for m in mix]); mix/=np.sqrt((mix**2).mean())/10**(-15.8/20)
# soft limiter
pk=np.abs(mix).max(0); L=480; from scipy.ndimage import maximum_filter1d,uniform_filter1d
gr=np.minimum(1,.93/np.maximum(maximum_filter1d(pk,L*2),1e-6)); HOT=[(round(i/SR,2),round(float(gr[i]),2)) for i in range(0,N,SR//10) if gr[i]<.8]; print('limited moments',HOT[:20],len(HOT),'of',N//(SR//10)); mix*=uniform_filter1d(gr,L); mix=np.clip(mix,-.97,.97)
n=int(.03*SR); mix[:,-n:]*=np.linspace(1,0,n)
wavfile.write(W+'mix.wav',SR,(mix.T*.83*32767).astype(np.int16)); mm=music*mg+fx*.82*g
wavfile.write(W+'music.wav',SR,(np.clip(mm.T/np.abs(mm).max()*.8,-1,1)*32767).astype(np.int16))
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1); sp=env>.03
print('voice',db(v[sp]),'music while talking',db((music*mg)[:,sp]),'fx while talking',db((fx*.82*g)[:,sp]),'min limiter gain',round(float(gr.min()),2))
