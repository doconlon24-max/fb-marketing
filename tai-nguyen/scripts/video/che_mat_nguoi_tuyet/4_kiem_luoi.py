import cv2,numpy as np,subprocess,sys,json
W,H=848,464; fs=[int(v) for v in sys.argv[1].split(",")]
M=json.load(open("them.json"))
p=subprocess.Popen(["ffmpeg","-v","error","-i","goc/video-1.mp4","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
T=[];t=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    if t in fs:
        fr=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
        for x in range(0,W,50): cv2.line(fr,(x,0),(x,H),(0,255,255) if x%100==0 else (0,120,120),1)
        for y in range(0,H,50): cv2.line(fr,(0,y),(W,y),(0,255,255) if y%100==0 else (0,120,120),1)
        x,y,s=M[str(t)][0]; cv2.circle(fr,(int(x),int(y)),4,(0,0,255),-1)
        cv2.putText(fr,str(t),(5,30),0,1,(255,0,0),2); T.append(cv2.resize(fr,(636,348)))
    t+=1
while len(T)%2: T.append(np.zeros_like(T[0]))
cv2.imwrite("luoi.jpg",np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]),[1,85])
