"""Contact sheet of the middle of every camera shot: python3 sheet.py 0,1,2 -> out/sheet_X.png"""
import os,sys
os.environ.setdefault('VDIR','/home/claude/vid4'); os.environ.setdefault('VMOD','mc_scenes')
import render_v as R
from PIL import Image
for i in map(int,sys.argv[1].split(',')):
    sc,f0,f1=R.make_scene(i); pl=sc.plate(); ts=[s[0] for s in sc.shots()]+[sc.dur]
    fr=[]
    for a,b in zip(ts,ts[1:]):
        for q in ((.12,.8) if len(sys.argv)>2 else (.55,)):
            f=min(f1-1,f0+int((a+(b-a)*q)*30+.5)); fr.append(R.frame_at(sc,pl,f0,f).resize((360,640)))
    n=5; h=-(-len(fr)//n); S=Image.new('RGB',(n*360,h*640))
    for k,x in enumerate(fr): S.paste(x,(k%n*360,k//n*640))
    S.save(f'out/sheet_{i}.png'); print(i,len(fr),[round(b-a,2) for a,b in zip(ts,ts[1:])],flush=True)
