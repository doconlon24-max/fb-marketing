# -*- coding: utf-8 -*-
"""Ảnh VUÔNG 1080x1080: 2 review điện thoại -> tách màn hình (nắn phối cảnh, cân trắng),
đặt vào 2 khung điện thoại vẽ gọn trên nền studio xám-trắng sang trọng (28/11/2026, v2 bài 20261128-1900).
Không dùng nền ảnh chụp (gỗ/ốp/kính vỡ) – chỉ giữ nguyên pixel chữ review.
python review_mockup_vuong.py a1.jpg a2.jpg ra.jpg [--cat1 0.80] [--cat2 0.62]"""
import os, sys, math, argparse, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
KHO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT = os.path.join(KHO, "tai-nguyen", "thuong-hieu", "font")
W = H = 1080
THAN = (40, 40, 44)


def f(name, size):
    for p in (os.path.join(FONT, name), os.path.join(r"C:\Windows\Fonts", name)):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def man_hinh(path):
    im = cv2.imread(path); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] > 170) & (hsv[..., 1] < 45)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
    hull = cv2.convexHull(c)
    ap = cv2.approxPolyDP(hull, 0.02 * cv2.arcLength(hull, True), True).reshape(-1, 2).astype(np.float32)
    if len(ap) != 4:
        x, y, w, h = cv2.boundingRect(c); ap = np.float32([[x, y], [x + w, y], [x + w, y + h], [x, y + h]])
    s = ap.sum(1); dd = np.diff(ap, axis=1).ravel()
    src = np.float32([ap[s.argmin()], ap[dd.argmin()], ap[s.argmax()], ap[dd.argmax()]])
    ow, oh = 900, 1950
    M = cv2.getPerspectiveTransform(src, np.float32([[0, 0], [ow, 0], [ow, oh], [0, oh]]))
    out = cv2.warpPerspective(im, M, (ow, oh), flags=cv2.INTER_CUBIC).astype(np.float32)
    # cân trắng: nền màn hình -> trắng tinh, giữ chữ
    for k in range(3):
        hi = np.percentile(out[..., k], 80); out[..., k] = out[..., k] * (250.0 / max(hi, 1))
    out = np.clip(out, 0, 255).astype(np.uint8)
    out = cv2.fastNlMeansDenoisingColored(out, None, 4, 4, 7, 21)
    g = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lift = np.clip((g - 190) / 30, 0, 1)[..., None]  # nền gần trắng -> trắng, mờ vết nứt/ố
    out = (out * (1 - lift) + 252 * lift).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))


def dien_thoai(scr, w, cat):
    """khung điện thoại đen bo góc, màn hình = scr (phần trên, cao cat*chiều cao)."""
    bez = 16; sw = w - 2 * bez
    scr = scr.resize((sw, round(scr.height * sw / scr.width)), Image.LANCZOS)
    scr = scr.crop((0, 0, sw, round(scr.height * cat)))
    top = Image.new("RGB", (sw, 44), (252, 252, 252)); t2 = Image.new("RGB", (sw, scr.height + 44)); t2.paste(top, (0, 0)); t2.paste(scr, (0, 44)); scr = t2
    h = scr.height + bez
    ph = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, w - 1, h + 80), 62, fill=(28, 28, 31, 255))
    d.rounded_rectangle((3, 3, w - 4, h + 80), 59, outline=(92, 92, 98, 255), width=2)
    m = Image.new("L", (sw, scr.height), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, scr.height + 60), 48, fill=255)
    ph.paste(scr, (bez, bez), m)
    cx = w // 2; d.ellipse((cx - 9, bez + 12, cx + 9, bez + 30), fill=(20, 20, 22))
    return ph


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a1"); ap.add_argument("a2"); ap.add_argument("ra")
    ap.add_argument("--cat1", type=float, default=0.85); ap.add_argument("--cat2", type=float, default=0.85)
    ap.add_argument("--tieu-de", default="Real Words|From Our Clients")
    ap.add_argument("--doc", action="store_true", help="bản Tin 24h 1080x1920")
    a = ap.parse_args()
    global H
    dy = 0; pw = 400
    if a.doc:
        H, dy, pw = 1920, 470, 470; a.cat1 = a.cat2 = 1.0

    # nền studio: xám-trắng chuyển tâm + đốm sáng mềm
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt((xx - W * 0.5) ** 2 + (yy - (H * 0.62 if dy == 0 else 1000)) ** 2) / (W * 0.8)
    g = 250 - 34 * np.clip(r, 0, 1) ** 1.6
    o = Image.fromarray(np.dstack([g - 1, g - 1, g + 1]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
    dg.ellipse((140, 420 + dy, 940, 1240 + dy), fill=(255, 255, 255, 150))
    o.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    # vòng cung mảnh trang trí
    arc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); da = ImageDraw.Draw(arc)
    da.ellipse((-260, 330 + dy, 520, 1110 + dy), outline=(150, 150, 156, 60), width=2)
    da.ellipse((600, 300 + dy, 1400, 1100 + dy), outline=(150, 150, 156, 60), width=2)
    o.alpha_composite(arc)
    d = ImageDraw.Draw(o)

    # logo + icon Noel
    sys.path.insert(0, HERE)
    from ghep_khung_xam_logo_bac import logo_bac
    L = logo_bac(); al = L.getchannel("A")
    A = np.array(al); n, lab, st_, _ = cv2.connectedComponentsWithStats((A > 60).astype(np.uint8), 8)
    A[~np.isin(lab, [i for i in range(1, n) if st_[i][4] >= 100])] = 0
    al = Image.fromarray(A); bb = al.getbbox(); al = al.crop(bb)
    L = Image.new("RGBA", al.size, THAN + (255,)); L.putalpha(al)
    lw = 112; L = L.resize((lw, round(L.height * lw / L.width)), Image.LANCZOS)
    o.alpha_composite(L, (44, 38))
    ic = Image.open(os.path.join(HERE, "icon_noel.png")).convert("RGBA")
    iw = 112; ic = ic.resize((iw, round(ic.height * iw / ic.width)), Image.LANCZOS)
    o.alpha_composite(ic, (W - iw - 40, 30))

    # tiêu đề: dòng nhỏ giãn chữ + serif lớn (dòng 2 nghiêng) + sao vàng nhạt
    fs = f("Montserrat.ttf", 21); s = "GOOGLE MAPS  ·  5-STAR REVIEWS"; sp = 4
    tw = sum(d.textlength(c, font=fs) + sp for c in s) - sp; x = (W - tw) / 2; y = 70 + dy
    for c in s:
        d.text((x, y), c, font=fs, fill=(110, 110, 116)); x += d.textlength(c, font=fs) + sp
    d.line(((W - tw) / 2 - 70, y + 12, (W - tw) / 2 - 18, y + 12), fill=(160, 160, 166), width=2)
    d.line(((W + tw) / 2 + 18, y + 12, (W + tw) / 2 + 70, y + 12), fill=(160, 160, 166), width=2)
    l1, l2 = a.tieu_de.split("|")
    d.text((W / 2, 112 + dy), l1, font=f("georgiab.ttf", 70), fill=THAN, anchor="mt")
    d.text((W / 2, 192 + dy), l2, font=f("georgiaz.ttf", 54), fill=(70, 70, 76), anchor="mt")
    cy = 282 + dy; rr = 14; gap = 10
    for i in range(5):
        cx = W / 2 + (i - 2) * (2 * rr + gap); pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5; q = rr if k % 2 == 0 else rr * 0.42
            pts.append((cx + q * math.cos(ang), cy + q * math.sin(ang)))
        d.polygon(pts, fill=(214, 168, 62))

    # 2 điện thoại nghiêng nhẹ, tràn mép dưới
    top = 335 + dy
    for i, (p, cat, ang, cx) in enumerate([(a.a1, a.cat1, 4, 318 - (20 if a.doc else 0)), (a.a2, a.cat2, -4, 762 + (20 if a.doc else 0))]):
        ph = dien_thoai(man_hinh(p), pw, cat).rotate(ang, resample=Image.BICUBIC, expand=True)
        x0 = cx - ph.width // 2; y0 = top + (0 if i == 0 else 22)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", ph.size, (30, 30, 40, 95)), (x0 + 10, y0 + 22), ph)
        o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
        o.alpha_composite(ph.crop((0, 0, ph.width, min(ph.height, H - y0))) if y0 >= 0 else ph, (x0, y0))
    o.convert("RGB").save(a.ra, quality=95)
    print("ra", a.ra)


if __name__ == "__main__":
    main()
