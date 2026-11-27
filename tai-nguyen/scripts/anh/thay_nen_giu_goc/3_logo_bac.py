import sys
sys.path.insert(0,r'C:/MERAH/he-thong/tai-nguyen/scripts/anh')
from bai_khach_banner_noel import tim
from ghep_khung_xam_logo_bac import logo_bac
from PIL import Image
# hoan_thien.py vao ra [tim x,y,w] [logo_cao_toi_da] [logo_y]
vao,ra=sys.argv[1],sys.argv[2]
im=Image.open(vao).convert("RGB")
if len(sys.argv)>3 and sys.argv[3]!="-":
    x,y,w=map(int,sys.argv[3].split(","));t=tim(w);im.paste(t,(x-t.width//2,y-t.height//2),t)
hmax=int(sys.argv[4]) if len(sys.argv)>4 else 120; ly=int(sys.argv[5]) if len(sys.argv)>5 else 14
L=logo_bac();s=hmax/L.height;L=L.resize((int(L.width*s),hmax),Image.LANCZOS)
cx=int(sys.argv[6]) if len(sys.argv)>6 else im.width//2
im.paste(L,(cx-L.width//2,ly),L)
W=1080;im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS);im.save(ra,quality=95);print(ra,im.size)
