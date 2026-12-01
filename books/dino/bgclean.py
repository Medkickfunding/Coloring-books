import cv2, numpy as np, sys
def clean(src,dst,frac=0.03):
    im=cv2.imread(src,0)
    ink=(im<150).astype(np.uint8)
    op=cv2.morphologyEx(ink,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
    n,lab,st,_=cv2.connectedComponentsWithStats(op)
    H,W=ink.shape; bg=np.zeros_like(ink)
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a>frac*H*W and (x==0 or y==0 or x+w==W or y+h==H): bg[lab==i]=1
    bg=cv2.dilate(bg,np.ones((5,5),np.uint8))
    out=np.where((ink==1)&(bg==0),0,255).astype(np.uint8)
    cv2.imwrite(dst,out)
for k in sys.argv[1:]:
    clean(f'new/{k}.webp',f'fixed/{k}.png')
