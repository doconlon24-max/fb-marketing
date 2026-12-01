"""Bai review: giu NGUYEN anh goc chup review (khach tin) dat tren nen Noel trang-do (mau sep gui 28/11).
python review_anh_goc_nen_noel.py nen_mau.jpg a1.jpg a2.jpg ra.jpg [--doc]
nen_mau: anh mau sep (nen trang, ruy bang do, chuong vang, cay thong) – chu giua se bi xoa (inpaint)."""
import sys, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
KHO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FONT = os.path.join(KHO, "tai-nguyen", "thuong-hieu", "font")
def f(n, s):
    for p in (os.path.join(FONT, n), os.path.join("C:/Windows/Fonts", n)):
        if os.path.exists(p): return ImageFont.truetype(p, s)
    return ImageFont.load_default()

def nen_sach(p, S=1080):
    im = cv2.imread(p); im = cv2.resize(im, (S, S), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] < 225) & (hsv[..., 1] < 60)).astype(np.uint8) * 255   # chu xam/bac, khong dung do/vang
    vung = np.zeros_like(m); k = S / 1254
    cv2.rectangle(vung, (int(220*k), int(360*k)), (int(1030*k), int(840*k)), 255, -1)
    cay = np.zeros_like(m); cv2.rectangle(cay, (int(940*k), int(580*k)), (S, S), 255, -1)
    m = cv2.bitwise_and(m, vung); m = cv2.bitwise_and(m, cv2.bitwise_not(cay))
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    im = cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))

def the_anh(p, w):
    a = Image.open(p).convert("RGB"); h = int(a.height * w / a.width); a = a.resize((w, h), Image.LANCZOS)
    b = 12; c = Image.new("RGBA", (w + 2*b, h + 2*b), (255, 255, 255, 255)); c.paste(a, (b, b))
    r = Image.new("L", c.size, 0); ImageDraw.Draw(r).rounded_rectangle([0, 0, *c.size], 16, fill=255); c.putalpha(r)
    return c

def dan(nen, the, cx, cy, goc):
    t = the.rotate(goc, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", (t.width + 80, t.height + 80), (0, 0, 0, 0))
    sh.paste((60, 40, 40, 95), (40, 52), t.getchannel("A")); sh = sh.filter(ImageFilter.GaussianBlur(18))
    nen.alpha_composite(sh, (int(cx - sh.width/2), int(cy - sh.height/2)))
    nen.alpha_composite(t, (int(cx - t.width/2), int(cy - t.height/2)))

def vuong(nen_p, a1, a2, S=1080):
    nen = nen_sach(nen_p, S).convert("RGBA"); d = ImageDraw.Draw(nen)
    DO = (176, 28, 36); THAN = (52, 52, 58)
    d.text((S/2, 62), "★ ★ ★ ★ ★", font=f("seguisym.ttf", 34), fill=(201, 160, 72), anchor="mt")
    d.text((S/2, 108), "Real Words", font=f("georgiab.ttf", 64), fill=THAN, anchor="mt")
    d.text((S/2, 188), "from our clients", font=f("georgiaz.ttf", 50), fill=DO, anchor="mt")
    d.text((S/2, 256), "GOOGLE MAPS REVIEWS", font=f("georgia.ttf", 22), fill=(110, 110, 116), anchor="mt")
    w = 372
    dan(nen, the_anh(a1, w), S*0.33, 600, 4)
    dan(nen, the_anh(a2, w), S*0.655, 615, -4)
    d.text((S/2, 1030), "MERAH BEAUTY CENTER  ·  MAKATI", font=f("georgiab.ttf", 22), fill=THAN, anchor="mt")
    return nen.convert("RGB")

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    im = vuong(*a[:3])
    if "--doc" in sys.argv:
        c = im.resize((1080, 1080), Image.LANCZOS)
        bg = nen_sach(a[0]).resize((1920, 1920)).crop((420, 0, 1500, 1920)).filter(ImageFilter.GaussianBlur(30))
        bg = Image.blend(bg, Image.new("RGB", bg.size, (248, 246, 246)), 0.7); bg.paste(c, (0, 420)); im = bg
    im.save(a[3], quality=93)
