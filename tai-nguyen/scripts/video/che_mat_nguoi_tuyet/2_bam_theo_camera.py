import pickle,numpy as np,json
det,A=pickle.load(open("raw.pkl","rb")); W,H=848,464; n=len(det)
det=[[d for d in L if d[3]>=0.42 and d[2]<50] for L in det]
tw=lambda t,x,y:(np.linalg.inv(A[t])@[x,y,1])[:2]
tf=lambda t,x,y:(A[t]@[x,y,1])[:2]
tracks=[];act=[]
for t,L in enumerate(det):
    used=set()
    for tr in sorted(act,key=lambda tr:-len(tr["f"])):
        lt=max(tr["f"]); wx,wy,s=tr["w"][lt]; best=None;bd=1e9
        for j,(x,y,ss,sc) in enumerate(L):
            if j in used: continue
            u=tw(t,x,y); d=np.hypot(u[0]-wx,u[1]-wy)
            if d<max(12,0.8*s)+0.5*(t-lt) and d<bd: best,bd=j,d
        if best is not None:
            used.add(best); x,y,ss,sc=L[best]; tr["f"][t]=1; tr["w"][t]=(*tw(t,x,y),ss)
    for j,(x,y,ss,sc) in enumerate(L):
        if j not in used:
            tr={"f":{t:1},"w":{t:(*tw(t,x,y),ss)}}; tracks.append(tr); act.append(tr)
    act=[tr for tr in act if t-max(tr["f"])<=60]
good=[tr for tr in tracks if len(tr["f"])>=10 and np.median([tf(k,*tr["w"][k][:2])[1] for k in tr["f"]])<0.6*H]
print(len(tracks),len(good))
out=[[] for _ in range(n)]
for tr in good:
    fs=np.array(sorted(tr["f"])); a,b=fs[0],fs[-1]
    for t in range(max(0,a-20),min(n,b+21)):
        near=fs[np.abs(fs-t)<=4]
        if len(near)==0: near=[fs[np.argmin(abs(fs-t))]]
        w=np.array([tr["w"][k] for k in near]).mean(0)
        x,y=tf(t,w[0],w[1])
        if -w[2]<x<W+w[2] and -w[2]<y<H+w[2]: out[t].append([float(x),float(y),float(w[2])])
for t in range(n):
    keep=[]
    for v in sorted(out[t],key=lambda v:-v[2]):
        if all(np.hypot(v[0]-k[0],v[1]-k[1])>0.6*max(v[2],k[2]) for k in keep): keep.append(v)
    out[t]=keep
json.dump(out,open("mat_video.json","w")); print(sum(map(len,out))/n)
