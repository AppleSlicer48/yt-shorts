import glob
from PIL import Image,ImageDraw
g={}
for f in sorted(glob.glob('st/*.jpg')): g.setdefault(f[3:].rsplit('_',1)[0],[]).append(f)
it=list(g.items());w,h=186,330
for k in range(0,len(it),6):
    s=Image.new('RGB',(w*8+12,(h+14)*3));d=ImageDraw.Draw(s)
    for i,(n,fs) in enumerate(it[k:k+6]):
        x0=(i%2)*(w*4+12);y0=i//2*(h+14);d.text((x0+4,y0+1),n,fill='#fff')
        for j,f in enumerate(fs): s.paste(Image.open(f).resize((w,h)),(x0+j*w,y0+14))
    s.save(f'strip{k//6}.jpg',quality=86)
print((len(it)+5)//6)
