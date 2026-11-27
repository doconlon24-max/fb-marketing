import cv2, numpy as np, subprocess, json, sys
MD=r"C:\MERAH\tai-nguyen-laptop\model\face_detection_yunet_2023mar.onnx"
S=sys.argv[1]; W,H=848,464; K=3
p=subprocess.Popen(["ffmpeg","-v","error","-i",S+"/goc/video-1.mp4","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
y=cv2.FaceDetectorYN.create(MD,"",(W*K,H*K),0.3,0.3,400)
det=[];A=[np.eye(3)];prev=None
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3); g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)
    if prev is not None:
        pts=cv2.goodFeaturesToTrack(prev,600,0.01,8)
        nx,st,_=cv2.calcOpticalFlowPyrLK(prev,g,pts,None)
        m,_=cv2.estimateAffinePartial2D(pts[st==1],nx[st==1],method=cv2.RANSAC)
        M=np.vstack([m,[0,0,1]]) if m is not None else np.eye(3)
        A.append(M@A[-1])   # A[t]: frame0 -> frame t
    prev=g
    _,f=y.detect(cv2.resize(fr,(W*K,H*K)))
    L=[]
    for r in ([] if f is None else f):
        x,yy,bw,bh=[v/K for v in r[:4]]; s=max(bw,bh)
        if 6<s<60: L.append([x+bw/2,yy+bh/2,s,float(r[-1])])
    det.append(L)
n=len(det)
import pickle,os
pickle.dump((det,A),open(S+'/raw.pkl','wb'))
def tw(t,x,y):  # frame t -> world
    v=np.linalg.inv(A[t])@[x,y,1]; return v[0],v[1]
def tf(t,x,y):
    v=A[t]@[x,y,1]; return v[0],v[1]
tracks=[];act=[]
for t,L in enumerate(det):
    used=set()
    for tr in act:
        lt=max(tr["f"]); wx,wy,s=tr["w"][lt]
        best=None;bd=1e9
        for j,(x,yy,ss,sc) in enumerate(L):
            if j in used: continue
            ux,uy=tw(t,x,yy); d=np.hypot(ux-wx,uy-wy)
            if d<max(14,0.9*s)+0.4*(t-lt) and abs(ss-s)<0.6*s+6 and d<bd: best,bd=j,d
        if best is not None:
            used.add(best); x,yy,ss,sc=L[best]; tr["f"][t]=(x,yy,ss); tr["w"][t]=(*tw(t,x,yy),ss); tr["sc"].append(sc)
    for j,(x,yy,ss,sc) in enumerate(L):
        if j not in used:
            tr={"f":{t:(x,yy,ss)},"w":{t:(*tw(t,x,yy),ss)},"sc":[sc]}; tracks.append(tr); act.append(tr)
    act=[tr for tr in act if t-max(tr["f"])<=45]
good=[tr for tr in tracks if len(tr["f"])>=6 or (len(tr["f"])>=2 and max(tr["sc"])>0.85)]
print("frames",n,"tracks",len(tracks),"good",len(good))
out=[[] for _ in range(n)]
for tr in good:
    fs=np.array(sorted(tr["f"])); a,b=fs[0],fs[-1]
    for t in range(max(0,a-25),min(n,b+26)):
        if t in tr["f"]:
            # smooth: average world pos over nearby detections
            near=[k for k in fs if abs(k-t)<=3]
            wx=np.mean([tr["w"][k][0] for k in near]); wy=np.mean([tr["w"][k][1] for k in near]); s=np.mean([tr["w"][k][2] for k in near])
        else:
            k0=fs[np.argmin(abs(fs-t))]; near=[k for k in fs if abs(k-k0)<=3]
            wx=np.mean([tr["w"][k][0] for k in near]); wy=np.mean([tr["w"][k][1] for k in near]); s=np.mean([tr["w"][k][2] for k in near])
        x,yy=tf(t,wx,wy)
        if -s<x<W+s and -s<yy<H+s: out[t].append([float(x),float(yy),float(s)])
# dedupe
for t in range(n):
    L=sorted(out[t],key=lambda v:-v[2]);keep=[]
    for v in L:
        if all(np.hypot(v[0]-k[0],v[1]-k[1])>0.7*max(v[2],k[2]) for k in keep): keep.append(v)
    out[t]=keep
json.dump(out,open(S+"/mat_video.json","w")); print("avg stickers",sum(map(len,out))/n)
