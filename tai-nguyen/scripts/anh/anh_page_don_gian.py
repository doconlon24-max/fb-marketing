# -*- coding: utf-8 -*-
"""ẢNH PAGE ĐƠN GIẢN – chuẩn sếp chốt 25/11/2026 (tai-nguyen/mau-thiet-ke/don-gian/README.md).
Ảnh thật để nguyên tràn khung (chỉ cắt theo tỉ lệ) + logo MR góc trên trái + icon Noel nhỏ góc trên phải
+ tiêu đề tuỳ chọn (pill chữ hoa + serif trắng, phần nhấn nghiêng vàng) + watermark mờ. KHÔNG frame/băng rôn.

  CHỮ SAU NGƯỜI: --chu-sau "Thank ~you" (đoạn sau ~ = nghiêng, màu đối: xám↔trắng) --mat-na nguoi.png [--chu-sau-y 0.09 --chu-sau-co 210]
  python anh_page_don_gian.py vao.jpg ra.jpg [--ti-le 3:4|4:5|4:3|1:1|9:16] [--cat x0,y0,x1,y1]
        [--logo trang|bac] [--pill "MAXFILL · SMILE LINES"] [--dong1 "Older than"] [--nhan "you feel?"]
        [--vi-tri-chu tren|duoi] [--che "x,y,w"] [--khong-icon] [--khong-watermark]
  --cat: cắt vùng ảnh gốc trước (toạ độ ảnh gốc) rồi mới đưa về tỉ lệ (cắt giữa).
  --che: dán sticker người tuyết che mặt (toạ độ ảnh gốc, w = bề ngang sticker); nhiều mặt cách nhau bằng ;
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
KHO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FONT = os.path.join(KHO, "tai-nguyen", "thuong-hieu", "font")
WF = r"C:\Windows\Fonts"
CO = {"3:4": (1080, 1440), "4:5": (1080, 1350), "4:3": (1440, 1080), "1:1": (1080, 1080), "9:16": (1080, 1920), "1:2": (1080, 2160)}


# TÔNG XÁM – TRẮNG (sếp chốt 20/11, nhắc lại 25/11): chữ chỉ trắng / xám, KHÔNG vàng
TRANG, BAC, XAM, XAM_NHAT = (255, 255, 255), (214, 214, 218), (88, 88, 92), (130, 130, 136)


def f(name, size):
    for p in (os.path.join(FONT, name), os.path.join(WF, name)):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def logo(mau):
    import sys
    sys.path.insert(0, HERE)
    from ghep_khung_xam_logo_bac import logo_bac
    L = logo_bac()
    if mau == "trang":
        a = L.getchannel("A")
        L = Image.new("RGBA", L.size, (255, 255, 255, 255))
        L.putalpha(a)
    return L


def cat_ti_le(im, W, H):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((l, t, l + W, t + H))


def do_sang(im, box):
    return float(np.array(im.crop(box).convert("L")).mean())


def bong_chu(o, xy, txt, font, fill, r=6, alpha=190):
    sh = Image.new("RGBA", o.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 3), txt, font=font, fill=(0, 0, 0, alpha))
    o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(r)))
    ImageDraw.Draw(o).text(xy, txt, font=font, fill=fill)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vao"); ap.add_argument("ra")
    ap.add_argument("--ti-le", default="3:4", choices=list(CO))
    ap.add_argument("--cat", default="")
    ap.add_argument("--logo", default="", choices=["", "trang", "bac"])
    ap.add_argument("--pill", default=""); ap.add_argument("--dong1", default=""); ap.add_argument("--nhan", default="")
    ap.add_argument("--vi-tri-chu", default="tren", choices=["tren", "duoi"])
    ap.add_argument("--y", type=float, default=-1, help="đỉnh khối chữ theo tỉ lệ chiều cao (ghi đè --vi-tri-chu)")
    ap.add_argument("--x-tam", type=float, default=0.5, help="tâm ngang khối chữ theo tỉ lệ bề ngang")
    ap.add_argument("--co", type=float, default=1.0, help="hệ số cỡ chữ tiêu đề")
    ap.add_argument("--che", default="")
    ap.add_argument("--sticker", default="sticker_che_mat.png", help="file sticker che mặt trong thư mục anh/ – MẶC ĐỊNH sticker_che_mat.png = tim 2D trắng bạc đội mũ Noel, chuông vàng (sếp chọn 29/11)")
    ap.add_argument("--chu-sau", default="", help="CHỮ TO ĐẶT SAU NGƯỜI (người đè lên chữ), dòng cách bằng |; dòng bắt đầu bằng ~ = in nghiêng vàng")
    ap.add_argument("--mat-na", default="", help="mặt nạ người (trắng = người, cùng cỡ ảnh gốc) – bắt buộc khi dùng --chu-sau")
    ap.add_argument("--dong-duoi", default="", help="câu phụ ở ĐÁY ảnh, đè trước người (Bodoni, đoạn sau ~ nghiêng màu đối)")
    ap.add_argument("--dong-duoi-co", type=int, default=66); ap.add_argument("--dong-duoi-y", type=float, default=-1)
    ap.add_argument("--chu-sau-y", type=float, default=0.09); ap.add_argument("--chu-sau-co", type=int, default=210)
    ap.add_argument("--chu-sau-mau", default="", help="mặc định tự chọn: tường sáng → xám than, tường tối → trắng (tông XÁM–TRẮNG, không vàng)")
    ap.add_argument("--khong-icon", action="store_true"); ap.add_argument("--khong-watermark", action="store_true")
    a = ap.parse_args()
    W, H = CO[a.ti_le]
    im = Image.open(a.vao).convert("RGB")
    stk = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for che1 in filter(None, a.che.split(";")):  # nhiều mặt: "x,y,w;x,y,w" (27/11)
        x, y, w = map(int, che1.split(","))
        s = Image.open(os.path.join(HERE, a.sticker))
        s = s.resize((w, round(s.height * w / s.width)), Image.LANCZOS)
        stk.alpha_composite(s, (x - w // 2, int(y - s.height * 0.6)))
    mk = Image.open(a.mat_na).convert("L").resize(im.size) if a.mat_na else None
    if a.cat:
        bx = tuple(map(int, a.cat.split(",")))
        im, stk = im.crop(bx), stk.crop(bx)
        mk = mk.crop(bx) if mk else None
    o = cat_ti_le(im, W, H).convert("RGBA"); stk = cat_ti_le(stk, W, H)
    k = W / 1080  # hệ số cỡ theo bề ngang chuẩn 1080
    if a.chu_sau and mk:
        goc = o.copy(); mk = cat_ti_le(mk, W, H).filter(ImageFilter.GaussianBlur(1.5))
        sang = do_sang(o, (0, round(H * a.chu_sau_y), W, round(H * (a.chu_sau_y + .15)))) > 150
        mau = tuple(int(v) for v in a.chu_sau_mau.split(",")) if a.chu_sau_mau else (XAM if sang else TRANG)
        phu = XAM_NHAT if sang else BAC
        y = round(H * a.chu_sau_y)
        # mỗi dòng chia đoạn bằng "~": đoạn thường = Bodoni đậm màu chính (xám/trắng), đoạn sau "~" = Bodoni đậm nghiêng màu đối (nửa xám nửa trắng – sếp 25/11)
        doi = TRANG if mau == XAM else XAM
        for dong in a.chu_sau.split("|"):
            co = round(a.chu_sau_co * k)
            fd, fn = f("VBODONB.TTF", co), f("VBODONBI.TTF", co)
            doan = [(i % 2 == 1, t) for i, t in enumerate(dong.split("~")) if t]
            dd = ImageDraw.Draw(o)
            tong = sum(dd.textlength(t, font=fn if ng else fd) for ng, t in doan)
            x = (W - tong) / 2
            for ng, t in doan:
                fo = fn if ng else fd; col = doi if ng else mau
                bong_chu(o, (x, y), t, fo, col, r=10, alpha=(150 if col == TRANG else 50))
                x += dd.textlength(t, font=fo)
            y += round(co * 1.02)
        o.paste(goc, (0, 0), mk)  # người đè lên chữ
    o.alpha_composite(stk)
    if a.dong_duoi:
        co = round(a.dong_duoi_co * k); fd, fn = f("VBODONB.TTF", co), f("VBODONBI.TTF", co)
        y = round(H * a.dong_duoi_y) if a.dong_duoi_y >= 0 else H - round(co * 1.25) - round(40 * k)
        # lớp tối mờ dần ở đáy cho chữ nổi (chữ luôn trắng/bạc)
        gh = H - y + round(90 * k); gr = np.linspace(0, 150, gh).astype(np.uint8)[:, None].repeat(W, 1)
        lop = Image.new("RGBA", (W, gh), (20, 20, 22, 0)); lop.putalpha(Image.fromarray(gr)); o.alpha_composite(lop, (0, H - gh))
        c1, c2 = TRANG, BAC
        doan = [(i % 2 == 1, t) for i, t in enumerate(a.dong_duoi.split("~")) if t]
        dd = ImageDraw.Draw(o); x = (W - sum(dd.textlength(t, font=fn if ng else fd) for ng, t in doan)) / 2
        for ng, t in doan:
            fo = fn if ng else fd; col = c2 if ng else c1
            bong_chu(o, (x, y), t, fo, col, r=8, alpha=170 if col != XAM else 60); x += dd.textlength(t, font=fo)
    m = round(34 * k)
    # logo góc trên trái: nền sáng → bạc, nền tối → trắng
    lg = logo(a.logo or ("bac" if do_sang(o, (0, 0, int(W * .3), int(H * .12))) > 150 else "trang"))
    lw = round(210 * k); lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
    if a.logo == "trang" or (not a.logo and do_sang(o, (0, 0, int(W * .3), int(H * .12))) <= 150):
        sh = Image.new("RGBA", o.size, (0, 0, 0, 0)); sh.paste(Image.new("RGBA", lg.size, (0, 0, 0, 110)), (m + 2, m + 3), lg)
        o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    o.alpha_composite(lg, (m, m))
    # icon Noel nhỏ góc trên phải
    if not a.khong_icon:
        ic = Image.open(os.path.join(HERE, "icon_noel.png"))
        iw = round(150 * k); ic = ic.resize((iw, round(ic.height * iw / ic.width)), Image.LANCZOS)
        o.alpha_composite(ic, (W - iw - m, m - round(6 * k)))
    # watermark mờ: chữ MERAH BEAUTY lặp chéo, rất nhạt
    if not a.khong_watermark:
        wm = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(wm); fw = f("Montserrat.ttf", round(34 * k))
        txt = "MERAH BEAUTY     "
        for yy in range(0, H * 2, round(210 * k)):
            d.text(((yy // round(210 * k)) % 2 * 160 * k, yy), txt * 12, font=fw, fill=(255, 255, 255, 26))
        wm = wm.rotate(28, resample=Image.BICUBIC).crop((W // 2, H // 2, W // 2 + W, H // 2 + H))
        o.alpha_composite(wm)
    # tiêu đề
    if a.pill or a.dong1 or a.nhan:
        kc = k * a.co; cxw = W * a.x_tam
        ft, fi, fp = f("georgiab.ttf", round(78 * kc)), f("georgiaz.ttf", round(78 * kc)), f("Montserrat.ttf", round(26 * k))
        d = ImageDraw.Draw(o)
        hang = []
        if a.pill: hang.append(("pill", a.pill))
        for s_ in filter(None, a.dong1.split("|")): hang.append(("t", s_))
        for s_ in filter(None, a.nhan.split("|")): hang.append(("i", s_))
        cao = sum((round(56 * k) if t == "pill" else round(92 * kc)) for t, _ in hang)
        y = round(H * a.y) if a.y >= 0 else (round(H * 0.14) if a.vi_tri_chu == "tren" else H - cao - round(H * 0.05))
        for t, s in hang:
            if t == "pill":
                s2 = "  ".join(s.upper().split(" ")) if False else s.upper()
                tw = d.textlength(s2, font=fp) + 1.5 * len(s2) * k; ph = round(46 * k); pw = round(tw + 44 * k)
                pl = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=(40, 40, 40, 170))
                x0 = int(cxw - pw / 2); o.alpha_composite(pl, (x0, y))
                xx = x0 + 22 * k
                for ch in s2:
                    ImageDraw.Draw(o).text((xx, y + ph / 2), ch, font=fp, fill=(255, 255, 255), anchor="lm"); xx += d.textlength(ch, font=fp) + 1.5 * k
                y += round(56 * k)
            else:
                fo, col = (ft, TRANG) if t == "t" else (fi, BAC)
                tw = d.textlength(s, font=fo)
                bong_chu(o, (cxw - tw / 2, y), s, fo, col)
                y += round(92 * kc)
    o.convert("RGB").save(a.ra, quality=95)
    print("ra", a.ra, (W, H))


if __name__ == "__main__":
    main()
