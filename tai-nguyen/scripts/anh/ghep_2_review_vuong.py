# -*- coding: utf-8 -*-
"""Ảnh VUÔNG 1080x1080 ghép 2 ảnh review (Google Maps…) – tối giản, tiêu đề nổi bật (28/11/2026).
Nền xám-trắng trơn (không khung/băng rôn), logo MR than góc trái, icon Noel nhỏ góc phải,
tiêu đề serif đậm + dòng sao, 2 ảnh review cắt cận phần chữ, bo góc + bóng nhẹ.
python ghep_2_review_vuong.py anh1.jpg "l,t,r,b" anh2.jpg "l,t,r,b" ra.jpg [--tieu-de ...] [--phu ...] [--pill ...]"""
import os, sys, argparse, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
KHO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT = os.path.join(KHO, "tai-nguyen", "thuong-hieu", "font")
W = H = 1080
THAN, XAM = (44, 44, 48), (120, 120, 126)


def f(name, size):
    for p in (os.path.join(FONT, name), os.path.join(r"C:\Windows\Fonts", name)):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def sao(d, cx, cy, r, fill):
    import math
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def the_anh(im, box, w, h, bo=24):
    im = im.crop(box)
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((l, t, l + w, t + h)).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), bo, fill=255)
    im.putalpha(m)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a1"); ap.add_argument("b1"); ap.add_argument("a2"); ap.add_argument("b2"); ap.add_argument("ra")
    ap.add_argument("--pill", default="GOOGLE MAPS REVIEWS")
    ap.add_argument("--tieu-de", default="Real Words From|Our Clients")
    ap.add_argument("--phu", default="5-STAR REVIEWS ON GOOGLE MAPS")
    ap.add_argument("--nen", default="", help="ảnh nền (ChatGPT vẽ, sếp chốt 28/11 cho ảnh review/feedback)")
    ap.add_argument("--doc", action="store_true", help="2 ảnh xếp chồng dọc (ảnh chụp màn hình ngang, vd tin nhắn)")
    a = ap.parse_args()

    # nền xám-trắng chuyển nhẹ
    yy = np.linspace(0, 1, H)[:, None]
    g = (247 - 14 * yy) * np.ones((1, W))
    o = Image.fromarray(np.dstack([g, g, g + 1]).clip(0, 255).astype(np.uint8)).convert("RGBA")
    if a.nen:  # nền ChatGPT: cắt vuông, phủ trắng mờ vùng tiêu đề cho chữ nổi
        nb = Image.open(a.nen).convert("RGB"); s_ = max(W / nb.width, H / nb.height)
        nb = nb.resize((round(nb.width * s_), round(nb.height * s_)), Image.LANCZOS)
        l_, t_ = (nb.width - W) // 2, (nb.height - H) // 2
        o = nb.crop((l_, t_, l_ + W, t_ + H)).convert("RGBA")
        vm = Image.new("L", (W, H), 0); ImageDraw.Draw(vm).ellipse((170, 40, 910, 380), fill=150)
        o.paste(Image.new("RGBA", (W, H), (250, 250, 251, 255)), (0, 0), vm.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(o)

    # watermark rất nhạt
    wm = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); dw = ImageDraw.Draw(wm); fw = f("Montserrat.ttf", 30)
    for i, y in enumerate(range(0, H * 2, 200)):
        dw.text((i % 2 * 150, y), "MERAH BEAUTY     " * 12, font=fw, fill=(0, 0, 0, 10))
    o.alpha_composite(wm.rotate(28, resample=Image.BICUBIC).crop((W // 2, H // 2, W // 2 + W, H // 2 + H)))

    # logo than góc trái
    sys.path.insert(0, HERE)
    from ghep_khung_xam_logo_bac import logo_bac
    L = logo_bac(); al = L.getchannel("A")
    import cv2  # bỏ chấm lẻ quanh logo
    A = np.array(al); n, lab, st_, _ = cv2.connectedComponentsWithStats((A > 60).astype(np.uint8), 8)
    A[~np.isin(lab, [i for i in range(1, n) if st_[i][4] >= 100])] = 0
    al = Image.fromarray(A); bb = al.getbbox(); L = L.crop(bb); al = al.crop(bb)
    L = Image.new("RGBA", L.size, THAN + (255,)); L.putalpha(al)
    lw = 120; L = L.resize((lw, round(L.height * lw / L.width)), Image.LANCZOS)
    if a.nen:  # quầng trắng mềm sau logo cho nổi trên cành thông
        qm = Image.new("L", (W, H), 0); ImageDraw.Draw(qm).ellipse((10, 10, 70 + lw, 60 + L.height), fill=235)
        o.paste(Image.new("RGBA", (W, H), (252, 252, 252, 255)), (0, 0), qm.filter(ImageFilter.GaussianBlur(22)))
    o.alpha_composite(L, (40, 34))
    # icon Noel nhỏ góc phải (nền ChatGPT đã có trang trí Noel → bỏ)
    ic = None if a.nen else  Image.open(os.path.join(HERE, "icon_noel.png")).convert("RGBA")
    if ic is not None:
        iw = 120; ic = ic.resize((iw, round(ic.height * iw / ic.width)), Image.LANCZOS)
        o.alpha_composite(ic, (W - iw - 36, 26))

    # tiêu đề
    y = 92
    fp = f("Montserrat.ttf", 22)
    s2 = a.pill.upper(); sp = 3
    tw = sum(d.textlength(c, font=fp) + sp for c in s2) - sp
    pw, ph = round(tw + 44), 42
    x0 = (W - pw) // 2
    d.rounded_rectangle((x0, y, x0 + pw, y + ph), ph // 2, fill=THAN)
    xx = x0 + 22
    for c in s2:
        d.text((xx, y + ph / 2), c, font=fp, fill=(255, 255, 255), anchor="lm"); xx += d.textlength(c, font=fp) + sp
    y += ph + 18
    ft = f("georgiab.ttf", 64)
    for dong in a.tieu_de.split("|"):
        d.text((W / 2, y), dong, font=ft, fill=THAN, anchor="mt"); y += 74
    y += 6
    fs = f("Montserrat.ttf", 23)
    txt = a.phu
    tw2 = d.textlength(txt, font=fs)
    r = 13; n = 5; gap = 6; sw = n * 2 * r + (n - 1) * gap
    tot = sw + 16 + tw2; x = (W - tot) / 2
    for i in range(n):
        sao(d, x + r + i * (2 * r + gap), y + r, r, (70, 70, 74))
    d.text((x + sw + 16, y + r), txt, font=fs, fill=(80, 80, 86), anchor="lm")
    y += 2 * r + 30

    # 2 ảnh review
    if a.doc:  # xếp chồng: rộng 960, cao theo tỉ lệ vùng cắt, căn giữa khoảng còn lại
        cw, gap2 = 960, 26
        bs = [tuple(int(v) for v in b.split(",")) for b in (a.b1, a.b2)]
        hs = [round(cw * (b[3] - b[1]) / (b[2] - b[0])) for b in bs]
        k_ = min(1, (H - y - 40 - gap2) / sum(hs)); cw2 = round(cw * k_); hs = [round(h * k_) for h in hs]
        yy0 = y + (H - y - 40 - gap2 - sum(hs)) // 2
        for p, b, h in zip((a.a1, a.a2), bs, hs):
            the = the_anh(Image.open(p).convert("RGB"), b, cw2, h, bo=20)
            x = (W - cw2) // 2
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sh.paste(Image.new("RGBA", the.size, (0, 0, 0, 60)), (x, yy0 + 8), the)
            o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
            o.alpha_composite(the, (x, yy0))
            ImageDraw.Draw(o).rounded_rectangle((x, yy0, x + cw2 - 1, yy0 + h - 1), 20, outline=(214, 214, 218), width=2)
            yy0 += h + gap2
        o.convert("RGB").save(a.ra, quality=95); print("ra", a.ra, "doc", cw2, hs); return
    cw, gap2 = 480, 34
    ch = H - y - 44
    xs = [(W - 2 * cw - gap2) // 2, (W - 2 * cw - gap2) // 2 + cw + gap2]
    for x, (p, b) in zip(xs, [(a.a1, a.b1), (a.a2, a.b2)]):
        the = the_anh(Image.open(p).convert("RGB"), tuple(int(v) for v in b.split(",")), cw, ch)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", the.size, (0, 0, 0, 70)), (x, y + 10), the)
        o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
        o.alpha_composite(the, (x, y))
    o.convert("RGB").save(a.ra, quality=95)
    print("ra", a.ra, "the", cw, ch)


if __name__ == "__main__":
    main()
