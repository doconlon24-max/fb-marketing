import sys,cv2,numpy as np
# can khop theo mat na vat the: so IoU giua mat na goc (scale/offset) va vung "toi/khac nen" cua AI -> dung template matching tren anh canh (Canny) + tinh chinh
ai=cv2.imread(sys.argv[1]);og=cv2.imread(sys.argv[2]);x0,y0,x1,y1=map(int,sys.argv[3].split(','))
E=lambda g:cv2.GaussianBlur(cv2.Canny(cv2.cvtColor(g,cv2.COLOR_BGR2GRAY),60,160),(0,0),2)
ea=E(ai);eo=E(og)
best=None
for s in np.arange(0.70,1.10,0.004):
    t=cv2.resize(eo[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    if t.shape[0]>=ea.shape[0] or t.shape[1]>=ea.shape[1]:continue
    r=cv2.matchTemplate(ea,t,cv2.TM_CCOEFF_NORMED);_,m,_,loc=cv2.minMaxLoc(r)
    if best is None or m>best[0]:best=(m,s,loc)
m,s,(lx,ly)=best;ox,oy=lx-x0*s,ly-y0*s
print("khop canh %.3f scale %.3f offset %.1f,%.1f"%(m,s,ox,oy))
np.save(sys.argv[4]+"_M.npy",np.float32([[s,0,ox],[0,s,oy]]))
