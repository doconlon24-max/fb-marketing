import cv2, numpy as np, subprocess, json, sys
S=sys.argv[1]; W,H=848,464; SC=2  # render at 2x for sharper sticker
WO,HO=W*SC,H*SC
st=cv2.imread(r"C:\MERAH\he-thong\tai-nguyen\scripts\anh\sticker_tim_mu_noel.png",cv2.IMREAD_UNCHANGED)
M=json.load(open(S+"/mat_video.json"))
add=json.load(open(S+"/them.json")) if len(sys.argv)>2 else {}
p=subprocess.Popen(["ffmpeg","-v","error","-i",S+"/goc/video-1.mp4","-vf",f"scale={WO}:{HO}:flags=lanczos","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
q=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{WO}x{HO}","-r","30","-i","-","-c:v","libx264","-crf","16","-pix_fmt","yuv420p",S+"/che.mp4"],stdin=subprocess.PIPE)
t=0
while True:
    b=p.stdout.read(WO*HO*3)
    if len(b)<WO*HO*3: break
    fr=np.frombuffer(b,np.uint8).reshape(HO,WO,3).copy()
    faces=M[t]+[f for f in add.get(str(t),[])]
    for cx,cy,s in faces:
        w=int(s*1.9*SC); h=int(st.shape[0]*w/st.shape[1])
        if w<4: continue
        r=cv2.resize(st,(w,h),interpolation=cv2.INTER_AREA)
        x0=int(cx*SC-w/2); y0=int(cy*SC-h*0.6)
        xa,ya=max(x0,0),max(y0,0); xb,yb=min(x0+w,WO),min(y0+h,HO)
        if xb<=xa or yb<=ya: continue
        rr=r[ya-y0:yb-y0,xa-x0:xb-x0]; a=rr[...,3:4]/255.0
        fr[ya:yb,xa:xb]=(fr[ya:yb,xa:xb]*(1-a)+rr[...,:3]*a).astype(np.uint8)
    q.stdin.write(fr.tobytes()); t+=1
q.stdin.close(); q.wait(); print("frames",t)
