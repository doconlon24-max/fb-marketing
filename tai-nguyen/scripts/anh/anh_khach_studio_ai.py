# -*- coding: utf-8 -*-
"""Ảnh khách kiểu STUDIO GIÁNG SINH chuyên nghiệp (sếp chê khung xấu 25/11/2026, bài 20261125-1700):
tách khách khỏi nền phòng (OpenCV GrabCut, có mặt nạ gợi ý) → đặt lên nền spa Noel AI (Higgsfield, làm mờ
chiều sâu + kéo về tông xám trắng) → ánh sáng viền + bóng mềm → che mặt sticker Noel → chữ tối giản phủ
trên dải mờ (KHÔNG khung dày). Ra 3:4 1080x1440 (ảnh 1 của bài 1 dọc + 2 ngang).

  python anh_khach_studio_ai.py <anh_khach.jpg> <mask.png> <ra.jpg> [--nen nen.png] [--che "x,y,r"]
mask.png: trắng = khách (cùng cỡ ảnh khách) – tạo bằng GrabCut, soi lại trước khi dùng.
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ghep_khung_xam_logo_bac import logo_bac, che_mat  # noqa: E402
from bai_3anh_khach_review import emoji, SCRIPT, SERIF, SERIF_I  # noqa: E402

NEN = os.path.join(os.path.dirname(__file__), "..", "..", "thu-ai", "nen_spa_giang_sinh.png")
W, H = 1080, 1440


def nen_studio(p):
    b = Image.open(p).convert("RGB")
    s = max(W / b.width, H / b.height) * 1.15
    b = b.resize((int(b.width * s), int(b.height * s)), Image.LANCZOS)
    x = (b.width - W) // 2 + int(b.width * 0.06); y = int((b.height - H) * 0.55)
    b = b.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(6))
    g = b.convert("L").convert("RGB")
    b = Image.blend(b, g, 0.45)                      # kéo về xám trắng, còn chút màu cây thông
    b = ImageEnhance.Brightness(b).enhance(1.10)
    return Image.blend(b, Image.new("RGB", (W, H), (240, 240, 242)), 0.08)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("khach"); a.add_argument("mask"); a.add_argument("ra")
    a.add_argument("--nen", default=NEN); a.add_argument("--che")
    g = a.parse_args()
    k = Image.open(g.khach).convert("RGB"); m = Image.open(g.mask).convert("L").resize(k.size)
    if g.che:
        k = che_mat(k.convert("RGBA"), [tuple(float(v) for v in g.che.split(","))]).convert("RGB")
    k = ImageEnhance.Brightness(ImageEnhance.Contrast(k).enhance(1.05)).enhance(1.06)
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(2.2))
    out = nen_studio(g.nen)
    s = 1150 / k.height; kw, kh = int(k.width * s), int(k.height * s)
    k = k.resize((kw, kh), Image.LANCZOS); m = m.resize((kw, kh), Image.LANCZOS)
    x0, y0 = (W - kw) // 2 - 40, H - kh + 10
    # quầng sáng trắng sau lưng + bóng mềm
    glow = Image.new("L", (W, H), 0); glow.paste(m, (x0, y0))
    gl = glow.filter(ImageFilter.GaussianBlur(70)).point(lambda v: int(v * 0.30))
    out = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), out, gl)
    sh = Image.new("L", (W, H), 0); sh.paste(m, (x0 + 18, y0 + 14))
    out = Image.composite(Image.new("RGB", (W, H), (120, 120, 126)), out, sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.35)))
    out.paste(k, (x0, y0), m)
    # dải mờ trắng trên/dưới cho chữ (mỏng, không khung)
    fade = Image.new("L", (W, H), 0); d = ImageDraw.Draw(fade)
    for yy in range(230):
        d.line([(0, yy), (W, yy)], fill=int(235 * (1 - yy / 230) ** 1.6))
    for yy in range(150):
        d.line([(0, H - 1 - yy), (W, H - 1 - yy)], fill=int(240 * (1 - yy / 150) ** 1.4))
    out = Image.composite(Image.new("RGB", (W, H), (248, 248, 249)), out, fade)
    d = ImageDraw.Draw(out)
    lg = logo_bac(); lg = lg.resize((150, int(150 * lg.height / lg.width)), Image.LANCZOS); out.paste(lg, (36, 30), lg)
    f = ImageFont.truetype(SCRIPT, 92); t = "Merry Christmas"
    d.text(((W - d.textlength(t, font=f)) / 2, 22), t, font=f, fill=(178, 34, 44))
    f2 = ImageFont.truetype(SERIF, 25); t2 = "T H A N K   Y O U   F O R   C H O O S I N G   M E R A H"
    d.text(((W - d.textlength(t2, font=f2)) / 2, 128), t2, font=f2, fill=(70, 70, 76))
    emoji(out, "🎄", (W - 96, 34), 60)
    f3 = ImageFont.truetype(SERIF_I, 26)
    t3 = "Christmas gifts up to 10,000 PESO  •  Makati City  •  {{SO_DIEN_THOAI}}"
    d.text(((W - d.textlength(t3, font=f3)) / 2, H - 58), t3, font=f3, fill=(60, 60, 64))
    emoji(out, "🎁", (22, H - 62), 40); emoji(out, "🎁", (W - 62, H - 62), 40)
    out.save(g.ra, quality=94); print("Xong:", g.ra)


if __name__ == "__main__":
    main()
