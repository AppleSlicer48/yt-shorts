import sys,glob
from PIL import Image,ImageDraw
fs=sorted(glob.glob('st/*.jpg')) if len(sys.argv)<3 else sys.argv[2:]
n=int(sys.argv[1]);
for k in range(0,len(fs),n):
    f=fs[k:k+n];w,h=300,533;c=5 if n>8 else 4;s=Image.new('RGB',(w*c,(h+16)*((len(f)+c-1)//c)))
    d=ImageDraw.Draw(s)
    for i,p in enumerate(f):
        s.paste(Image.open(p).resize((w,h)),(i%c*w,i//c*(h+16)+16));d.text((i%c*w+4,i//c*(h+16)+2),p[3:-4],fill='#fff')
    s.save(f'sheet{k//n}.jpg',quality=88);print(f'sheet{k//n}.jpg',len(f))
