# -*- coding: utf-8 -*-
"""Sticker che mặt: TIM TRẮNG đội MŨ NOEL ĐỎ + logo MERAH màu ĐEN giữa tim (sếp chọn 27/11/2026 18h, thay tim đỏ).
→ sticker_tim_trang_logo.png (nền trong suốt). Cùng khung/offset với sticker_tim_mu_noel.png (tâm tim ~62% chiều cao)."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ghep_khung_xam_logo_bac import logo_bac
N = 1000
yy, xx = np.mgrid[0:N, 0:N].astype(float)
cx, cy, sc = 500, 640, 17.5
x = (xx - cx) / sc / 16; y = -(yy - cy) / sc / 16
f = (x**2 + y**2 - 1)**3 - x**2 * y**3
m = Image.fromarray(((f <= 0) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
# tim trắng ngọc: sáng góc trên trái → xám bạc nhẹ mép dưới phải (vẫn nổi trên nền trắng)
d = np.hypot(xx - 400, yy - 500) / 520
v = np.clip(255 - 55 * d**1.6, 196, 255)
o = Image.new("RGBA", (N, N), (0, 0, 0, 0))
o.paste(Image.fromarray(np.dstack([v, v, v + 2]).clip(0, 255).astype(np.uint8)), (0, 0), m)
# viền xám mảnh quanh tim cho rõ hình
edge = Image.fromarray(np.array(m)).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))
o.paste(Image.new("RGBA", (N, N), (150, 150, 155, 255)), (0, 0), edge)
hl = Image.new("L", (N, N), 0); ImageDraw.Draw(hl).ellipse((290, 470, 400, 545), fill=200)
o.paste(Image.new("RGBA", (N, N), (255, 255, 255, 255)), (0, 0), hl.filter(ImageFilter.GaussianBlur(16)))
# logo MERAH (MR + MERAH BEAUTY CENTER) màu đen giữa tim
L = logo_bac(); a = L.getchannel("A")
import cv2  # bỏ chấm lẻ quanh logo (vụn khi cắt từ avatar)
A = np.array(a); n, lab, st_, _ = cv2.connectedComponentsWithStats((A > 60).astype(np.uint8), 8)
keep = np.isin(lab, [i for i in range(1, n) if st_[i][4] >= 100]); A[~keep] = 0
a = Image.fromarray(A); bb = a.getbbox(); L = L.crop(bb); a = a.crop(bb)
blk = Image.new("RGBA", L.size, (18, 18, 18, 255)); blk.putalpha(a.point(lambda t: min(255, int(t * 1.6))))
lw = 360; blk = blk.resize((lw, round(blk.height * lw / blk.width)), Image.LANCZOS)
o.alpha_composite(blk, (cx - lw // 2, 610 - blk.height // 2))
# mũ Noel đỏ đội lệch trên thuỳ trái
hat = Image.new("RGBA", (N, N), (0, 0, 0, 0)); hd = ImageDraw.Draw(hat)
hd.polygon([(250, 330), (560, 330), (520, 220), (460, 140), (390, 110), (320, 170)], fill=(214, 28, 40, 255))
hd.polygon([(390, 110), (460, 140), (540, 150), (610, 175), (640, 205), (590, 195), (520, 175)], fill=(190, 20, 32, 255))
hd.rounded_rectangle((225, 300, 585, 370), 35, fill=(250, 250, 252, 255))
for k in range(10):
    px = 245 + k * 37
    hd.ellipse((px - 22, 290, px + 22, 330), fill=(255, 255, 255, 255)); hd.ellipse((px - 22, 342, px + 22, 382), fill=(240, 240, 244, 255))
hd.ellipse((610, 170, 700, 260), fill=(255, 255, 255, 255)); hd.ellipse((628, 215, 692, 258), fill=(232, 232, 238, 255))
hat = hat.rotate(18, center=(400, 340), resample=Image.BICUBIC)
sh = Image.new("RGBA", (N, N), (0, 0, 0, 0)); sh.putalpha(hat.getchannel("A").point(lambda t: t * 0.35))
o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (0, 12)); o.alpha_composite(hat)
# viền sticker trắng + bóng đổ
a = o.getchannel("A"); ring = a.filter(ImageFilter.MaxFilter(23))
st = Image.new("RGBA", (N, N), (0, 0, 0, 0))
shadow = Image.new("RGBA", (N, N), (0, 0, 0, 0)); shadow.putalpha(ring.point(lambda t: t * 0.45))
st.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)), (0, 6))
w = Image.new("RGBA", (N, N), (255, 255, 255, 0)); w.putalpha(ring); st.alpha_composite(w); st.alpha_composite(o)
st = st.crop(st.getbbox()); st.save(os.path.join(HERE, "sticker_tim_trang_logo.png")); print(st.size)
