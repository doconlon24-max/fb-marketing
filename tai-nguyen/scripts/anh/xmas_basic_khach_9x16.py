import cv2, numpy as np, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T=sys.argv[1]; B=r'C:/Users/Surface/Downloads/CLAUDE HỌC/SUB AGENT/tai-nguyen/thuong-hieu'
W,H=1080,1920; F='C:/Windows/Fonts/'
DO=(176,20,32); NAU=(92,40,26); VANG=(232,196,120)
def fnt(n,s): return ImageFont.truetype(n,s)
# nền: ảnh 1 phủ kín
p=Image.open(f'{T}/anh1.jpg').convert('RGB'); sc=H/p.height; p=p.resize((int(p.width*sc),H),Image.LANCZOS)
cx=int(p.width*0.5); bg=p.crop((cx-W//2,0,cx+W//2,H)).convert('RGBA')
# viền tối nhẹ trên/dưới để chữ nổi
g=Image.new('L',(W,H),0); dg=ImageDraw.Draw(g)
for y in range(H):
    v=int(120*(1-y/520)**1.6) if y<520 else (int(150*((y-H+520)/520)**1.6) if y>H-520 else 0)
    dg.line([(0,y),(W,y)],fill=v)
bg.alpha_composite(Image.composite(Image.new('RGBA',(W,H),(40,8,8,255)),Image.new('RGBA',(W,H),(0,0,0,0)),g))
# đồ trang trí lấy từ bản Giáng sinh đã làm (cành thông góc + hộp quà)
V=np.array(Image.open(f'{T}/2026-11-18_11h00_ANH1_v4.jpg').convert('RGB'))
c=V[0:260,0:300]; hsv=cv2.cvtColor(c,cv2.COLOR_RGB2HSV)
m=((hsv[...,1]>60)|(hsv[...,2]<150)).astype(np.uint8)*255
m[100:,225:]=0; m[150:,200:]=0
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); m=cv2.GaussianBlur(m,(3,3),0)
pine=Image.fromarray(np.dstack([c,m]))
bg.alpha_composite(pine,(0,0)); bg.alpha_composite(pine.transpose(Image.FLIP_LEFT_RIGHT),(W-300,0))
gm=np.zeros(V.shape[:2],np.uint8); b1=np.zeros((1,65)); f1=np.zeros((1,65))
cv2.grabCut(V,gm,(730,1225,362,215),b1,f1,6,cv2.GC_INIT_WITH_RECT)
ga=np.where((gm==1)|(gm==3),255,0).astype(np.uint8)
gifts=Image.fromarray(np.dstack([V,ga])).crop((730,1225,1092,1440))
d=ImageDraw.Draw(bg)
logo=Image.open(f'{B}/logo/LOGO_MR_trang_trong_suot.png').convert('RGBA'); logo=logo.crop(logo.getbbox()); lw=170; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
bg.alpha_composite(logo,((W-lw)//2,60))
ly=60+logo.height
ly+=0
def ctext(y,t,f,fill,stroke=0,sf=None):
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((W/2,y+4),t,font=f,fill=(20,0,0,200),anchor='mt'); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.text((W/2,y),t,font=f,fill=fill,anchor='mt',stroke_width=stroke,stroke_fill=sf)
ctext(ly+20,'Merry Christmas',fnt(F+'BRUSHSCI.TTF',132),(214,30,44),2,(255,240,220))
ctext(ly+205,'THANK YOU FOR CHOOSING MERAH',fnt(F+'georgiab.ttf',40),(255,244,226))
ctext(ly+262,'Every smile, every visit, every glow',fnt(F+'georgiai.ttf',34),(255,236,200))
# 2 ảnh nhỏ
def card(path,w,h,ang,z,fx,fy):
    pad=10; im=Image.open(path).convert('RGB'); sc=max((w-2*pad)/im.width,(h-2*pad)/im.height)*z
    im=im.resize((int(im.width*sc)+1,int(im.height*sc)+1),Image.LANCZOS); pw,ph=w-2*pad,h-2*pad
    l=int(min(max(im.width*fx-pw/2,0),im.width-pw)); t=int(min(max(im.height*fy-ph/2,0),im.height-ph))
    cd=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(cd).rounded_rectangle([0,0,w-1,h-1],22,fill=(255,255,255,255))
    mk=Image.new('L',(pw,ph),0); ImageDraw.Draw(mk).rounded_rectangle([0,0,pw-1,ph-1],16,fill=255)
    cd.paste(im.crop((l,t,l+pw,t+ph)),(pad,pad),mk)
    sh=Image.new('RGBA',(w+50,h+50),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([25,32,w+25,h+32],22,fill=(40,10,5,130))
    return sh.filter(ImageFilter.GaussianBlur(9)).rotate(ang,expand=True,resample=Image.BICUBIC), cd.rotate(ang,expand=True,resample=Image.BICUBIC)
for path,(cx,cy),ang,z,fx,fy in [(f'{T}/anh2.jpg',(165,1395),5,1.25,0.47,0.45),(f'{T}/anh3.jpg',(915,1395),-5,1.35,0.6,0.5)]:
    sh,cd=card(path,250,320,ang,z,fx,fy)
    bg.alpha_composite(sh,(int(cx-sh.width/2),int(cy-sh.height/2)+6)); bg.alpha_composite(cd,(int(cx-cd.width/2),int(cy-cd.height/2)))
# băng rôn đỏ
lay=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
by,bh=1610,108
for sx in (1,-1):  # đuôi gấp
    x=W/2+sx*420
    dl.polygon([(x,by+26),(x+sx*120,by+26),(x+sx*88,by+26+bh/2),(x+sx*120,by+26+bh),(x,by+26+bh)],fill=(128,10,22,255))
    dl.polygon([(x,by+bh),(x-sx*40,by+bh),(x,by+26+bh)],fill=(80,6,14,255))
dl.rectangle([W/2-445,by,W/2+445,by+bh],fill=DO)
dl.line([(W/2-445,by+8),(W/2+445,by+8)],fill=VANG,width=3); dl.line([(W/2-445,by+bh-8),(W/2+445,by+bh-8)],fill=VANG,width=3)
sh=lay.filter(ImageFilter.GaussianBlur(10)); shd=Image.new('RGBA',(W,H),(0,0,0,0)); shd.paste((30,5,5,110),(0,0),sh.split()[3])
bg.alpha_composite(shd,(0,8)); bg.alpha_composite(lay)
d=ImageDraw.Draw(bg)
d.text((W/2,by+bh/2-2),'CHRISTMAS PRIZES UP TO 10,000 PESO',font=fnt(F+'georgiab.ttf',36),fill=(255,236,190),anchor='mm')
# hộp quà vẽ
def gift(w,h,box,rib):
    im=Image.new('RGBA',(w+40,h+60),(0,0,0,0)); g=ImageDraw.Draw(im); x0,y0=20,50
    g.rounded_rectangle([x0+4,y0+8,x0+w+4,y0+h+8],8,fill=(40,10,5,90))
    g.rounded_rectangle([x0,y0+18,x0+w,y0+h],6,fill=box)
    g.rounded_rectangle([x0-6,y0,x0+w+6,y0+30],6,fill=tuple(max(0,c-18) for c in box[:3])+(255,))
    cx=x0+w/2; g.rectangle([cx-9,y0,cx+9,y0+h],fill=rib); g.rectangle([x0-6,y0+8,x0+w+6,y0+20],fill=rib)
    g.ellipse([cx-44,y0-34,cx-2,y0+6],outline=rib,width=10); g.ellipse([cx+2,y0-34,cx+44,y0+6],outline=rib,width=10); g.ellipse([cx-10,y0-12,cx+10,y0+8],fill=rib)
    return im.filter(ImageFilter.SMOOTH)
RED=(184,22,36,255); CREAM=(250,240,226,255); GOLD=(222,180,96,255)
for (x,y,w,h,box,rib) in [(W-250,H-118,96,86,RED,GOLD),(W-140,H-104,84,76,CREAM,RED),(56,H-104,84,76,CREAM,RED),(150,H-118,96,86,RED,GOLD)]:
    bg.alpha_composite(gift(w,h,box,rib),(x-20,y-50))
d=ImageDraw.Draw(bg)
d.rounded_rectangle([W/2-260,H-62,W/2+260,H-18],22,fill=(255,247,236,235))
d.text((W/2,H-40),'Makati City  ·  {{SO_DIEN_THOAI}}',font=fnt(F+'georgiab.ttf',26),fill=NAU,anchor='mm')
bg.convert('RGB').save(f'{T}/2026-11-18_11h00_ANH1_v6.jpg',quality=94)
