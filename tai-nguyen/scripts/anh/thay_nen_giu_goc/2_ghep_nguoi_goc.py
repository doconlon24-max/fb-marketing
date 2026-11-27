import sys,cv2,numpy as np
# ghep_goc.py ai.png goc.jpg mask.png M.npy ra.png  -> dat nguyen nguoi that (pixel goc) dung vi tri nguoi trong anh AI
ai=cv2.imread(sys.argv[1]).astype(float);og=cv2.imread(sys.argv[2]);mk=cv2.imread(sys.argv[3],0);M=np.load(sys.argv[4])
sz=(ai.shape[1],ai.shape[0])
w=cv2.warpAffine(og,M,sz,flags=cv2.INTER_LANCZOS4).astype(float)
k=cv2.warpAffine(mk,M,sz,flags=cv2.INTER_LINEAR)
k=cv2.erode(k,np.ones((3,3),np.uint8));a=cv2.GaussianBlur(k,(0,0),1.6).astype(float)[...,None]/255
# vien day anh goc: lam mem 40px cuoi de noi voi phan AI phia duoi
h0=int(M[1,2]+og.shape[0]*M[1,1]);fade=np.ones((sz[1],1))
if h0<sz[1]-2: fade[h0-40:h0,0]=np.linspace(1,0,40);fade[h0:,0]=0
a=a*fade[...,None]
cv2.imwrite(sys.argv[5],(w*a+ai*(1-a)).astype(np.uint8));print("ok, day anh goc o y",h0)
