# -*- coding: utf-8 -*-
"""Dựng merah-studio/index.html từ src.html: giữ nguyên logo (LOGO_LIGHT/LOGO_DARK base64) đang có trong index.html cũ.
  python tai-nguyen/scripts/dung_index.py
(thay build_index.py cũ nằm trong scratchpad đã bị xoá – 28/11/2026)"""
import io, os, re

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(GOC, "merah-studio", "src.html")
IDX = os.path.join(GOC, "merah-studio", "index.html")
RX = r'const LOGO_LIGHT="[^"]*", LOGO_DARK="[^"]*";'

src = io.open(SRC, encoding="utf-8").read()
idx = io.open(IDX, encoding="utf-8").read()
m = re.search(RX, idx)
if not m:
    raise SystemExit("index.html cũ không có LOGO_LIGHT/LOGO_DARK để giữ lại")
if not re.search(RX, src):
    raise SystemExit("src.html không có dòng const LOGO_LIGHT=..., LOGO_DARK=...;")
out = re.sub(RX, lambda _: m.group(0), src, count=1)
io.open(IDX, "w", encoding="utf-8", newline="").write(out)
print("ok index.html", len(out))
