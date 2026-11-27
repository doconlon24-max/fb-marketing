# -*- coding: utf-8 -*-
"""Sticker che mặt: TRÁI TIM ĐỎ ĐỘI MŨ NOEL (sếp chọn 27/11/2026, thay người tuyết).
Vẽ bằng code → sticker_tim_mu_noel.png (nền trong suốt). Tâm tim ~ 62% chiều cao (khớp offset 0.6 khi dán)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
N = 1000; HERE = os.path.dirname(os.path.abspath(__file__))
yy, xx = np.mgrid[0:N, 0:N].astype(float)
cx, cy, sc = 500, 640, 17.5
x = (xx - cx) / sc / 16; y = -(yy - cy) / sc / 16
m = Image.fromarray((((x**2 + y**2 - 1)**3 - x**2 * y**3 <= 0) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
d = np.hypot(xx - 400, yy - 520) / 480
r = np.clip(232 - 100 * d, 125, 235); g = np.clip(48 - 35 * d, 10, 50); b = np.clip(62 - 35 * d, 20, 65)
o = Image.new("RGBA", (N, N), (0, 0, 0, 0))
o.paste(Image.fromarray(np.dstack([r, g, b]).astype(np.uint8)), (0, 0), m)
hl = Image.new("L", (N, N), 0); ImageDraw.Draw(hl).ellipse((300, 470, 400, 540), fill=150)
o.paste(Image.new("RGBA", (N, N), (255, 255, 255, 255)), (0, 0), hl.filter(ImageFilter.GaussianBlur(16)))
# mũ nhỏ đội lệch trên thuỳ trái (vẫn thấy rõ hình tim)
hat = Image.new("RGBA", (N, N), (0, 0, 0, 0)); hd = ImageDraw.Draw(hat)
hd.polygon([(250, 330), (560, 330), (520, 220), (460, 140), (390, 110), (320, 170)], fill=(214, 28, 40, 255))
hd.polygon([(390, 110), (460, 140), (540, 150), (610, 175), (640, 205), (590, 195), (520, 175)], fill=(190, 20, 32, 255))
fd = ImageDraw.Draw(hat)
fd.rounded_rectangle((225, 300, 585, 370), 35, fill=(250, 250, 252, 255))
for k in range(10):
    px = 245 + k * 37
    fd.ellipse((px - 22, 290, px + 22, 330), fill=(255, 255, 255, 255)); fd.ellipse((px - 22, 342, px + 22, 382), fill=(246, 246, 248, 255))
fd.ellipse((610, 170, 700, 260), fill=(255, 255, 255, 255)); fd.ellipse((628, 215, 692, 258), fill=(236, 236, 240, 255))
hat = hat.rotate(18, center=(400, 340), resample=Image.BICUBIC)
sh = Image.new("RGBA", (N, N), (0, 0, 0, 0)); sh.putalpha(hat.getchannel("A").point(lambda v: v * 0.3))
o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (0, 12)); o.alpha_composite(hat)
a = o.getchannel("A"); ring = a.filter(ImageFilter.MaxFilter(27))
st = Image.new("RGBA", (N, N), (0, 0, 0, 0))
shadow = Image.new("RGBA", (N, N), (0, 0, 0, 0)); shadow.putalpha(ring.point(lambda v: v * 0.3))
st.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)), (0, 0))
w = Image.new("RGBA", (N, N), (255, 255, 255, 0)); w.putalpha(ring); st.alpha_composite(w); st.alpha_composite(o)
st = st.crop(st.getbbox()); st.save(os.path.join(HERE, "sticker_tim_mu_noel.png")); print(st.size)
