import sys,cv2,numpy as np
from PIL import Image
ai=cv2.imread(sys.argv[1]);og=cv2.imread(sys.argv[2]);x0,y0,x1,y1=map(int,sys.argv[3].split(','))
ga=cv2.cvtColor(ai,cv2.COLOR_BGR2GRAY);go=cv2.cvtColor(og,cv2.COLOR_BGR2GRAY)
best=None
for s in np.arange(0.45,1.25,0.005):
    t=cv2.resize(go[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    if t.shape[0]>=ga.shape[0] or t.shape[1]>=ga.shape[1]:continue
    r=cv2.matchTemplate(ga,t,cv2.TM_CCOEFF_NORMED);_,m,_,loc=cv2.minMaxLoc(r)
    if best is None or m>best[0]:best=(m,s,loc)
m,s,(lx,ly)=best;ox,oy=lx-x0*s,ly-y0*s
print("khop %.3f scale %.3f offset %.1f,%.1f"%(m,s,ox,oy))
M=np.float32([[s,0,ox],[0,s,oy]]);w=cv2.warpAffine(og,M,(ai.shape[1],ai.shape[0]),flags=cv2.INTER_LANCZOS4)
inb=cv2.warpAffine(np.full(og.shape[:2],255,np.uint8),M,(ai.shape[1],ai.shape[0]))
np.save(sys.argv[4]+"_M.npy",M);cv2.imwrite(sys.argv[4]+"_warp.png",w);cv2.imwrite(sys.argv[4]+"_inb.png",inb)
