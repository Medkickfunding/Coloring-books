import cv2, numpy as np
old=cv2.imread('raw/stegosaurus.webp',0); new=cv2.imread('new/stegosaurus.webp',0)
for sl in [(slice(30,78),slice(0,1024)),(slice(950,1000),slice(0,1024)),(slice(0,1024),slice(30,76)),(slice(0,1024),slice(958,1000))]: old[sl]=255
m=np.zeros_like(old); m[30:470,515:1000]=255
cv2.fillPoly(m,[np.array([[812,318],[868,318],[935,470],[858,470]],np.int32)],0)
old[m>0]=255
def paste(im,cut):
    crop=new[55:425,460:1000].copy(); crop[cut-55:,690-460:800-460]=255
    s=0.72; c=cv2.resize(crop,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    ox,oy=int(825-(735-460)*s),int(300-(245-55)*s); h,w=c.shape; w=min(w,1024-ox); c=c[:,:w]
    im[oy:oy+h,ox:ox+w]=np.minimum(im[oy:oy+h,ox:ox+w],c)
paste(old,310)
cv2.fillPoly(old,[np.array([[792,332],[880,332],[945,484],[838,484]],np.int32)],255)
cv2.line(old,(806,320),(857,486),0,13,cv2.LINE_AA)
cv2.line(old,(848,320),(918,486),0,13,cv2.LINE_AA)
for y in [380,440]:
    t=(y-320)/166; cv2.line(old,(int(806+51*t)+6,y+8),(int(848+70*t)-6,y-6),0,10,cv2.LINE_AA)
paste(old,300)
old[315:331,858:880]=255; old[398:434,866:878]=255; old[329:342,814:836]=255; old[338:348,788:797]=255
cv2.line(old,(790,343),(806,339),0,10,cv2.LINE_AA)
cv2.line(old,(852,330),(918,486),0,13,cv2.LINE_AA)
cv2.imwrite('fixed/stegosaurus.png',old)
