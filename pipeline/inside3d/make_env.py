import numpy as np,json
from scipy.io import wavfile
sr,a=wavfile.read('/home/claude/cw/www/voice.wav');a=a/32768.;n=sr//30
e=np.array([np.sqrt((a[i*n:(i+1)*n]**2).mean()) for i in range(len(a)//n)]);e=np.clip(e/np.percentile(e[e>.02],90),0,1)
json.dump([round(float(v),3) for v in e]+[0]*10,open('/home/claude/cw/www/env.json','w'))
