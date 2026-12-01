import cv2,numpy as np
def clean(src,dst,hollow=False,k=25,e=15):
    o=cv2.imread(src)
    hsv=cv2.cvtColor(o,cv2.COLOR_BGR2HSV)
    o[(hsv[...,1]>60)&(hsv[...,2]>80)]=255
    if hollow:
        g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY); ink=(g<110).astype(np.uint8)
        blob=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((k,k)))
        inner=cv2.erode(blob,np.ones((e,e)))
        o[inner>0]=255
    cv2.imwrite(dst,o)
