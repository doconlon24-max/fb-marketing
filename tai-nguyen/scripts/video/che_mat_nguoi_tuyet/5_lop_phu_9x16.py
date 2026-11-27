import sys,os
sys.path.insert(0,r"C:\MERAH\he-thong\tai-nguyen\scripts\anh")
from anh_page_don_gian import logo,f,XAM,XAM_NHAT,BAC,HERE
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; o=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
L=logo("bac"); lw=330; L=L.resize((lw,round(L.height*lw/L.width)),Image.LANCZOS); o.alpha_composite(L,((W-lw)//2,150))
ic=Image.open(os.path.join(HERE,"icon_noel.png")).convert("RGBA"); iw=170; ic=ic.resize((iw,round(ic.height*iw/ic.width)),Image.LANCZOS); o.alpha_composite(ic,(W-iw-40,40))
def cg(txt,font,y,fill):
    w=d.textlength(txt,font=font); d.text(((W-w)/2,y),txt,font=font,fill=fill)
B=f("VBODONB.TTF",118); BI=f("VBODONBI.TTF",118)
t1,t2="A full house ","today"
w=d.textlength(t1,font=B)+d.textlength(t2,font=BI); x=(W-w)/2; y=395
d.text((x,y),t1,font=B,fill=XAM); d.text((x+d.textlength(t1,font=B),y),t2,font=BI,fill=XAM_NHAT)
M=f("Montserrat.ttf",34) 
cg("M E R A H   B E A U T Y   ·   M A K A T I",M,545,XAM)
G=f("VBODONBI.TTF",64); cg("Thank you for trusting us",G,1300,XAM)
M2=f("Montserrat.ttf",36); cg("Your glow-up starts here this season",M2,1395,XAM)
o.save(sys.argv[1]); print("ok")
