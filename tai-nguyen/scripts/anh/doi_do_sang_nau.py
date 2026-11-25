import cv2, numpy as np
im=cv2.imread('C:/Users/Surface/AppData/Local/Temp/claude/0e8e5b45ab5cee28/{{ID_KET_NOI}}/scratchpad/t18/2026-11-18_11h00_ANH1_v7.jpg'); H,W=im.shape[:2]
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32)
h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
red=(((h<=10)|(h>=168))&(s>90)).astype(np.float32)
# chừa vùng người + 2 ảnh nhỏ
keep=np.zeros((H,W),np.float32); keep[430:1470,250:850]=1; keep[1185:1470,72:335]=1; keep[1185:1470,742:1005]=1
keep=cv2.GaussianBlur(keep,(21,21),0)
m=cv2.GaussianBlur(red,(5,5),0)*(1-keep)
# đỏ -> nâu đỏ: hue về ~8 (cam nâu), giảm bão hoà + sáng
hh=np.where(h>=168,h-180,h)
nh=(hh*(1-m)+ (hh*0.3+5)*m)%180
ns=s*(1-0.18*m); nv=v*(1-0.15*m)
out=cv2.cvtColor(np.dstack([nh,ns,nv]).astype(np.uint8),cv2.COLOR_HSV2BGR)
cv2.imwrite('C:/Users/Surface/AppData/Local/Temp/claude/0e8e5b45ab5cee28/{{ID_KET_NOI}}/scratchpad/t18/2026-11-18_11h00_ANH1_v8.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,95])
