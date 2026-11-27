# -*- coding: utf-8 -*-
"""Bài 3 ảnh khách + review kiểu BĂNG RÔN NOEL theo mẫu sếp gửi 25/11/2026 (bài 20261125-1700 v4):
nền trắng bokeh, ruy băng đỏ 2 góc trên, cành thông + châu đỏ/vàng + đèn ấm ở góc, logo MR bạc,
chữ "Merry Christmas" bạc kiểu thư pháp, dòng "THANK YOU FOR CHOOSING MERAH" có gạch 2 bên.
Ảnh 1 (3:4): khách tách nền (mask) đặt lên nền bokeh, CHE MẶT BẰNG TRÁI TIM HỒNG to kín trán→cằm.
Ảnh 2-3 (4:3): dải "WHAT OUR CLIENTS SAY" + review cắt cận, bo góc viền bạc.

  python bai_khach_banner_noel.py <ra_dir> <khach.jpg> <mask.png> <rv1.jpg> <rv2.jpg>
      --tim "x,y,w" --cat1 "x0,y0,x1,y1" --cat2 "x0,y0,x1,y1" [--ten YYYY-MM-DD_HHhMM]
"""
import argparse, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ghep_khung_xam_logo_bac import logo_bac  # noqa: E402

F = r"C:\Windows\Fonts"
TH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "thuong-hieu", "font")
SCRIPT = os.path.join(F, "MTCORSVA.TTF")
CINZEL = os.path.join(TH, "Cinzel.ttf")
DO, DO_T, VANG = (170, 18, 30), (110, 8, 18), (214, 172, 92)


def font(p, s):
    return ImageFont.truetype(p, s)


def nen_bokeh(w, h, seed=3):
    r = random.Random(seed)
    g = Image.linear_gradient("L").resize((w, h)).point(lambda v: 252 - v * 18 // 255)
    im = Image.merge("RGB", (g, g, g.point(lambda v: min(255, v + 2)))).convert("RGBA")
    for c, nn in (((255, 255, 255), 9000), ((246, 232, 205), 40000)):
        a = Image.new("L", (w, h), 0); d = ImageDraw.Draw(a)
        for _ in range(int(w * h / nn)):
            x, y, rr = r.uniform(0, w), r.uniform(0, h), r.uniform(8, 38)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=r.randint(70, 160))
        lay = Image.new("RGBA", (w, h), c + (0,)); lay.putalpha(a.filter(ImageFilter.GaussianBlur(7)))
        im.alpha_composite(lay)
    a = Image.new("L", (w, h), 0); d = ImageDraw.Draw(a)
    for _ in range(int(w * h / 30000)):
        x, y = r.uniform(0, w), r.uniform(0, h)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=200)
    sp = Image.new("RGBA", (w, h), (255, 220, 150, 0)); sp.putalpha(a.filter(ImageFilter.GaussianBlur(1.2)))
    im.alpha_composite(sp)
    return im


def _bez(p0, p1, p2, n=80):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def ruy_bang(im, p0, p1, p2, wd):
    """Dải lụa đỏ cong, viền vàng, có ánh sáng giữa."""
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = _bez(p0, p1, p2)
    d.line(pts, fill=VANG + (255,), width=wd + 6, joint="curve")
    d.line(pts, fill=DO_T + (255,), width=wd, joint="curve")
    d.line(pts, fill=DO + (255,), width=int(wd * 0.75), joint="curve")
    d.line(pts, fill=(222, 60, 70, 255), width=max(2, int(wd * 0.25)), joint="curve")
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).line([(x, y - wd * 0.15) for x, y in pts], fill=(255, 170, 170, 150), width=max(2, wd // 8))
    lay.alpha_composite(hl.filter(ImageFilter.GaussianBlur(2)))
    sh = lay.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.35)
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", im.size, 60)] * 3 + [sh]), (0, 0))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.6)))


def canh_thong(im, base, ang, dai, seed):
    r = random.Random(seed)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def nhanh(x, y, a, L, lv):
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        d.line([(x, y), (ex, ey)], fill=(70, 50, 30, 255), width=max(2, int(L / 45)))
        for k in range(int(L / 3.2)):
            t = k / (L / 3.2); px, py = x + (ex - x) * t, y + (ey - y) * t
            for s in (-1, 1):
                aa = a + s * r.uniform(0.6, 1.1); nl = r.uniform(L * 0.10, L * 0.17) * (1 - 0.4 * t)
                c = r.choice([(22, 70, 40), (30, 88, 50), (18, 58, 34), (44, 104, 62)])
                d.line([(px, py), (px + math.cos(aa) * nl, py + math.sin(aa) * nl)], fill=c + (255,), width=2)
        if lv < 2:
            for t in (0.35, 0.6, 0.8):
                nhanh(x + (ex - x) * t, y + (ey - y) * t, a + r.choice([-1, 1]) * r.uniform(0.5, 0.9), L * 0.45, lv + 1)
    for k in range(3):
        nhanh(base[0], base[1], ang + (k - 1) * 0.45, dai * r.uniform(0.8, 1.0), 0)
    sh = lay.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 0.3)
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", im.size, 30)] * 3 + [sh]))
    im.alpha_composite(lay)


def chau(im, x, y, rr, mau):
    sz = int(rr * 2 + 8)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(float)
    cx = cy = sz / 2
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rr
    hx, hy = cx - rr * 0.35, cy - rr * 0.4
    hd = np.sqrt((xx - hx) ** 2 + (yy - hy) ** 2) / rr
    base = np.array(mau, float); toi = base * 0.35
    shade = np.clip(1 - dist * 0.85, 0, 1)[..., None]
    rgb = toi + (base - toi) * shade
    rgb = rgb + np.clip(1 - hd * 2.6, 0, 1)[..., None] * (255 - rgb) * 0.95
    a = np.clip((1 - dist) * rr, 0, 1) * 255
    ball = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(ball)
    for k in range(-2, 3):                                      # hoa văn vàng mảnh
        d.arc([cx - rr * 0.95, cy - rr * (0.25 + 0.06 * k), cx + rr * 0.95, cy + rr * (0.35 + 0.06 * k)], 10, 170, fill=VANG + (150,), width=1)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([x - rr + 4, y - rr + 8, x + rr + 4, y + rr + 8], fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    im.alpha_composite(ball, (int(x - cx), int(y - cy)))
    ImageDraw.Draw(im).rectangle([x - rr * 0.22, y - rr - rr * 0.18, x + rr * 0.22, y - rr + 3], fill=VANG + (255,))


def den(im, pts):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y in pts:
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 210, 120, 120))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    for x, y in pts:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 245, 210, 255))


def goc_noel(im, trai, s=1.0, seed=1, duoi=False):
    """Cụm góc: cành thông + 3-4 châu + đèn. trai=True góc trái."""
    W, H = im.size; sg = 1 if trai else -1
    x0 = 0 if trai else W; y0 = H if duoi else 0
    a = (0.15 if trai else math.pi - 0.15) * (1 if not duoi else -1) if not duoi else (-0.35 if trai else math.pi + 0.35)
    canh_thong(im, (x0 - sg * 20, y0 + (30 if duoi else -20)), a + (0.35 * sg if not duoi else 0), 300 * s, seed)
    canh_thong(im, (x0 - sg * 30, y0 + (-60 if duoi else 70) * s), a + (-0.1 * sg if not duoi else -0.25 * sg), 230 * s, seed + 5)
    dy = -1 if duoi else 1
    for (dx, yy, rr, m) in [(95, 95, 34, (196, 24, 38)), (165, 150, 24, (220, 176, 84)), (60, 165, 26, (196, 24, 38)), (205, 75, 18, (205, 205, 210))]:
        chau(im, x0 + sg * dx * s, y0 + dy * yy * s, rr * s, m)
    r = random.Random(seed)
    den(im, [(x0 + sg * r.uniform(20, 280) * s, y0 + dy * r.uniform(15, 210) * s) for _ in range(9)])


def chu_bac(im, txt, f, cx, y, bong=True):
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    bx = d0.textbbox((0, 0), txt, font=f); w, h = bx[2] - bx[0] + 20, bx[3] - bx[1] + 20
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((10 - bx[0], 10 - bx[1]), txt, font=f, fill=255)
    g = np.linspace(0, 1, h)[:, None]
    v = 205 - 95 * np.sin(g * math.pi) ** 1.5 + 30 * np.exp(-((g - 0.3) / 0.08) ** 2)
    v = np.repeat(np.clip(v, 0, 255), w, 1).astype(np.uint8)
    gr = Image.fromarray(v); rgb = Image.merge("RGB", (gr, gr, gr.point(lambda q: min(255, q + 6))))
    x = int(cx - w / 2)
    if bong:
        sh = Image.new("RGBA", (w, h), (40, 40, 48, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(3)).point(lambda q: q * 0.45))
        im.alpha_composite(sh, (x + 2, y + 4))
        vien = Image.new("RGBA", (w, h), (120, 120, 128, 0)); vien.putalpha(m.filter(ImageFilter.MaxFilter(3)))
        im.alpha_composite(vien, (x, y))
    t = rgb.convert("RGBA"); t.putalpha(m); im.alpha_composite(t, (x, y))
    return h


def dong_cam_on(im, txt, f, cx, y, gach=90, mau=(95, 95, 102)):
    d = ImageDraw.Draw(im)
    txt2 = " ".join(txt)  # giãn chữ
    w = d.textlength(txt2, font=f)
    d.text((cx - w / 2, y), txt2, font=f, fill=mau)
    my = y + f.size * 0.62
    d.line([(cx - w / 2 - 20 - gach, my), (cx - w / 2 - 20, my)], fill=mau, width=2)
    d.line([(cx + w / 2 + 20, my), (cx + w / 2 + 20 + gach, my)], fill=mau, width=2)


def tim(w):
    """Trái tim hồng bóng, viền trắng – che mặt thân thiện."""
    S = 4; n = w * S
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    x = (xx / n - 0.5) * 2.8; y = (0.55 - yy / n) * 2.8
    f = (x * x + y * y - 1) ** 3 - x * x * y ** 3
    m = Image.fromarray(((f <= 0) * 255).astype(np.uint8)).resize((w, w), Image.LANCZOS)
    bb = m.getbbox(); m = m.crop(bb)
    h = m.height; W2 = m.width
    vien = m.filter(ImageFilter.MaxFilter(15))
    pad = 30
    out = Image.new("RGBA", (W2 + pad * 2, h + pad * 2), (0, 0, 0, 0))
    vp = Image.new("L", out.size, 0); vp.paste(vien, (pad - 0, pad - 0))
    vp = vp.filter(ImageFilter.MaxFilter(9))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.putalpha(vp.filter(ImageFilter.GaussianBlur(10)).point(lambda q: q * 0.35))
    out.alpha_composite(sh, (4, 8))
    wt = Image.new("RGBA", out.size, (255, 255, 255, 0)); wt.putalpha(vp); out.alpha_composite(wt)
    gy, gx = np.mgrid[0:h, 0:W2].astype(float)
    hd = np.sqrt(((gx - W2 * 0.3) / W2) ** 2 + ((gy - h * 0.25) / h) ** 2)
    base = np.array([226, 72, 120], float); toi = np.array([178, 34, 84], float)
    t = np.clip(gy / h * 0.9 + (gx / W2 - 0.5) * 0.2, 0, 1)[..., None]
    rgb = base * (1 - t) + toi * t
    rgb = rgb + np.clip(1 - hd * 4.2, 0, 1)[..., None] * (255 - rgb) * 0.7
    hh = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.array(m)]).astype(np.uint8), "RGBA")
    out.alpha_composite(hh, (pad, pad))
    return out


def banner_tren(im, cao, lon=True):
    W = im.size[0]
    k = cao / 360
    ruy_bang(im, (-40, 40 * k), (W * 0.18, 150 * k), (W * 0.40, -20), int(40 * k))
    ruy_bang(im, (W + 40, 40 * k), (W * 0.82, 150 * k), (W * 0.60, -20), int(40 * k))
    goc_noel(im, True, s=k * 0.8, seed=11); goc_noel(im, False, s=k * 0.8, seed=23)


def anh_khach(khach, mask, tim_xyw, W=1080, H=1440):
    im = nen_bokeh(W, H)
    banner_tren(im, 360)
    k = Image.open(khach).convert("RGB"); m = Image.open(mask).convert("L").filter(ImageFilter.GaussianBlur(1.5))
    tx, ty, tw = tim_xyw
    t = tim(int(tw)); kr = k.convert("RGBA"); kr.putalpha(m)
    kr.alpha_composite(t, (int(tx - t.width / 2), int(ty - t.height / 2)))
    kr.putalpha(ImageChops.lighter(m, t_alpha_full(t, k.size, tx, ty)))
    bb = m.getbbox(); top = bb[1]
    s = (H - 330) / (k.height - top)
    kr = kr.resize((int(k.width * s), int(k.height * s)), Image.LANCZOS)
    x = (W - kr.width) // 2 + 10; y = H - kr.height
    glow = Image.new("RGBA", (W, H), (255, 255, 255, 0)); a = Image.new("L", (W, H), 0)
    a.paste(kr.getchannel("A").filter(ImageFilter.GaussianBlur(40)), (x, y)); glow.putalpha(a.point(lambda q: q * 0.8))
    im.alpha_composite(glow)
    sh = Image.new("RGBA", (W, H), (60, 60, 70, 0)); a2 = Image.new("L", (W, H), 0)
    a2.paste(kr.getchannel("A").filter(ImageFilter.GaussianBlur(14)), (x + 14, y + 10)); sh.putalpha(a2.point(lambda q: q * 0.28))
    im.alpha_composite(sh)
    im.alpha_composite(kr, (x, y))
    # đầu băng rôn: logo + chữ (vẽ sau để nổi trên tóc nếu chạm)
    lg = logo_bac(); lg = lg.resize((int(lg.width * 92 / lg.height), 92), Image.LANCZOS)
    im.alpha_composite(lg, ((W - lg.width) // 2, 22))
    chu_bac(im, "Merry Christmas", font(SCRIPT, 116), W / 2, 116)
    dong_cam_on(im, "THANK YOU FOR CHOOSING MERAH", font(CINZEL, 24), W / 2, 262, gach=60)
    goc_noel(im, True, s=0.62, seed=41, duoi=True); goc_noel(im, False, s=0.62, seed=57, duoi=True)
    return im.convert("RGB")


def t_alpha_full(t, size, tx, ty):
    a = Image.new("L", size, 0); a.paste(t.getchannel("A"), (int(tx - t.width / 2), int(ty - t.height / 2)))
    return a


def cat_ti_le(p, box, tl):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if w / h < tl: w = h * tl
    else: h = w / tl
    x0 = max(0, min(p.width - w, cx - w / 2)); y0 = max(0, min(p.height - h, cy - h / 2))
    return p.crop((int(x0), int(y0), int(x0 + w), int(y0 + h)))


def anh_review(rv, cat, W=1080, H=810, seed=5):
    im = nen_bokeh(W, H, seed)
    ruy_bang(im, (-30, 20), (W * 0.10, 80), (W * 0.22, -14), 24)
    ruy_bang(im, (W + 30, 20), (W * 0.90, 80), (W * 0.78, -14), 24)
    goc_noel(im, True, s=0.5, seed=seed + 1); goc_noel(im, False, s=0.5, seed=seed + 2)
    chu_bac(im, "What Our Clients Say", font(SCRIPT, 76), W / 2, 10)
    d = ImageDraw.Draw(im)
    st = "★ ★ ★ ★ ★"; fs = font(os.path.join(F, "seguisym.ttf"), 26)
    d.text((W / 2 - d.textlength(st, font=fs) / 2, 100), st, font=fs, fill=(205, 160, 70))
    bx = (60, 142, W - 60, H - 26)
    bw, bh = bx[2] - bx[0], bx[3] - bx[1]
    p = cat_ti_le(Image.open(rv).convert("RGB"), cat, bw / bh).resize((bw, bh), Image.LANCZOS)
    m = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, bw - 1, bh - 1], 26, fill=255)
    sh = Image.new("RGBA", (W, H), (50, 50, 60, 0)); a = Image.new("L", (W, H), 0)
    a.paste(m.filter(ImageFilter.GaussianBlur(14)), (bx[0] + 6, bx[1] + 12)); sh.putalpha(a.point(lambda q: q * 0.4))
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([bx[0] - 5, bx[1] - 5, bx[2] + 5, bx[3] + 5], 30, fill=(250, 250, 252), outline=(176, 176, 184), width=2)
    pp = p.convert("RGBA"); pp.putalpha(m); im.alpha_composite(pp, bx[:2])
    goc_noel(im, True, s=0.42, seed=seed + 7, duoi=True); goc_noel(im, False, s=0.42, seed=seed + 9, duoi=True)
    return im.convert("RGB")


def bon(s):
    return [float(v) for v in s.split(",")]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    for n in ("ra", "khach", "mask", "rv1", "rv2"): a.add_argument(n)
    a.add_argument("--tim", required=True); a.add_argument("--cat1", required=True); a.add_argument("--cat2", required=True)
    a.add_argument("--ten", default="bai")
    g = a.parse_args(); os.makedirs(g.ra, exist_ok=True)
    anh_khach(g.khach, g.mask, bon(g.tim)).save(os.path.join(g.ra, f"{g.ten}_ANH1.jpg"), quality=93)
    anh_review(g.rv1, bon(g.cat1), seed=5).save(os.path.join(g.ra, f"{g.ten}_ANH2.jpg"), quality=93)
    anh_review(g.rv2, bon(g.cat2), seed=8).save(os.path.join(g.ra, f"{g.ten}_ANH3.jpg"), quality=93)
    print("xong")
