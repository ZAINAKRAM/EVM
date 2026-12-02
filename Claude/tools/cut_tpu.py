import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SRC="/home/user/EVM/Raw/photos/hi/"; OUT="/home/user/EVM/Raw/cutouts/"
def hull(pts):
    pts=sorted(set(map(tuple,pts)))
    def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for p in pts:
        while len(lo)>=2 and cross(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up)>=2 and cross(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
# TPU v3: board fills the frame -> cut by its edges (convex hull of the blue PCB)
im=Image.open(SRC+"tpu_v3.jpg").convert("RGB"); a=np.asarray(im).astype(int)
r,g,b=a[...,0],a[...,1],a[...,2]
blue=(b-r>45)&(b>90)
ys,xs=np.where(blue[::4,::4]); pts=np.stack([xs*4,ys*4],1)
# drop sparse outliers: keep points whose row/col has decent density
H=hull(pts)
m=Image.new("L",im.size,0); ImageDraw.Draw(m).polygon(H,fill=255); m=m.filter(ImageFilter.GaussianBlur(1.2))
o=im.convert("RGBA"); o.putalpha(m); o=o.crop(o.getbbox()); o.save(OUT+"tpu3.png"); print("tpu3",o.size,len(H))
# TPU v4: trim the long cable on the left
t=Image.open(OUT+"tpu4.png"); w,h=t.size; t=t.crop((int(w*0.27),0,w,h)); t=t.crop(t.getbbox()); t.save(OUT+"tpu4.png"); print("tpu4",t.size)
