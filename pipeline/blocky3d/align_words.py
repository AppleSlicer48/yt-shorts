# Free word times when the ElevenLabs result has no "words" list.
# usage: python3 align_words.py S.json   -> words.json (then: python3 voice_eleven.py build words.json)
# needs: pip install sherpa-onnx, and in /home/claude/dl the model folder from
# https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-ctc-en-conformer-medium.tar.bz2
import json,re,sys,subprocess,difflib,numpy as np,sherpa_onnx
from scipy.io import wavfile
W='/home/claude/wt/';D='/home/claude/dl/sherpa-onnx-nemo-ctc-en-conformer-medium/'
m=json.load(open(sys.argv[1]));M=m['media'][0]
subprocess.run(['curl','-sSf','-m','90','--retry','2','-o',W+'adam.mp3',M['url']],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',W+'adam.mp3','-ac','1','-ar','16000',W+'a16.wav'],check=True)
x=wavfile.read(W+'a16.wav')[1].astype(np.float32)/32768
r=sherpa_onnx.OfflineRecognizer.from_nemo_ctc(D+'model.onnx',D+'tokens.txt');s=r.create_stream();s.accept_waveform(16000,x);r.decode_stream(s)
d={};exec(open('/home/claude/vid4/script_data.py').read(),d)
nm=lambda q:re.sub('[^a-z]','',q.lower())
# compare letter by letter: every script letter gets the time of the matching heard letter
sc=[];own=[];flat=[(w,sp) for S in d['SENTENCES'] for w,sp in S]
for i,(w,sp) in enumerate(flat):
    for c in nm(sp): sc.append(c);own.append(i)
he=[];tm=[];tk=list(zip(s.result.tokens,s.result.timestamps))
for j,(t,a) in enumerate(tk):
    b=tk[j+1][1] if j+1<len(tk) else a+.3; b=min(b,a+.3); q=nm(t)
    for k,c in enumerate(q): he.append(c);tm.append(a+(b-a)*k/len(q))
T0=[None]*len(flat);T1=[None]*len(flat)
for a,b,n in difflib.SequenceMatcher(None,sc,he,autojunk=False).get_matching_blocks():
    for k in range(n):
        i=own[a+k]; t=tm[b+k]
        if T0[i] is None: T0[i]=t
        T1[i]=t
miss=[(i,flat[i][0]) for i in range(len(flat)) if T0[i] is None]; print('not heard:',miss)
for i,_ in miss: T0[i]=(T1[i-1]+.12); T1[i]=T0[i]+.1
M['words']=[{'type':'word','text':w,'start':max(0,T0[i]-.05),'end':min(T1[i]+.22,T0[i+1]-.05 if i+1<len(flat) else 1e9)} for i,(w,_) in enumerate(flat)]
o=sys.argv[1].rsplit('.',1)[0].split('/')[-1]; json.dump(m,open(W+'words.json','w')); print('wrote',W+'words.json',s.result.text)
