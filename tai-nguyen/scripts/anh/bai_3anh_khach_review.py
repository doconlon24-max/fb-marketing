# -*- coding: utf-8 -*-
"""Bài 3 ảnh page: ẢNH 1 = khách (dọc 3:4, đăng đầu → FB xếp 1 ảnh dọc lớn + 2 ảnh ngang bên cạnh),
ẢNH 2-3 = review/feedback (ngang 4:3, cắt cận phần review cho đọc được). Khung nền MỎNG – ảnh chiếm ~87-90%
(sếp yêu cầu 25/11/2026, bài 20261125-1700). Tông xám trắng + icon Giáng sinh nhỏ ở dải chữ.

  python bai_3anh_khach_review.py <thu_muc_ra> <anh_khach.jpg> <review1.jpg> <review2.jpg>
      [--che "x,y,r"] [--cat1 "x0,y0,x1,y1"] [--cat2 "x0,y0,x1,y1"] [--ten "YYYY-MM-DD_HHhMM"]
--che: che mặt khách bằng sticker Noel (toạ độ ảnh gốc, r nhỏ = chỉ che mặt, không che tóc/bảng).
--cat1/--cat2: vùng cắt review (toạ độ ảnh gốc), tự nới cho đúng tỉ lệ ô.
"""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ghep_khung_xam_logo_bac import logo_bac, che_mat  # noqa: E402

F = r"C:\Windows\Fonts"
SCRIPT = os.path.join(F, "MTCORSVA.TTF")
SERIF, SERIF_B, SERIF_I, EMOJI = (os.path.join(F, n) for n in ("georgia.ttf", "georgiab.ttf", "georgiai.ttf", "seguiemj.ttf"))
CHU = (60, 60, 64)
DO = (178, 34, 44)


def nen(w, h):
    g = Image.linear_gradient("L").resize((w, h))
    a = Image.new("RGB", (w, h), (247, 247, 247))
    b = Image.new("RGB", (w, h), (226, 226, 228))
    return Image.composite(b, a, g)


def emoji(out, ch, xy, size):
    f = ImageFont.truetype(EMOJI, 109)
    t = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((10, 0), ch, font=f, embedded_color=True)
    t = t.crop(t.getbbox()).resize((size, size), Image.LANCZOS)
    out.paste(t, xy, t)


def khung_anh(out, p, box, r=22):
    """Dán ảnh bo góc + viền bạc mảnh + bóng nhẹ vào box (x0,y0,x1,y1), cắt phủ kín."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 2, y0 + 6, x1 + 2, y1 + 6), r, fill=80)
    out.paste(Image.new("RGB", out.size, (150, 150, 150)), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(out).rounded_rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), r + 3, fill=(196, 196, 200))
    s = max(w / p.width, h / p.height)
    q = p.resize((round(p.width * s) + 1, round(p.height * s) + 1), Image.LANCZOS)
    l, t = (q.width - w) // 2, (q.height - h) // 2
    q = q.crop((l, t, l + w, t + h))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    out.paste(q, (x0, y0), m)


def chu_giua(d, y, txt, font, fill, W, gian=0):
    if gian:
        ws = [d.textlength(c, font=font) for c in txt]
        tw = sum(ws) + gian * (len(txt) - 1)
        x = (W - tw) / 2
        for c, cw in zip(txt, ws):
            d.text((x, y), c, font=font, fill=fill)
            x += cw + gian
    else:
        d.text(((W - d.textlength(txt, font=font)) / 2, y), txt, font=font, fill=fill)


def cat_ti_le(p, box, ti_le):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if w / h > ti_le:
        nh = w / ti_le; y0 -= (nh - h) / 2; y1 = y0 + nh
    else:
        nw = h * ti_le; x0 -= (nw - w) / 2; x1 = x0 + nw
    return p.crop((int(x0), int(y0), int(x1), int(y1)))


def anh_khach(p, ra):
    W, H, S, TOP, BOT = 1080, 1440, 18, 104, 62
    out = nen(W, H)
    khung_anh(out, p, (S, TOP, W - S, H - BOT))
    d = ImageDraw.Draw(out)
    lg = logo_bac(); lg = lg.resize((int(lg.width * 54 / lg.height), 54), Image.LANCZOS)
    out.paste(lg, (S + 8, 24), lg)
    chu_giua(d, 6, "Merry Christmas", ImageFont.truetype(SCRIPT, 60), DO, W)
    chu_giua(d, 72, "THANK YOU FOR CHOOSING MERAH", ImageFont.truetype(SERIF, 19), CHU, W, gian=3)
    emoji(out, "🎄", (W - S - 58, 22), 54)
    chu_giua(d, H - BOT + 14, "Christmas gifts up to 10,000 PESO  •  Makati City  •  {{SO_DIEN_THOAI}}",
             ImageFont.truetype(SERIF_I, 26), CHU, W)
    emoji(out, "🎁", (S + 6, H - BOT + 12), 36); emoji(out, "🎁", (W - S - 42, H - BOT + 12), 36)
    out.save(ra, quality=94)


def anh_review(p, ra):
    W, H, S, TOP = 1080, 810, 16, 78
    out = nen(W, H)
    khung_anh(out, p, (S, TOP, W - S, H - S), r=18)
    d = ImageDraw.Draw(out)
    chu_giua(d, 14, "WHAT OUR CLIENTS SAY", ImageFont.truetype(SERIF_B, 38), CHU, W, gian=2)
    d.text((W - S - 190, 22), "★★★★★", font=ImageFont.truetype(r"C:\Windows\Fonts\seguisym.ttf", 30), fill=(222, 170, 40))
    emoji(out, "🎄", (S + 8, 14), 48)
    out.save(ra, quality=94)


def bon(s):
    return [float(v) for v in s.split(",")]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("ra"); a.add_argument("khach"); a.add_argument("rv1"); a.add_argument("rv2")
    a.add_argument("--che"); a.add_argument("--cat1"); a.add_argument("--cat2"); a.add_argument("--ten", default="bai")
    g = a.parse_args()
    os.makedirs(g.ra, exist_ok=True)
    k = Image.open(g.khach).convert("RGB")
    if g.che:
        k = che_mat(k.convert("RGBA"), [tuple(bon(g.che))]).convert("RGB")
    anh_khach(k, os.path.join(g.ra, f"{g.ten}_ANH1.jpg"))
    tl = (1080 - 32) / (810 - 78 - 16)
    for i, (f, c) in enumerate(((g.rv1, g.cat1), (g.rv2, g.cat2)), 2):
        p = Image.open(f).convert("RGB")
        if c:
            p = cat_ti_le(p, bon(c), tl)
        anh_review(p, os.path.join(g.ra, f"{g.ten}_ANH{i}.jpg"))
    print("xong", g.ra)
