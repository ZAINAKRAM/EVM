import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
from rembg import remove, new_session
SRC="/home/user/EVM/Raw/photos/hi/"; OUT="/home/user/EVM/Raw/cutouts/"
import os; os.makedirs(OUT,exist_ok=True)
def tight(im, pad=8):
    a=np.array(im.split()[-1]); ys,xs=np.where(a>12)
    return im.crop((max(0,xs.min()-pad),max(0,ys.min()-pad),min(im.width,xs.max()+pad),min(im.height,ys.max()+pad)))
def clean_alpha(im):
    r,g,b,a=im.split(); a=a.point(lambda v: 0 if v<18 else (255 if v>235 else v))
    return Image.merge("RGBA",(r,g,b,a))
sess=new_session("isnet-general-use")
def rb(name,out):
    im=Image.open(SRC+name).convert("RGB")
    res=remove(im, session=sess, alpha_matting=True, alpha_matting_foreground_threshold=240, alpha_matting_background_threshold=15, alpha_matting_erode_size=8)
    res=tight(clean_alpha(res)); res.save(OUT+out); print(out,res.size)
def card(name,out):
    # flat object on a plain background: cut by its edges, not by AI matting
    im=Image.open(SRC+name).convert("RGB"); a=np.asarray(im).astype(int)
    corners=np.concatenate([a[:20,:20].reshape(-1,3),a[:20,-20:].reshape(-1,3),a[-20:,:20].reshape(-1,3),a[-20:,-20:].reshape(-1,3)])
    bg=np.median(corners,0); d=np.abs(a-bg).sum(2)
    mask=d>40
    rows=np.where(mask.mean(1)>0.5)[0]; cols=np.where(mask.mean(0)>0.5)[0]
    y0,y1,x0,x1=rows.min(),rows.max(),cols.min(),cols.max()
    inset=6; c=im.crop((x0+inset,y0+inset,x1-inset,y1-inset))
    r=int(c.width*0.06); m=Image.new("L",(c.width*4,c.height*4),0)
    ImageDraw.Draw(m).rounded_rectangle((0,0,c.width*4-1,c.height*4-1),r*4,fill=255)
    m=m.resize(c.size,Image.LANCZOS); c=c.convert("RGBA"); c.putalpha(m); c.save(OUT+out); print(out,c.size,"bg",bg)
def prop(name,out,box):
    im=Image.open(SRC+name).convert("RGB").crop(box).convert("RGBA")
    m=Image.new("L",im.size,0); ImageDraw.Draw(m).ellipse((im.width*0.06,im.height*0.06,im.width*0.94,im.height*0.94),fill=255)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(im.width*0.06))); im.save(OUT+out); print(out,im.size)
jobs=sys.argv[1:] or ["server","tpu3","tpu4","gpu","cards","chips"]
if "server" in jobs: rb("blade_supermicro.jpg","server.png")
if "tpu3" in jobs: rb("tpu_v3.jpg","tpu3.png")
if "tpu4" in jobs: rb("tpu_v4.png","tpu4.png")
if "gpu" in jobs: rb("gpu_pny5060.jpg","gpu.png")
if "cards" in jobs:
    for k,n in [("king","card_king1853.jpg"),("queen","card_queen1853.jpg"),("jack","card_jack1853.jpg"),("ace","card_ace1853.jpg")]: card(n,k+".png")
if "chips" in jobs: prop("chips_cc0.jpg","chips.png",(0,520,1150,1440))
