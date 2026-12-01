import cv2,numpy as np,sys
def clean(src,dst,frac=0.02):
    o=cv2.imread(src); g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY)
    dark=(g<110).astype(np.uint8)
    op=cv2.morphologyEx(dark,cv2.MORPH_OPEN,np.ones((25,25)))
    n,l,st,c=cv2.connectedComponentsWithStats(op,8)
    H,W=g.shape; bg=np.zeros_like(dark)
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if (x==0 or y==0 or x+w==W or y+h==H) and a>frac*H*W: bg|=(l==i)
    # grow into dark pixels only
    bg=cv2.dilate(bg,np.ones((9,9)))&dark | bg
    o[bg>0]=255; cv2.imwrite(dst,o)
if __name__=='__main__': clean(sys.argv[1],sys.argv[2])
