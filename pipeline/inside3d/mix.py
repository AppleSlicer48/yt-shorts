import json,re,sys,numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d,maximum_filter1d
from scipy.signal import butter,sosfilt,resample_poly,lfilter
SR=48000; W='/home/claude/cw/www/'; PIPE='/home/claude/yt-shorts/pipeline/'; sys.path.insert(0,PIPE)
TL=json.load(open(W+'timeline.json')); S=TL['sentences']; N=int(round(TL['total']*30)/30*SR); rng=np.random.default_rng(5)
a=lambda i:S[i]['t0']-.06 if i else 0
w=lambda i,k:S[i]['words'][k]['t0']-.04
f=lambda x,lo,hi,t,o=2:sosfilt(butter(o,[lo,hi] if t=='bp' else (lo or hi),t,fs=SR,output='sos'),x)
bp=lambda x,lo,hi,o=2:f(x,lo,hi,'bp',o); lp=lambda x,c,o=2:f(x,None,c,'lp',o); hp=lambda x,c,o=2:f(x,c,None,'hp',o)
nz=lambda n:rng.uniform(-1,1,n); T=lambda d:np.arange(int(d*SR))/SR; nm=lambda x,g:x/(np.abs(x).max()+1e-9)*g
hz=lambda m:440*2**((m-69)/12)
src=open(PIPE+'blocky3d/mix.py').read(); exec(src[src.index('def put('):src.index('# ---',src.index('def put('))]); exec(src[src.index('def whoosh('):src.index('P=lambda')])
fx=np.zeros((2,N)); P=lambda x,t,pan=0:put(fx,x,t,pan)
# music: the channel's mystery bed, then a lazy lounge loop for the last joke
from music_styles import make_music
t=np.arange(N)/SR; mus=nm(make_music('mystery',N,SR,t,lp,hp,bp,nz,nm,rng),1); lo=nm(make_music('lofi',N,SR,t,lp,hp,bp,nz,nm,rng),1)
cut=a(15)-.02; r2=a(16)-.10; g1=np.where(t<cut,1,0.); g2=np.where(t>=r2,1,0.); lo=np.roll(lo,int(r2*SR)); music=mus*uniform_filter1d(g1,int(.05*SR))+lo*uniform_filter1d(g2,int(.03*SR))*1.05
b=60/92; kick=lambda: nm(np.sin(2*np.pi*(46*T(.25)+60*(1-np.exp(-T(.25)*34))/34))*np.exp(-T(.25)*13),1); hat=lambda: hp(nz(int(.04*SR)),7000)*np.exp(-np.arange(int(.04*SR))/SR*80)
beat=np.zeros(N)
def pl(x,tt,g):
    i=int(tt*SR); n=min(len(x),N-i)
    if n>0: beat[i:i+n]+=x[:n]*g
k=0
while k*b<cut-.1:
    pl(kick(),k*b,.34 if k%2==0 else .16); pl(hat(),(k+.5)*b,.10); pl(hat(),(k+.75)*b,.045); k+=1
music+=beat
# effects of our own
def motor(d,g=.1,p=1): t=T(d); s=sum(np.sin(2*np.pi*q*p*t+np.sin(2*np.pi*7*t)*.3)/k for k,q in((1,118),(2,236),(3,354),(4,710))); return nm((lp(s,900)+.25*bp(nz(len(t)),800,2600))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.07),g)
def hum(d,g=.12): t=T(d); s=np.tanh(2*np.sin(2*np.pi*60*t))+.6*np.sin(2*np.pi*120*t)+.25*np.sin(2*np.pi*240*t); return nm(s*(1+.25*np.sin(2*np.pi*9*t))*np.minimum(1,t/.12)*np.minimum(1,(d-t)/.1),g)
def clank(g=.5,p=1): t=T(.55); return nm(sum(q*np.sin(2*np.pi*f_*p*t)*np.exp(-t*k) for f_,q,k in((523,1,9),(1187,.8,12),(1810,.6,15),(2870,.5,20),(4210,.35,28)))+bp(nz(len(t)),900,6000)*np.exp(-t*60)*1.2+.9*np.sin(2*np.pi*90*t)*np.exp(-t*22),g)
def click(g=.2,p=1): t=T(.035); return nm(bp(nz(len(t)),1800*p,6500)*np.exp(-t*170)+.6*np.sin(2*np.pi*900*p*t)*np.exp(-t*120),g)
def plush(g=.35): t=T(.3); return nm(lp(nz(len(t)),520)*np.exp(-t*17)+.8*np.sin(2*np.pi*(70*t+30*(1-np.exp(-t*25))/25))*np.exp(-t*15),g)
def drip(g=.16,p=1): t=T(.12); fr=(420+900*(t/.12)**2)*p; return nm(np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*24)*np.minimum(1,t/.004),g)
def aww(g=.14): return nm(np.concatenate([slide(m,m-.6,.2 if i<3 else .55,1) for i,m in enumerate((63,62,61,60))]),g)
# 0 hook
P(motor(1.3,.10),0,.3); P(click(.25),w(0,5)-.02,.3); P(slide(84,60,.55,.11),w(0,5)+.12,.2); P(whoosh(.45,.18),w(0,5)+.25)
h=w(0,8); P(clank(.30,1.25),h+.13,-.2); P(pop(.16,.8),h+.2,-.1); P(plush(.42),h+.14+.62,.3); P(plush(.2),h+.14+.92,.3)
# 1-2
th=S[1]['words'][4]['t0']; P(thud(.40),th-.01); P(knock(.22),th-.01)
P(whoosh(.75,.26),a(2)+.05); P(clank(.26,1.4),w(2,4)+.02); P(whoosh(.35,.30),w(2,4)+.08,.4); P(click(.25),w(2,4)-.02)
# 3
P(pop(.20,1.1),a(3)+.35,.4); P(ding(88,.10,.8),a(3)+.36,.4); P(whoosh(.45,.26),w(3,6)+.05,-.4); P(pop(.2,.9),w(3,6)+.55,-.4); P(ding(81,.12,.9),w(3,6)+.56,-.4)
# 4 power on
P(click(.35,.7),a(4)+.05); 
for i in range(5): P(blip(69+i*3,.05,.045),a(4)+.12+i*.13,.2*(-1)**i)
P(hum(a(6)-a(4)-.45,.10),a(4)+.4); P(horn([38,45],.7,.10),w(4,4)); 
for i in range(7): P(click(.20,1.2+.1*i),w(4,4)+.18+i*.07+.3,.6*(-1)**i); P(ding(93+i,.05,.3),w(4,4)+.18+i*.07+.3,.6*(-1)**i)
# 5 yank and snap
y=S[5]['words'][2]['t0']+.05; P(whoosh(.22,.32),y-.08); P(clank(.42,.8),y+.10); sn=S[5]['words'][9]['t0']; P(whoosh(.3,.26),sn-.2); P(clank(.62,1.0),sn+.09); P(boom(.40),sn+.09)
# 6-7
p6=S[6]['words'][1]['t0']; P(slide(62,79,.38,.10),p6); P(squeak(.13,.9),S[6]['words'][2]['t0']+.02); P(ding(91,.12,.7),p6+.4)
p7=S[7]['words'][1]['t0']; P(slide(76,55,.5,.10),p7); bt=w(7,2)
for i in range(6): P(drip(.12,.9+.13*(i%3)),bt+.1+i*.17,.5*(-1)**i)
P(slide(80,56,.65,.10),bt+.42); P(plush(.22),bt+1.12)
# 8
P(pop(.22,.7),a(8)+.08); 
for i in range(8): P(click(.18,1),w(8,4)+.07+i*.055,-.2); 
for i in range(9): P(click(.18,.8),w(8,4)+.76+i*.055,.2)
P(ding(96,.09,.5),w(8,4)+.55,-.2); P(ding(72,.12,.6),w(8,4)+1.27,.2)
# 9-11
g9=S[9]['words'][3]['t0']; P(motor(g9-a(9)-.03,.12),a(9)); P(clank(.42,1.05),g9+.02); P(plush(.35),g9+.02); P(motor(a(11)-g9-.45,.09,1.2),g9+.3); P(slide(74,58,.5,.07),a(10)+.2)
s11=S[11]['words'][3]['t0']; P(click(.26),s11-.06); P(slide(84,58,.55,.12),s11); P(horn([50,51,56],.9,.09),w(11,5)); P(plush(.40),w(11,5)+.5,.2)
# 12 the win
P(chime([76,81,85,88,93],.20,.06),a(12)+.05); P(motor(2.1,.07,1.3),a(12)+.15)
for i in range(6): P(ding(93+[0,4,7,12,7,4][i],.06,.5),a(12)+.5+i*.28,.6*(-1)**i)
v=w(12,8); P(horn([57,61,64,69],.8,.12),v+.0); P(chime([81,85,88,93,97],.18,.045),v+.05); 
for i in range(10): P(pop(.09,.8+.08*i),v+.03+i*.05,rng.uniform(-.8,.8))
# 13 nine of ten let go
for i in range(10): P(pop(.09,.8+.05*i),a(13)+.02*i,.5*(-1)**(i+1))
for i in range(10):
    if i==7: continue
    d=.55+((i*7)%10)*.15; P(click(.17,1.1),a(13)+d-.05,.5*(-1)**(i+1)); P(slide(79,64,.26,.045),a(13)+d,.5*(-1)**(i+1))
P(chime([88,93,97,100],.2,.055),S[13]['words'][8]['t0']-.3,.3)
# 14-16
tn=S[14]['words'][3]['t0']; P(shh(.35,.09),a(14)+.1,.6)
for i in range(13): P(click(.22,.75),tn+.06+i*.058,.1)
P(slide(60,48,.8,.07),tn+.05); P(scratch(.24),cut-.03); P(pop(.20,.6),a(15)+.05); P(knock(.12),a(15)+.27)
lf=S[16]['t1']-a(16)+.18+a(16); P(motor(.55,.09),lf-.62); P(clank(.40,1.05),lf+.03); P(aww(.13),lf+.18); P(motor(1.0,.08,1.2),lf+.1)
# ---- mix
fx+=hp(lp(nz(N),380),70)*.0
sr,v=wavfile.read(W+'voice.wav'); v=v.astype(np.float32)/32768; v=np.pad(v,(0,max(0,N-len(v))))[:N]
env=np.sqrt(np.convolve(v**2,np.ones(3600)/3600,'same')); act=np.clip(env/.05,0,1); act=np.convolve(act,np.ones(14400)/14400,'same')
vr=np.sqrt((v[env>.03]**2).mean()); mr=np.sqrt((music[np.abs(music)>.01]**2).mean()); music*=vr*10**(-9.0/20)/mr
d=int(.013*SR); m2=np.stack([music,np.r_[np.zeros(d),music[:-d]]*.9]); g=1-.42*act; mix=m2*(1-.28*act)+fx*.85*g+v[None]
mix=np.stack([hp(m,32) for m in mix]); mix/=np.sqrt((mix**2).mean())/10**(-15.4/20)
pk=np.abs(mix).max(0); gr=np.minimum(1,.93/np.maximum(maximum_filter1d(pk,960),1e-6)); mix*=uniform_filter1d(gr,480); mix=np.clip(mix,-.97,.97); n=int(.03*SR); mix[:,-n:]*=np.linspace(1,0,n)
wavfile.write(W+'mix.wav',SR,(mix.T*.87*32767).astype(np.int16))
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1); sp=env>.03; print('voice',db(v[sp]),'music under voice',db((m2*(1-.28*act))[:,sp]),'fx under voice',db((fx*.85*g)[:,sp]),'min limiter',round(float(gr.min()),2))
