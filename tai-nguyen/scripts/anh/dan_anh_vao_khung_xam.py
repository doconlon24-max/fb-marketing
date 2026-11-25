import cv2, numpy as np
from PIL import Image
a=Image.open('C:/Users/Surface/.claude/projects/C--Users-Surface-Downloads-CLAUDE-H-C-SUB-AGENT/{{ID_KET_NOI}}/tool-results/mcp-claude-in-chrome-blob-1794975782425-qprn53.png').convert('RGB'); b=Image.open('C:/Users/Surface/.claude/projects/C--Users-Surface-Downloads-CLAUDE-H-C-SUB-AGENT/{{ID_KET_NOI}}/tool-results/mcp-claude-in-chrome-blob-1794975782426-qwniuy.png').convert('RGB')
o=Image.new('RGB',(941,1672)); o.paste(a.crop((0,0,941,919)),(0,0)); o.paste(b.crop((0,166,941,919)),(0,919))
A=np.array(o).astype(int)
g=((abs(A[...,0]-A[...,1])<8)&(abs(A[...,1]-A[...,2])<8)&(A[...,0]>185)&(A[...,0]<225)).astype(np.uint8)*255
g[:990]=0; g[1320:]=0
n,lab,st,_=cv2.connectedComponentsWithStats(g)
boxes=sorted([tuple(st[i][:4]) for i in range(1,n) if st[i][4]>20000],key=lambda x:x[0])
print(boxes)
out=o.copy()
for (x,y,w,h),src,(fx,fy,z) in zip(boxes,['anh2.jpg','anh3.jpg'],[(0.47,0.42,1.25),(0.58,0.45,1.3)]):
    m=(lab[y:y+h,x:x+w]>0).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((5,5),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    p=Image.open('C:/Users/Surface/AppData/Local/Temp/claude/0e8e5b45ab5cee28/{{ID_KET_NOI}}/scratchpad/t18/'+src).convert('RGB'); s=max(w/p.width,h/p.height)*z; p=p.resize((int(p.width*s)+1,int(p.height*s)+1),Image.LANCZOS)
    l=int(min(max(p.width*fx-w/2,0),p.width-w)); t=int(min(max(p.height*fy-h/2,0),p.height-h))
    out.paste(p.crop((l,t,l+w,t+h)),(x,y),Image.fromarray(cv2.GaussianBlur(m,(3,3),0)))
out=out.resize((1080,int(1672*1080/941)),Image.LANCZOS); print(out.size)
out.save('C:/Users/Surface/AppData/Local/Temp/claude/0e8e5b45ab5cee28/{{ID_KET_NOI}}/scratchpad/t18/2026-11-18_11h00_ANH1_v7.jpg',quality=95)
