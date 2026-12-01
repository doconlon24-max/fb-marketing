# -*- coding: utf-8 -*-
"""Bài 3 ảnh 'đời thường ở spa' (chạy được trên Linux/đám mây): che mặt khách bằng sticker_che_mat.png,
tiêu đề serif xám than đặt lên vùng trần trắng, tông xám-trắng. Dùng: python bai_3anh_doi_thuong_linux.py <ra> <a1> <a2> <a3>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "..", "..", "thuong-hieu")
FONT = lambda n, s: ImageFont.truetype(os.path.join(T, "font", n), s)
CHU, VANG = (63, 63, 63), (203, 178, 122)
# (x, y, h) = tâm mặt + chiều cao sticker, theo toạ độ ảnh gốc
FACES = {
 0: [(440, 635, 130), (685, 750, 125), (838, 768, 112)],
 1: [(545, 612, 135), (692, 618, 105), (885, 682, 150), (950, 772, 125)],
 2: [(650, 628, 125), (792, 628, 105), (1020, 690, 150), (1005, 775, 120)],
}
def sticker(im, cx, cy, h):
    s = Image.open(os.path.join(H, "sticker_che_mat.png")).convert("RGBA")
    w = round(s.width * h / s.height); s = s.resize((w, h), Image.LANCZOS)
    im.paste(s, (cx - w // 2, cy - h // 2), s)
def spaced(d, cx, y, txt, font, fill, gap):
    ws = [d.textlength(c, font=font) for c in txt]; x = cx - (sum(ws) + gap * (len(txt) - 1)) / 2
    for c, w in zip(txt, ws): d.text((x, y), c, font=font, fill=fill); x += w + gap
def centered(d, cx, y, txt, font, fill):
    d.text((cx - d.textlength(txt, font=font) / 2, y), txt, font=font, fill=fill)
def heart_line(d, cx, y, half):
    d.line((cx - half, y, cx - 22, y), fill=VANG, width=3); d.line((cx + 22, y, cx + half, y), fill=VANG, width=3)
    d.ellipse((cx - 10, y - 9, cx, y + 1), fill=VANG); d.ellipse((cx, y - 9, cx + 10, y + 1), fill=VANG)
    d.polygon([(cx - 10, y - 3), (cx + 10, y - 3), (cx, y + 12)], fill=VANG)
def main(out, paths):
    os.makedirs(out, exist_ok=True)
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        for cx, cy, h in FACES[i]: sticker(im, cx, cy, h)
        im = im.convert("RGB"); W, Hh = im.size; d = ImageDraw.Draw(im)
        k = W / 960 if i == 0 else W / 1280
        if i == 0:
            spaced(d, W / 2, 40, "MERAH BEAUTY", FONT("Montserrat.ttf", 24), (70, 70, 70), 9)
            centered(d, W / 2, 95, "A Busy Day at", FONT("Cinzel.ttf", 56), CHU)
            centered(d, W / 2, 165, "Merah Makati", FONT("CormorantGaramond-Italic.ttf", 92), CHU)
            centered(d, W / 2, 275, "with Our Lovely Guests", FONT("Cinzel.ttf", 34), CHU)
            heart_line(d, W / 2, 345, 170)
        else:
            spaced(d, W / 2, 40, "MERAH BEAUTY", FONT("Montserrat.ttf", 26), (70, 70, 70), 10)
            centered(d, W / 2, 88, "Our Lovely Guests", FONT("CormorantGaramond-Italic.ttf", 76), CHU)
            heart_line(d, W / 2, 185, 150)
        q = 1440 / Hh if i == 0 else 1080 / W
        im = im.resize((round(W * q), round(Hh * q)), Image.LANCZOS)
        im.save(os.path.join(out, "ANH%d.jpg" % (i + 1)), quality=93)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:5])
