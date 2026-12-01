# -*- coding: utf-8 -*-
"""Ghép ẢNH GỐC (review/feedback/tin nhắn) lên NỀN do ChatGPT vẽ sẵn tiêu đề (sếp chốt 28/11/2026).
Nền ChatGPT: phong cách mẫu sếp (ruy băng đỏ, châu vàng, cây thông), tiêu đề có bóng, chừa vùng trống giữa.
Ảnh gốc dán thành "ảnh in" viền trắng, nghiêng nhẹ, bóng đổ mềm. Logo MR thật chèn nhỏ.
  ngang 2 ảnh dọc:  python ghep_anh_len_nen_ai.py nen.png ra.jpg --anh a1.jpg a2.jpg
  xếp chồng:        python ghep_anh_len_nen_ai.py nen.png ra.jpg --anh a1.png a2.png --doc --cat "l,t,r,b" "l,t,r,b"
"""
import os, sys, argparse, numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1080


def anh_in(im, w, vien=14, bo=10):
    h = round(im.height * w / im.width)
    im = im.convert("RGB").resize((w, h), Image.LANCZOS)
    o = Image.new("RGBA", (w + 2 * vien, h + 2 * vien), (0, 0, 0, 0))
    ImageDraw.Draw(o).rounded_rectangle((0, 0, o.width - 1, o.height - 1), bo, fill=(255, 255, 255, 255))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), max(2, bo - 4), fill=255)
    o.paste(im, (vien, vien), m)
    return o


def dan(nen, the, cx, cy, goc):
    t = the.rotate(goc, resample=Image.BICUBIC, expand=True)
    x, y = round(cx - t.width / 2), round(cy - t.height / 2)
    sh = Image.new("RGBA", nen.size, (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", t.size, (0, 0, 0, 80)), (x + 6, y + 12), t)
    nen.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    nen.alpha_composite(t, (x, y))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nen"); ap.add_argument("ra")
    ap.add_argument("--anh", nargs=2, required=True)
    ap.add_argument("--cat", nargs=2, default=None, help="vùng cắt l,t,r,b cho từng ảnh (vd bỏ tên khách ở tin nhắn)")
    ap.add_argument("--doc", action="store_true")
    ap.add_argument("--vung", default="0.30,0.86", help="khoảng cao (tỉ lệ) vùng trống để đặt ảnh")
    ap.add_argument("--logo", default="0.045,0.905", help="vị trí logo x,y (tỉ lệ), 'khong' để bỏ")
    a = ap.parse_args()

    nb = Image.open(a.nen).convert("RGB"); s = max(W / nb.width, H / nb.height)
    nb = nb.resize((round(nb.width * s), round(nb.height * s)), Image.LANCZOS)
    o = nb.crop(((nb.width - W) // 2, (nb.height - H) // 2, (nb.width - W) // 2 + W, (nb.height - H) // 2 + H)).convert("RGBA")
    ims = [Image.open(p) for p in a.anh]
    if a.cat:
        ims = [im.crop(tuple(int(v) for v in c.split(","))) for im, c in zip(ims, a.cat)]
    y0, y1 = (float(v) * H for v in a.vung.split(","))
    if a.doc:
        gap = 22
        w = 860
        hs = [round(im.height * w / im.width) + 20 for im in ims]
        k = min(1, (y1 - y0 - gap) / sum(hs)); w = round(w * k); hs = [round(h * k) for h in hs]
        y = y0 + (y1 - y0 - gap - sum(hs)) / 2
        for im, h, g in zip(ims, hs, (1.2, -1.0)):
            dan(o, anh_in(im, w - 20, vien=10, bo=12), W / 2, y + h / 2, g); y += h + gap
    else:
        hmax = y1 - y0
        w = min(400, round((hmax - 28) * ims[0].width / ims[0].height))
        for im, cx, g in zip(ims, (W / 2 - w / 2 - 22, W / 2 + w / 2 + 22), (3, -3)):
            dan(o, anh_in(im, w), cx, (y0 + y1) / 2, g)
    if a.logo != "khong":
        sys.path.insert(0, HERE)
        from ghep_khung_xam_logo_bac import logo_bac
        import cv2
        L = logo_bac(); al = L.getchannel("A"); A = np.array(al)
        n, lab, st, _ = cv2.connectedComponentsWithStats((A > 60).astype(np.uint8), 8)
        A[~np.isin(lab, [i for i in range(1, n) if st[i][4] >= 100])] = 0
        al = Image.fromarray(A); bb = al.getbbox(); L = L.crop(bb); al = al.crop(bb)
        L = Image.new("RGBA", L.size, (44, 44, 48, 255)); L.putalpha(al)
        lw = 110; L = L.resize((lw, round(L.height * lw / L.width)), Image.LANCZOS)
        lx, ly = round(float(a.logo.split(",")[0]) * W), round(float(a.logo.split(",")[1]) * H)
        qm = Image.new("L", (W, H), 0); ImageDraw.Draw(qm).rounded_rectangle((lx - 18, ly - 14, lx + lw + 18, ly + L.height + 14), 30, fill=235)
        o.paste(Image.new("RGBA", (W, H), (253, 253, 253, 255)), (0, 0), qm.filter(ImageFilter.GaussianBlur(14)))
        o.alpha_composite(L, (lx, ly))
    o.convert("RGB").save(a.ra, quality=95)
    print("ra", a.ra)


if __name__ == "__main__":
    main()
