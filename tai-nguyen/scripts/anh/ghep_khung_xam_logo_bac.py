# -*- coding: utf-8 -*-
"""Ghép bài page tông XÁM – TRẮNG (sếp chốt 20/11/2026):
nền ChatGPT có các khung xám phẳng #D0D0D0 → dán ẢNH THẬT vào từng khung (trái → phải) + chèn logo MR xám bạc
(cắt từ avatar page `tai-nguyen/thuong-hieu/avatar-merah-xam-trang.jpg`) vào khoảng trống phía trên.

  python ghep_khung_xam_logo_bac.py <nen.png> <ra.jpg> anh1.jpg anh2.jpg [anh3.jpg ...] [--che "i:x,y,r;..."]
  --che: che mặt khách bằng sticker ông già Noel trên ẢNH THỨ i (đánh số từ 1), toạ độ theo ảnh gốc, r = bán kính.
Ra 1080x1350 (4:5) hoặc giữ tỉ lệ nền nếu nền 3:4 (1080x1440).
"""
import argparse, os
import cv2, numpy as np
from PIL import Image

KHO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
AVATAR = os.path.join(KHO, "tai-nguyen", "thuong-hieu", "avatar-merah-xam-trang.jpg")
SANTA = os.path.join(KHO, "tai-nguyen", "scripts", "video", "santa.png")


def logo_bac():
    """Cắt chữ MR + MERAH BEAUTY CENTER từ avatar, nền trắng → trong suốt (giữ ánh bạc)."""
    a = Image.open(AVATAR).convert("RGB")
    W, H = a.size
    c = a.crop((int(W * 0.19), int(H * 0.30), int(W * 0.82), int(H * 0.555)))
    g = np.array(c.convert("L")).astype(float)
    alpha = np.clip((235 - g) * 3.2, 0, 255).astype(np.uint8)
    rgba = np.dstack([np.array(c), alpha])
    im = Image.fromarray(rgba, "RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return im.crop(bb) if bb else im


def che_mat(p, ds):
    s = Image.open(SANTA).convert("RGBA")
    for x, y, r in ds:
        k = int(r * 2.3)
        t = s.resize((k, int(k * s.height / s.width)), Image.LANCZOS)
        p.paste(t, (int(x - k / 2), int(y - t.height * 0.55)), t)
    return p


def dan_khung_tron(out, box, p, zoom=1.0):
    """Phủ kín khung AI (cả viền cũ) bằng khung tự vẽ: bóng đổ mềm + ảnh bo góc + viền bạc đều 4 cạnh."""
    from PIL import ImageDraw, ImageFilter
    x, y, w, h = box
    e = max(6, int(w * 0.02))                    # nở ra để che viền AI lệch
    X, Y, Wf, Hf = x - e, y - e, w + 2 * e, h + 2 * e
    r = int(Wf * 0.06)
    bd = max(3, int(Wf * 0.012))                 # độ dày viền bạc
    # nền trắng che viền/bóng AI cũ quanh khung
    pad = int(e * 2.5)
    nen = Image.new("L", out.size, 0)
    ImageDraw.Draw(nen).rounded_rectangle((X - pad, Y - pad, X + Wf + pad, Y + Hf + pad), r + pad, fill=255)
    nen = nen.filter(ImageFilter.GaussianBlur(pad / 2))
    vung = np.array(out.crop((X - pad, Y - pad, X + Wf + pad, Y + Hf + pad))).astype(float)
    mau_nen = np.median(np.concatenate([vung[:3].reshape(-1, 3), vung[-3:].reshape(-1, 3)]), axis=0)
    out = Image.composite(Image.new("RGB", out.size, tuple(int(v) for v in mau_nen)), out, nen)
    # bóng đổ
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((X + 4, Y + 10, X + Wf + 4, Y + Hf + 10), r, fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    out = Image.composite(Image.new("RGB", out.size, (120, 120, 120)), out, sh)
    # viền bạc (gradient sáng → tối)
    vien = Image.new("RGB", (Wf, Hf))
    g = np.linspace(236, 176, Hf)[:, None].repeat(Wf, 1)
    vien = Image.fromarray(np.dstack([g, g, g]).astype(np.uint8))
    mk = Image.new("L", (Wf, Hf), 0)
    ImageDraw.Draw(mk).rounded_rectangle((0, 0, Wf - 1, Hf - 1), r, fill=255)
    out.paste(vien, (X, Y), mk)
    # ảnh bo góc nằm gọn trong viền
    iw, ih = Wf - 2 * bd, Hf - 2 * bd
    s = max(iw / p.width, ih / p.height) * zoom
    q = p.resize((int(p.width * s) + 1, int(p.height * s) + 1), Image.LANCZOS)
    l, t = (q.width - iw) // 2, (q.height - ih) // 2
    q = q.crop((l, t, l + iw, t + ih))
    mi = Image.new("L", (iw, ih), 0)
    ImageDraw.Draw(mi).rounded_rectangle((0, 0, iw - 1, ih - 1), max(r - bd, 4), fill=255)
    out.paste(q, (X + bd, Y + bd), mi)
    # chỉ sáng mảnh phía trong viền cho sang
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((X + bd, Y + bd, X + Wf - 1 - bd, Y + Hf - 1 - bd), max(r - bd, 4), outline=(250, 250, 250), width=1)
    return out


def may_mo(out, box, m, tl, seed=7):
    """Phủ mây mờ trắng (sương, vân mây mềm) lên mép TRÊN và DƯỚI của vùng ảnh – chỉ trong vùng ảnh (giữ quà/decor đè mép)."""
    x, y, w, h = box
    rng = np.random.default_rng(seed)
    # vân mây: nhiễu nhiều tầng làm mờ
    cl = np.zeros((h, w), float)
    for sc, wt in ((8, 0.5), (24, 0.3), (64, 0.2)):
        nz = rng.random((max(h // sc, 2), max(w // sc, 2)))
        cl += wt * cv2.resize(nz, (w, h), interpolation=cv2.INTER_CUBIC)
    cl = cv2.GaussianBlur(cl, (0, 0), 6)
    cl = (cl - cl.min()) / (cl.max() - cl.min() + 1e-6)
    d = int(h * tl)
    yy = np.arange(h)[:, None].astype(float)
    tren = np.clip(1 - yy / d, 0, 1)            # 1 ở mép trên → 0 sau d px
    duoi = np.clip(1 - (h - 1 - yy) / d, 0, 1)  # 1 ở mép dưới
    a = np.maximum(tren, duoi) ** 1.1
    a = np.clip(a * (0.85 + 0.7 * cl), 0, 1)     # mép lượn như mây, sát mép = trắng hẳn
    a = a * (m.astype(float) / 255)
    vung = np.array(out.crop((x, y, x + w, y + h))).astype(float)
    nen = np.array(out).astype(float)
    c_tren = nen[max(y - 6, 0):max(y - 1, 1), x:x + w].reshape(-1, 3).mean(0)
    c_duoi = nen[min(y + h + 1, nen.shape[0] - 2):min(y + h + 6, nen.shape[0] - 1), x:x + w].reshape(-1, 3).mean(0)
    k = (yy / max(h - 1, 1))[..., None]
    trang = np.maximum(np.broadcast_to(c_tren * (1 - k) + c_duoi * k, vung.shape), 247.0)  # màu mây = nền sát mép, luôn trắng sáng (không ám hồng/xám)
    mix = vung * (1 - a[..., None]) + trang * a[..., None]
    out.paste(Image.fromarray(mix.astype(np.uint8)), (x, y))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nen"); ap.add_argument("ra"); ap.add_argument("anh", nargs="+")
    ap.add_argument("--che", default="")
    ap.add_argument("--zoom", default="", help="vd '1.0,1.1,1.0' – phóng mỗi ảnh trong khung")
    ap.add_argument("--khung-tron", action="store_true", help="tự vẽ khung bo góc + viền bạc + bóng, ảnh nằm GỌN trong khung (bài nhiều khung ảnh feedback – sếp chê khung AI lệch 22/11)")
    ap.add_argument("--logo", type=float, default=0.30, help="bề ngang logo / bề ngang ảnh (khung đã có chữ sát đỉnh thì giảm, vd 0.17)")
    ap.add_argument("--may", type=float, default=0, help="mây mờ trắng ở mép trên/dưới ảnh, tỉ lệ chiều cao ảnh (vd 0.18) – sếp thích 22/11")
    a = ap.parse_args()
    che = {}
    for part in filter(None, a.che.split(";")):
        i, xyr = part.split(":")
        che.setdefault(int(i), []).append(tuple(float(v) for v in xyr.split(",")))
    zs = [float(z) for z in a.zoom.split(",")] if a.zoom else [1.0] * len(a.anh)

    o = Image.open(a.nen).convert("RGB")
    A = np.array(o).astype(int)
    g = ((abs(A[..., 0] - A[..., 1]) < 9) & (abs(A[..., 1] - A[..., 2]) < 9) & (A[..., 0] > 188) & (A[..., 0] < 222)).astype(np.uint8) * 255
    g = cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(g)
    S = o.width * o.height
    boxes = sorted([(tuple(st[i][:4]), i) for i in range(1, n) if st[i][4] > S * 0.02], key=lambda b: b[0][0])
    if len(boxes) < len(a.anh):
        raise SystemExit(f"Nền có {len(boxes)} khung xám nhưng đưa {len(a.anh)} ảnh: {[b[0] for b in boxes]}")
    out = o.copy()
    if a.khung_tron and len(boxes) > 1:  # các khung cùng cỡ, giữ tâm
        wm = min(b[0][2] for b in boxes); hm = min(b[0][3] for b in boxes)
        boxes = [((bx + (bw - wm) // 2, by + (bh - hm) // 2, wm, hm), li) for (bx, by, bw, bh), li in boxes]
    for k, (((x, y, w, h), li), src) in enumerate(zip(boxes, a.anh), start=1):
        m = (lab[y:y + h, x:x + w] == li).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((7, 7), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
        p = Image.open(src).convert("RGB")
        if k in che:
            p = che_mat(p, che[k])
        s = max(w / p.width, h / p.height) * zs[k - 1]
        p = p.resize((int(p.width * s) + 1, int(p.height * s) + 1), Image.LANCZOS)
        l = int((p.width - w) / 2); t = int((p.height - h) / 2)
        if a.khung_tron:
            out = dan_khung_tron(out, (x, y, w, h), p, zs[k - 1])
            print("khung", k, (x, y, w, h), "<-", os.path.basename(src), "(khung bo góc tự vẽ)")
            continue
        out.paste(p.crop((l, t, l + w, t + h)), (x, y), Image.fromarray(cv2.GaussianBlur(m, (5, 5), 0)))
        if a.may:
            out = may_mo(out, (x, y, w, h), m, a.may)
        print("khung", k, (x, y, w, h), "<-", os.path.basename(src))
    # logo: giữa phía trên, trong khoảng trống trên tiêu đề
    top = min(b[0][1] for b in boxes)
    L = logo_bac()
    lw = int(out.width * a.logo)
    L = L.resize((lw, int(L.height * lw / L.width)), Image.LANCZOS)
    ly = int(out.height * (0.022 if a.logo >= 0.25 else 0.008))
    out.paste(L, ((out.width - lw) // 2, ly), L)
    W = 1080
    out = out.resize((W, int(out.height * W / out.width)), Image.LANCZOS)
    out.save(a.ra, quality=95)
    print("ra", a.ra, out.size)


if __name__ == "__main__":
    main()
