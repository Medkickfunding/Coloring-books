import cv2, numpy as np, cairosvg, io
from PIL import Image, ImageFilter
im=cv2.imread('front_cover_canva.png'); H,W=im.shape[:2]
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int); h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
b,g,r=[im[...,i].astype(int) for i in range(3)]
pink=(r>200)&(g<190)&(b>130)&(r-g>50)
purple=(v<170)&((h>120)|(h<10))&(s>40)
m=(pink|purple)
box=np.zeros_like(m); box[50:900,60:2490]=True; m=m&box
m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
m=cv2.dilate(m,np.ones((45,45),np.uint8))
cv2.rectangle(m,(590,62),(1950,248),1,-1)
small=cv2.resize(im,(W//4,H//4)); ms=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_NEAREST)
inp=cv2.inpaint(small,ms,9,cv2.INPAINT_TELEA)
inp=cv2.GaussianBlur(inp,(0,0),3)
up=cv2.resize(inp,(W,H),interpolation=cv2.INTER_CUBIC)
mf=cv2.GaussianBlur(m.astype(np.float32),(0,0),6)[...,None]
base=(im*(1-mf)+up*mf).astype(np.uint8)
base=Image.fromarray(cv2.cvtColor(base,cv2.COLOR_BGR2RGB))
base.crop((0,0,W,950)).resize((1275,475)).save('/tmp/inp.png')
base.save('/tmp/front_clean.png')
