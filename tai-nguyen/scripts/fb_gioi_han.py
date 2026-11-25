"""GIỚI HẠN GỌI FACEBOOK GRAPH API (sau vụ app MERAH bị Meta đình chỉ 23/11/2026, Điều khoản 7.e.i.2).
Import module này là đủ: mọi requests.get/post tới graph.facebook.com đi qua 2 chốt:
  1. CHỈ MÁY TRỰC (Admin-PC) được gọi. Laptop / đám mây bị chặn (đặt MERAH_FB_CHO_PHEP=1 để cho phép tạm).
  2. Cách nhau tối thiểu GIAN_CACH giây giữa 2 lệnh (tính chung mọi tiến trình trên máy, qua tệp khoá).
Chế độ tính năng: C:\\MERAH\\trang-thai-may\\fb_che_do.json  {"seeding": false, "tu_xoa_binh_luan": false}
"""
import json, os, socket, time

import requests

MAY_TRUC = "Admin-PC"
GIAN_CACH = 4.0  # giây
MAY_DIR = r"C:\MERAH\trang-thai-may"
MOC = os.path.join(MAY_DIR, "fb_lan_goi_cuoi.txt")
CHE_DO = os.path.join(MAY_DIR, "fb_che_do.json")
MAC_DINH = {"seeding": False, "tu_xoa_binh_luan": False}


def che_do(ten):
    try:
        d = json.load(open(CHE_DO, encoding="utf-8"))
    except Exception:
        d = {}
    return bool(d.get(ten, MAC_DINH.get(ten, False)))


def _cho_phep():
    return os.environ.get("MERAH_FB_CHO_PHEP") == "1" or socket.gethostname().lower() == MAY_TRUC.lower()


def _cho_luot():
    os.makedirs(MAY_DIR, exist_ok=True)
    khoa = MOC + ".lock"
    for _ in range(600):  # chờ tối đa ~5 phút để giành khoá
        try:
            fd = os.open(khoa, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if time.time() - os.path.getmtime(khoa) > 60:  # khoá mồ côi
                try:
                    os.remove(khoa)
                except OSError:
                    pass
            time.sleep(0.5)
    else:
        fd = None
    try:
        try:
            cuoi = float(open(MOC).read().strip() or 0)
        except Exception:
            cuoi = 0.0
        doi = GIAN_CACH - (time.time() - cuoi)
        if doi > 0:
            time.sleep(doi)
        with open(MOC, "w") as f:
            f.write(str(time.time()))
    finally:
        if fd is not None:
            os.close(fd)
            try:
                os.remove(khoa)
            except OSError:
                pass


_goc = requests.sessions.Session.request


def _request(self, method, url, *a, **k):
    if "graph.facebook.com" in str(url):
        if not _cho_phep():
            raise RuntimeError("Chặn gọi Facebook API: chỉ máy trực được gọi (sau vụ app bị đình chỉ 23/11)")
        _cho_luot()
    return _goc(self, method, url, *a, **k)


if not getattr(requests.sessions.Session, "_merah_gioi_han", False):
    requests.sessions.Session.request = _request
    requests.sessions.Session._merah_gioi_han = True
