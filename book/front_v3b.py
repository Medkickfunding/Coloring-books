import os
import cairosvg, io, html
from PIL import Image, ImageFilter
from fontTools.ttLib import TTFont
F=TTFont(os.path.expanduser('~/.fonts/')+'Fredoka-Bold.ttf'); UPM=F['head'].unitsPerEm; CM=F.getBestCmap(); HM=F['hmtx']
CAP=F['OS/2'].sCapHeight
def adv(t,ls=0): return sum(HM[CM[ord(c)]][0] for c in t)/UPM + ls*(len(t)-1)
W,H=2550,3300
base=Image.open('/tmp/front_clean.png').convert('RGBA')
PUR='#4b064d'
def text(t,cx,base_y,size,fill,strokes,ls=0.02,extra=''):
    a=f'x="{cx}" y="{base_y}" text-anchor="middle" font-family="Fredoka" font-size="{size}" letter-spacing="{ls*size:.1f}" {extra}'
    out=''
    for col,w in strokes:
        out+=f'<text {a} fill="{col}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" paint-order="stroke">{html.escape(t)}</text>'
    out+=f'<text {a} fill="{fill}">{html.escape(t)}</text>'
    return out
def pill(cx,cy,w,h,label,size):
    x,y=cx-w/2,cy-h/2; r=h/2
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#FFE066" stroke="{PUR}" stroke-width="9"/>'
    s+=f'<rect x="{x+16}" y="{y+16}" width="{w-32}" height="{h-32}" rx="{r-16}" fill="none" stroke="#E0A800" stroke-width="5" stroke-dasharray="16 12"/>'
    s+=text(label,cx,cy+size*CAP/UPM/2,size,PUR,[],ls=0.04)
    return s
# title
T='BABY ANIMALS'; ls=0.03
size=2330/adv(T,ls)
cap=size*CAP/UPM*1.18; ty=310+cap
grad='<defs><linearGradient id="pk" x1="0" y1="0" x2="0" y2="1"><stop offset="0.1" stop-color="#FFC6DD"/><stop offset="0.9" stop-color="#FF5C9D"/></linearGradient></defs>'
title=''
title_fill=text(T,W/2,ty,size,'#000',[],ls,extra=f'transform="translate(0 {ty}) scale(1 1.18) translate(0 {-ty})"')
sub='My Magical Coloring Book'
ss=2000/adv(sub,0.01); ss=min(ss,150)
subt=text(sub,W/2,ty+0.16*size+ss*0.95,ss,PUR,[('#ffffff',0.16*ss)],0.01)
p1=pill(W/2,150,1000,150,'21 MAGICAL PAGES',78)
p2=pill(115+330,3080,660,150,'AGES 3-5',84)
def svg(body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{grad}{body}</svg>'
import numpy as np, cv2
from scipy import ndimage as ndi
A=np.array(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg(title_fill).encode()))).split()[3]).astype(np.float32)/255
Ab=A>0.5; Fh=ndi.binary_fill_holes(Ab); cnt=Fh&~Ab
def disk(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
white=cv2.dilate(Fh.astype(np.uint8),disk(20)).astype(bool)
purp=cv2.dilate(Fh.astype(np.uint8),disk(36)).astype(bool)
rim=cv2.dilate(Ab.astype(np.uint8),disk(7)).astype(bool)&cnt
def soft(m,s=1.2): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
lay=np.zeros((H,W,4),np.float32)
def put(mask_a,rgb):
    a=mask_a[...,None]; lay[...,:3]=lay[...,:3]*(1-a)+np.array(rgb,np.float32)*a; lay[...,3:]=lay[...,3:]*(1-a)+a
put(soft(purp),(75,6,77)); put(soft(white&~cnt),(255,255,255))
# counters show background again
put(soft(cnt),(255,255,255))
ys=np.linspace(0,1,H)[:,None]; y0,y1=np.where(Ab.any(1))[0][[0,-1]]
t=np.clip((np.arange(H)-y0)/(y1-y0),0,1)[:,None,None]
grad=np.array((255,198,221),np.float32)*(1-t)+np.array((255,92,157),np.float32)*t
a=A[...,None]; lay[...,:3]=lay[...,:3]*(1-a)+grad*a; lay[...,3:]=np.maximum(lay[...,3:],a)
hi=Ab&~np.roll(Ab,26,axis=0); hi=cv2.erode(hi.astype(np.uint8),disk(6)).astype(bool)
ha=cv2.GaussianBlur(hi.astype(np.float32),(0,0),5)*0.75*A
lay[...,:3]=lay[...,:3]*(1-ha[...,None])+255*ha[...,None]
TL=Image.fromarray((lay*np.array([1,1,1,255],np.float32)).clip(0,255).astype(np.uint8),'RGBA')
sha=soft(purp,1); shadow=Image.fromarray((sha*255).astype(np.uint8))
pil_sh=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg(p1+p2).encode()))).split()[3]
shadow=Image.fromarray(np.maximum(np.array(shadow),np.array(pil_sh)))
sh=Image.new('RGBA',(W,H),(60,0,70,0)); sh.putalpha(shadow.filter(ImageFilter.GaussianBlur(18)).point(lambda a:int(a*0.45)))
base.alpha_composite(sh,(10,22))
over=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg(title+subt+p1+p2).encode()))).convert('RGBA')
base.alpha_composite(TL)
base.alpha_composite(over)
base.convert('RGB').save('front_v3.png')
base.convert('RGB').resize((850,1100)).save('/tmp/fv3.png')
base.convert('RGB').crop((0,0,W,1000)).resize((1275,500)).save('/tmp/fv3top.png')
print(size,cap,ty)
