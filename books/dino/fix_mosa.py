import cv2, numpy as np
im=cv2.imread('new/mosasaurus4.webp',0)
E=[ # erase box, ellipse center, axes, angle
 ((205,648,318,785),(262,718),(70,34),-25),
 ((372,790,505,890),(428,818),(62,30),-55),
 ((556,772,676,862),(612,808),(32,56),8),
 ((694,772,818,852),(752,806),(64,30),38),
]
for (x0,y0,x1,y1),c,a,ang in E:
    im[y0:y1,x0:x1]=255
for (x0,y0,x1,y1),c,a,ang in E:
    cv2.ellipse(im,c,a,ang,0,360,255,-1)
    cv2.ellipse(im,c,a,ang,0,360,0,12,cv2.LINE_AA)
cv2.imwrite('fixed/mosasaurus.png',im)
