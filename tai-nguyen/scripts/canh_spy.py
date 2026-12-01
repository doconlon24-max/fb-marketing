"""Canh SPY miễn phí: 1 phút/lần xem tab SPY-ADS có dòng "Chờ máy tải" không.
Không tốn hạn mức Claude khi không có việc. Có việc mới gọi Claude (claude -p --chrome) tải video.

Chạy: python canh_spy.py --may truc        (máy trực: làm ngay)
      python canh_spy.py --may laptop      (laptop: chỉ làm khi dòng đã chờ >= 3 phút mà máy trực chưa nhận)
      python canh_spy.py --may truc --thu  (chỉ in danh sách, không gọi Claude)
Đặt lịch Windows 1 phút/lần (xem tac-vu/spy-tai-video-may.md, mục "Canh SPY miễn phí").
"""
import argparse, io, json, os, re, shutil, subprocess, sys, tempfile, time, zipfile
import xml.etree.ElementTree as ET

SHEET_ID = "{{ID_DRIVE}}"
TAB = "SPY-ADS"
KHO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TMP = os.path.join(tempfile.gettempdir(), "merah-canh-spy")
STATE = os.path.join(TMP, "da_goi.json")
LOCK = os.path.join(TMP, "dang_chay.lock")
LOG = os.path.join(TMP, "nhat_ky.txt")
MOC_CHAT = "2026-11-15"  # video sếp gửi trong chat (H "File: SPY_…") từ ngày này tự dựng; cũ hơn chờ sếp quyết
TOI_DA = {"truc": 1, "laptop": 1}  # 15/11 sếp: 1 video/lượt, xong cái nào lịch 1 phút nhận ngay cái kế (không ôm lô, máy kia rảnh được chia việc)
SO_LAN = {"truc": 2, "laptop": 1}  # 15/11 sếp cần tốc độ: PC trực 2 làn dựng/sửa song song (video độc lập), mỗi làn 1 video
TEN_MAY = {"truc": "PC TRỰC", "laptop": "LAPTOP"}
CHROME = {"truc": "{{ID_KET_NOI}}", "laptop": "{{ID_KET_NOI}}"}
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def log(s):
    os.makedirs(TMP, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + s + "\n")


def tim_cfg():
    """rclone.conf thật; nếu chỉ có bản trong thư mục ảo của app Claude (gói MSIX) thì trả đường dẫn đó."""
    if os.path.exists(os.path.join(os.environ.get("APPDATA", ""), "rclone", "rclone.conf")):
        return None
    import glob
    g = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Packages", "Claude_*", "LocalCache", "Roaming", "rclone", "rclone.conf"))
    return g[0] if g else None


def tai_sheet():
    d = os.path.join(TMP, "sheet")
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    rc = shutil.which("rclone")
    if not rc:  # lịch Windows có thể thiếu PATH của winget
        import glob
        g = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages", "Rclone.Rclone*", "*", "rclone.exe"))
        rc = g[0] if g else "rclone"
    c = tim_cfg()
    cfg = ["--config", c] if c else []
    p = subprocess.run([rc] + cfg + ["backend", "copyid", "merah:", SHEET_ID, d + os.sep, "--drive-export-formats", "xlsx"],
                   capture_output=True, timeout=120, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    fs = [f for f in os.listdir(d) if f.endswith(".xlsx")]
    if not fs:
        raise RuntimeError("không tải được Sheet bằng rclone (%s): %s" % (rc, (p.stderr or b"")[-300:].decode("utf-8", "replace")))
    return os.path.join(d, fs[0])


def hen_qua(k_):
    """28/11: bài 'Đã lên lịch' (K 'Đã hẹn giờ dd/mm HH:MM' giờ VN) đã qua giờ ≥5 phút → làn ĐĂNG kiểm bài lên page, đổi I=Đã đăng, đăng Tin 24h."""
    m = re.search(r"Đã hẹn giờ (\d{1,2})/(\d{1,2}) (\d{1,2}):(\d{2})", k_ or "")
    if not m:
        return False
    d, mo, h, mi = map(int, m.groups())
    t = time.mktime((time.localtime().tm_year, mo, d, h, mi, 0, 0, 0, -1))
    return time.time() - t >= 300


def doc_tab(path, tab):
    """Đọc 1 tab xlsx bằng thư viện chuẩn (không cần openpyxl). Trả list hàng, mỗi hàng là dict cột->chuỗi."""
    z = zipfile.ZipFile(path)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rmap = {r.get("Id"): r.get("Target") for r in rels}
    target = None
    for s in wb.find("m:sheets", NS):
        if s.get("name") == tab:
            target = rmap[s.get(RID)]
    if not target:
        return []
    target = target.lstrip("/")
    if not target.startswith("xl/"):
        target = "xl/" + target
    out = []
    for row in ET.fromstring(z.read(target)).iter("{%s}row" % NS["m"]):
        r = {}
        for c in row.findall("m:c", NS):
            col = re.match(r"[A-Z]+", c.get("r")).group(0)
            v = c.find("m:v", NS)
            if c.get("t") == "s" and v is not None:
                val = ss[int(v.text)]
            elif c.get("t") == "inlineStr":
                val = "".join(t.text or "" for t in c.iter("{%s}t" % NS["m"]))
            else:
                val = v.text if v is not None else ""
            r[col] = val or ""
        out.append(r)
    return out


def ngay_iso(v):
    """Ô ngày trong xlsx có thể là số (ngày Excel) hoặc chuỗi yyyy-mm-dd / dd/mm/yyyy."""
    v = (v or "").strip()
    try:
        import datetime
        if re.fullmatch(r"\d+(\.\d+)?", v):
            return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v)))).isoformat()
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", v)
        if m:
            return "%s-%02d-%02d" % (m.group(3), int(m.group(2)), int(m.group(1)))
    except Exception:
        pass
    return v[:10]


def khoa_cu(i, now):
    """'Đang edit' không khoá máy, hoặc khoá 'Đang edit (máy … dd/MM HH:mm)' cũ hơn 3 tiếng."""
    if not i.startswith("Đang edit"):
        return False
    m = re.search(r"(\d{1,2})/(\d{1,2})\s+(\d{1,2}):(\d{2})", i)
    if "(máy" not in i or not m:
        return True
    d, mo, hh, mm = map(int, m.groups())
    t = time.localtime(now)
    try:
        ts = time.mktime((t.tm_year, mo, d, hh, mm, 0, 0, 0, -1))
    except (OverflowError, ValueError):
        return True
    if ts > now + 86400:  # khoá ghi tháng 12 năm ngoái
        ts = time.mktime((t.tm_year - 1, mo, d, hh, mm, 0, 0, 0, -1))
    return now - ts > 3 * 3600


HAN = {"tai": 40, "dung": 65, "app": 45, "quet": 30, "dang": 80, "bl": 35}         # phút: khoá luồng quá hạn coi như treo (máy tắt giữa chừng)
GIOI_HAN = {"tai": 35, "dung": 60, "app": 40, "quet": 25, "dang": 75, "bl": 30}    # phút: thời gian tối đa 1 lượt Claude (1 video ~10–15 phút)


def _loai(luong):
    return re.sub(r"\d+$", "", luong)  # dung1, dung2 → dung


def khoa(luong):
    return os.path.join(TMP, "dang_chay_%s.lock" % luong)


def ban(luong):
    """Luồng đang có lượt Claude chạy?"""
    ds = [khoa(luong)]  # 15/11: bỏ khoá cũ dang_chay.lock (bản 1 luồng) – từng làm laptop tưởng đang bận, không nhận dựng
    try:
        if os.path.exists(LOCK):
            os.remove(LOCK)
    except OSError:
        pass
    return any(os.path.exists(f) and time.time() - os.path.getmtime(f) < HAN[_loai(luong)] * 60 for f in ds)


def gio_vn():
    return time.strftime("%d/%m %H:%M")


def gianh(tab, cot_khoa, khoa_dong, cot, regex, gia_tri):
    """Giành việc nguyên tử trên Sheet qua Apps Script (chống 2 máy/đám mây nhận trùng). Không có Sheet API → coi như giành được."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sheet_api
        if not sheet_api.co_cau_hinh():
            return True
        return sheet_api.claim(tab, cot_khoa, khoa_dong, cot, regex, gia_tri)
    except Exception as e:
        log(f"giành việc lỗi ({khoa_dong}): {e}")
        return True


def canh_bao_dang_nhap(may, chi_tiet):
    """Claude CLI hết đăng nhập → báo sếp 1 dòng trong app (tab HOI-SEP), tối đa 6 tiếng/lần mỗi máy."""
    mk = os.path.join(TMP, "canh_bao_dang_nhap")
    if os.path.exists(mk) and time.time() - os.path.getmtime(mk) < 6 * 3600:
        return
    open(mk, "w").write(chi_tiet)
    ten = "PC TRỰC" if may == "truc" else "LAPTOP"
    log(f"CẢNH BÁO: Claude CLI trên máy {ten} chưa đăng nhập – đã báo sếp")
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sheet_api
        if sheet_api.co_cau_hinh():
            sheet_api.append("HOI-SEP", [[
                "HS-%s-CLI-%s" % (time.strftime("%Y%m%d%H%M"), may.upper()), time.strftime("%d/%m/%Y"), "Máy " + ten,
                f"⚠️ Claude trên máy {ten} bị đăng xuất nên KHÔNG tải/dựng video được. Sếp mở Terminal trên máy {ten}, "
                f"chạy: claude setup-token (hoặc claude auth login) rồi đăng nhập trên trình duyệt. Xong thì máy tự chạy lại.",
                "", "Cảnh báo tự động từ máy (không cần trả lời)", ""]])
    except Exception as e:
        log(f"không gửi được cảnh báo lên Sheet: {e}")


def chay_claude(may, luong, tep):
    """Tiến trình con chạy tách rời: gọi Claude CLI, ghi nhật ký, gỡ khoá."""
    prompt = io.open(tep, encoding="utf-8").read()
    try:
        cl = shutil.which("claude") or os.path.join(os.environ.get("APPDATA", ""), "npm", "claude.cmd")
        c = tim_cfg()
        env = dict(os.environ, **({"RCLONE_CONFIG": c} if c else {}))
        # 20/11 GỐC LỖI CHROME: biến CLAUDE_CODE_OAUTH_TOKEN (setup-token) chỉ có quyền user:inference → "Claude in Chrome Disabled".
        # Làn cần Chrome (tải/quét) bỏ biến này để dùng đăng nhập claude.ai lưu trên máy (đủ quyền); lỗi đăng nhập thì chạy lại bằng token.
        can_chrome = _loai(luong) in ("tai", "quet", "dang", "bl")
        envs = ([{k: v for k, v in env.items() if k != "CLAUDE_CODE_OAUTH_TOKEN"}] if can_chrome and env.get("CLAUDE_CODE_OAUTH_TOKEN") else []) + [env]
        for e_ in envs:
            r = subprocess.run([cl, "-p", "--chrome", "--permission-mode", "auto"], input=prompt,  # lệnh qua STDIN, không qua cmd.exe
                               cwd=KHO, env=e_, capture_output=True, text=True,
                               encoding="utf-8", timeout=GIOI_HAN[_loai(luong)] * 60, shell=(os.name == "nt"),
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            out = (r.stdout or r.stderr or "").strip()
            if not re.search(r"Not logged in|/login|OAuth token has expired|authentication_error|Invalid API key|401", out[:600], re.I):
                break
            log("Claude (%s) không dùng được đăng nhập claude.ai – chạy lại bằng token setup-token" % luong)
        log("Claude xong (%s): " % luong + out.replace("\n", " ")[:800])
        if re.search(r"Not logged in|/login|OAuth token has expired|authentication_error|Invalid API key|401", out[:600], re.I):
            canh_bao_dang_nhap(may, out[:200])
    except Exception as e:
        log("lỗi gọi Claude (%s): %s" % (luong, e))
    finally:
        for f in (khoa(luong), tep):
            try:
                os.remove(f)
            except OSError:
                pass


def tai_code(may, tep):
    """15/11: TẢI SPY BẰNG CODE (yt-dlp/curl qua spy_tai_ve.py) – không tốn token. Lỗi thì trả dòng về 'Chờ máy tải'
    + ghi chú H để lượt sau gọi Claude (Chrome) tải theo cách khác."""
    viec = json.load(io.open(tep, encoding="utf-8"))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sheet_api
    try:
        for v in viec:
            k = v["k"]
            try:
                r = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "spy_tai_ve.py"),
                                    "--key", k, "--who", v["who"], "--url", v["url"], "--date", v["ngay"], "--ytdlp"],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900, cwd=KHO,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                kq = json.loads((r.stdout or "").strip().splitlines()[-1])
            except Exception as e:
                kq = {"ok": False, "loi": str(e)[:200]}
            h = v["h"]
            if kq.get("ok"):
                h2 = f"{h} · File: {kq['file']} ({kq.get('giay')} giây) · Drive: SPY/{kq['ngay']}"
                sheet_api.set_key(TAB, "J", k, {"I": f"Đã tải về SPY {kq['ngay']}", "H": h2})
                log(f"TẢI bằng code OK ({k}): {kq['file']}")
            else:
                sheet_api.set_key(TAB, "J", k, {"I": "Chờ máy tải", "H": f"{h} · Máy tải bằng code lỗi {gio_vn()} ({kq.get('loi', '')[:120]}) – chuyển Claude/Chrome"})
                log(f"TẢI bằng code lỗi ({k}): {kq.get('loi', '')[:200]}")
    finally:
        for f in (khoa("tai"), tep):
            try:
                os.remove(f)
            except OSError:
                pass


def tach_roi(may, luong, prompt):
    """Khởi chạy lượt Claude tách rời để lịch 1 phút vẫn chạy tiếp (đang dựng vẫn tải được link mới)."""
    tep = os.path.join(TMP, "prompt_%s.txt" % luong)
    io.open(tep, "w", encoding="utf-8").write(prompt)
    open(khoa(luong), "w").write(str(time.time()))
    py = sys.executable
    if py.lower().endswith("python.exe") and os.path.exists(py[:-10] + "pythonw.exe"):
        py = py[:-10] + "pythonw.exe"
    cmd = [py, os.path.abspath(__file__), "--may", may, "--chay", luong, "--tep", tep]
    base = 0x00000008 | 0x00000200 | 0x08000000  # DETACHED_PROCESS | NEW_PROCESS_GROUP | NO_WINDOW
    try:
        subprocess.Popen(cmd, cwd=KHO, close_fds=True, creationflags=base | 0x01000000)  # + BREAKAWAY_FROM_JOB
    except OSError:
        subprocess.Popen(cmd, cwd=KHO, close_fds=True, creationflags=base)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--may", choices=["truc", "laptop"], required=True)
    ap.add_argument("--cho", type=float, default=None, help="phút chờ trước khi nhận việc (mặc định: trực 0, laptop 3)")
    ap.add_argument("--thu", action="store_true")
    ap.add_argument("--chay")
    ap.add_argument("--tep")
    a = ap.parse_args()
    os.makedirs(TMP, exist_ok=True)
    if a.chay == "tai_code":
        return tai_code(a.may, a.tep)
    if a.chay:
        return chay_claude(a.may, a.chay, a.tep)
    # NHỊP SỐNG (15/11): 3 phút ghi tab MAY-TRUC 1 lần → Apps Script thấy máy sống thì KHÔNG gọi đám mây cho việc máy tự làm
    # (duyệt/đăng, yêu cầu sửa, HOI-SEP) → đám mây chỉ chạy khi máy tắt = bớt token
    nh = os.path.join(TMP, "nhip_song")
    if not a.thu and (not os.path.exists(nh) or time.time() - os.path.getmtime(nh) > 180):
        open(nh, "w").write("")
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import sheet_api
            if sheet_api.co_cau_hinh():
                sheet_api.set_("MAY-TRUC!B%d:C%d" % ((2, 2) if a.may == "truc" else (3, 3)), [[int(time.time()), gio_vn()]])
        except Exception as e:
            log(f"ghi nhịp sống lỗi: {e}")
    # KIỂM DUYỆT BÌNH LUẬN: kiem_duyet_bl.py (API) chết theo token 23/11 → 28/11 thay bằng làn "bl" qua Chrome (bên dưới)
    cho = a.cho if a.cho is not None else (0 if a.may == "truc" else 3)
    lan_dung = ["dung%d" % n for n in range(1, SO_LAN[a.may] + 1)]
    lan_ranh = [l for l in lan_dung if not ban(l)]
    ban_tai, ban_app, ban_quet = ban("tai"), ban("app"), ban("quet")
    if ban_tai and ban_app and ban_quet and not lan_ranh and not a.thu:
        return

    # 15 phút kéo kho 1 lần để máy luôn có script/quy trình mới nhất
    mk = os.path.join(TMP, "lan_pull")
    if not os.path.exists(mk) or time.time() - os.path.getmtime(mk) > 15 * 60:
        open(mk, "w").write("")
        subprocess.run(["git", "pull", "-q", "--rebase", "--autostash", "origin", "main"], cwd=KHO, capture_output=True, timeout=120,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    xlsx = tai_sheet()
    rows = doc_tab(xlsx, TAB)
    now = time.time()
    viec = []  # (khoá, loại 'tai'|'dung'|'sua'|'page'|'hoi'), theo thứ tự Sheet = cũ trước
    dong_tai = {}
    for r in rows[1:]:
        k, i, h = r.get("J", "").strip(), r.get("I", "").strip(), r.get("H", "")
        if not k:
            continue
        # Nút "Xử lý" trong app ghi 4 kiểu (LK_ACT trong merah-studio/src.html), có thể kèm ": <lệnh>":
        #   'Chờ máy tải[: lệnh]' · 'Sếp cho dựng – chờ EDIT[: lệnh]' · 'Sếp yêu cầu – chờ xử lý: lệnh' · 'Bỏ hẳn (...)'
        # → luôn so bằng startswith, KHÔNG so ==, kẻo dòng kẹt (lỗi 15/11).
        if i.startswith("Sếp yêu cầu"):
            if "Drive: SPY/" in h:
                viec.append((k, "dung"))  # đã có tư liệu → làn DỰNG làm đúng lệnh (lệnh nằm ở cột H 'Sếp xử lý …')
            else:
                dong_tai[k] = r
                viec.append((k, "tai"))
            continue
        if i.startswith("Chờ máy tải"):
            dong_tai[k] = r
            # chưa thử tải bằng code (H chưa có "Máy tải bằng code lỗi") → làn TẢI CODE, không gọi Claude
            viec.append((k, "tai" if "Máy tải bằng code lỗi" in h or not r.get("F", "").strip().startswith("http") else "tai_code"))
        elif i.startswith("Đang tải (máy") and khoa_cu(i.replace("Đang tải", "Đang edit", 1), now):
            dong_tai[k] = r
            viec.append((k, "tai"))  # lượt tải code/Claude chết giữa chừng quá 3 tiếng → Claude tải lại
        elif "Loại: ẢNH" in h and ("Drive: SPY/" in h or i.startswith("Đã tải về SPY")):
            continue  # SPY bằng PAGE: ảnh chỉ tải về SPY/<ngày>, KHÔNG đem đi dựng video
        elif (("Drive: SPY/" in h) or ("File: SPY_" in h and ngay_iso(r.get("A", "")) >= MOC_CHAT)) and (i.startswith("Đã tải về SPY") or i.startswith("Sếp cho dựng") or khoa_cu(i, now)):
            # 'Sếp cho dựng – chờ EDIT' = sếp bấm Xử lý → Vẫn dựng trong app (lỗi 15/11: trước bỏ sót, video kẹt)
            viec.append((k, "dung"))
    # LƯỚI AN TOÀN: dòng link sếp gửi / sếp đã bấm Xử lý mà cột I là trạng thái máy không biết → ghi cảnh báo (6 tiếng/lần/dòng)
    BIET = ("Chờ máy tải", "Đang tải", "Đã tải về SPY", "Sếp cho dựng", "Sếp yêu cầu", "Đang edit", "Chờ Sếp duyệt",
            "Đã dựng", "Bỏ", "Không tải được", "Lỗi dựng", "Không dựng", "Đề xuất bỏ", "Đã giao")
    for r in rows[1:]:
        k, i, h = r.get("J", "").strip(), r.get("I", "").strip(), r.get("H", "")
        if k and ("LINK SẾP GỬI" in h or "Sếp xử lý" in h) and i and not i.startswith(BIET):
            mk2 = os.path.join(TMP, "la_" + re.sub(r"[^\w-]", "_", k))
            if not os.path.exists(mk2) or time.time() - os.path.getmtime(mk2) > 6 * 3600:
                open(mk2, "w").write(i)
                log(f"CẢNH BÁO trạng thái lạ – máy không tự làm: {k} I='{i[:80]}' (thêm vào canh_spy.py nếu cần xử lý)")
    # yêu cầu sửa video quảng cáo (QUANG-CAO 'Cần sửa') – ưu tiên trước video mới
    sua = []
    try:
        for r in doc_tab(xlsx, "QUANG-CAO")[1:]:
            ma, i = r.get("A", "").strip(), r.get("I", "").strip()
            if not (ma.startswith("QC-") and "-VD" in ma):
                continue
            # 25/11 sếp duyệt: video NGHỈ MỎI → dòng mới '<mã gốc>-BTn', I='Cần sửa', J bắt đầu 'BIẾN THỂ' → làn dựng BIẾN THỂ
            bt = r.get("J", "").strip().upper().startswith("BIẾN THỂ")
            if i.startswith("Cần sửa"):
                sua.append((ma, "bt" if bt else "sua"))
            elif i == "Đang sửa" and re.search(r"(Cần|cần) dựng trên máy|không render được", (r.get("N", "") + r.get("K", ""))[-600:]):
                sua.append((ma, "bt" if bt else "sua"))  # đám mây đã nhận nhưng ghi rõ phải dựng trên máy → nhận ngay
            elif i == "Đang sửa" or (i.startswith("Đang sửa (máy") and khoa_cu(i.replace("Đang sửa", "Đang edit", 1), now)):
                sua.append((ma, "bt_treo" if bt else "sua_treo"))  # lượt khác (đám mây/máy) đã nhận – chỉ tiếp quản nếu kẹt quá 90 phút
    except Exception as e:
        log(f"không đọc được tab QUANG-CAO: {e}")
    # LÀN APP (15/11): bài fanpage 'Cần sửa' + câu trả lời HOI-SEP chưa xử lý → nhận ngay, không chờ lượt đám mây 15 phút
    app = []
    try:
        for r in doc_tab(xlsx, "Untitled")[1:]:
            ma, i, k = r.get("A", "").strip(), r.get("I", "").strip(), r.get("K", "")
            if re.fullmatch(r"\d{8}-\d{4}", ma) and i == "Cần sửa" and not k.startswith("TRÙNG"):
                app.append((ma, "page"))
        for r in doc_tab(xlsx, "HOI-SEP")[1:]:
            ma, e_, f_ = r.get("A", "").strip(), r.get("E", "").strip(), r.get("F", "").strip()
            if ma and e_ and not f_:
                app.append((ma, "hoi"))
    except Exception as e:
        log(f"không đọc được tab bài page/HOI-SEP: {e}")
    # SPY bằng PAGE (20/11): tab SPY-PAGE F = 'Chờ quét' → làn QUÉT (tac-vu/spy-quet-page.md), chỉ lấy link xem, không tải
    quet = []
    try:
        for r in doc_tab(xlsx, "SPY-PAGE")[1:]:
            ma, f_ = r.get("A", "").strip(), r.get("F", "").strip()
            if ma.startswith("SPP-") and f_.startswith("Chờ quét"):
                quet.append((ma, "quet"))
    except Exception as e:
        log(f"không đọc được tab SPY-PAGE: {e}")
    # LÀN ĐĂNG (24/11 sếp: duyệt xong 1–2 phút máy nhận, không chờ lịch mỗi giờ; KHÔNG API – Claude điều khiển Chrome Business Suite)
    # QUANG-CAO I='Đã duyệt' mà chưa có ID post (L) · bài page I='Đã duyệt' mà K chưa có 'Đã hẹn giờ'/'Đã đăng'. Chỉ máy trực.
    dang = []
    if a.may == "truc":
        try:
            for r in doc_tab(xlsx, "QUANG-CAO")[1:]:
                ma = r.get("A", "").strip()
                if ma.startswith("QC-") and r.get("I", "").strip() == "Đã duyệt" and not r.get("L", "").strip():
                    dang.append(("QC:" + ma, "dang"))
            for r in doc_tab(xlsx, "Untitled")[1:]:
                ma, k_ = r.get("A", "").strip(), r.get("K", "")
                if re.fullmatch(r"\d{8}-\d{4}", ma) and r.get("I", "").strip() == "Đã duyệt" and not re.search(r"Đã hẹn giờ|Đã đăng \d", k_):
                    dang.append(("PAGE:" + ma, "dang"))
                # 25/11 sếp: duyệt xong bao giờ cũng thiếu Tin 24h → bài ĐÃ ĐĂNG (≤ 1 ngày) mà K chưa có 'TIN 24H: đã đăng' thì gọi làn ĐĂNG đăng bù Tin
                elif (re.fullmatch(r"\d{8}-\d{4}", ma) and r.get("I", "").strip() in ("Đã đăng", "Đã lên lịch")
                      and (re.search(r"Đã đăng \d", k_) or hen_qua(k_)) and not re.search(r"TIN 24H: đã đăng", k_, re.I)
                      and ma[:8] >= time.strftime("%Y%m%d", time.localtime(time.time() - 86400))):
                    dang.append(("TIN:" + ma, "dang"))
            # 24/11 (mở rộng 25/11: mọi video CLAUDE) ra đơn → QC-TU-DONG 'Chờ lên LM' (H 'Chờ làm' = lên ngay; 'Chờ 0h' = chỉ nhận từ 0h–5h59 VN)
            gio = int(time.strftime("%H"))
            for r in doc_tab(xlsx, "QC-TU-DONG")[1:]:
                b_, h_, i_ = r.get("B", "").strip(), r.get("H", "").strip(), r.get("I", "").strip()
                if b_.startswith("Chờ lên LM") and (h_ == "Chờ làm" or (h_ == "Chờ 0h" and gio < 6)):
                    dang.append(("LM:" + (i_ or r.get("D", "").strip()), "dang"))
                # 24/11: MCP đổi ngân sách/trạng thái chỉ tạo NHÁP → máy bấm "Xem lại và đăng" trên Ads Manager
                if b_.startswith("Chờ đăng nháp") and h_ == "Chờ làm":
                    dang.append(("NHAP:" + (i_ or r.get("D", "").strip()), "dang"))
        except Exception as e:
            log(f"không đọc được việc ĐĂNG: {e}")
    viec = sua + viec + app + quet + dang
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    keys = {k + "|" + t for k, t in viec}
    st = {k: v for k, v in st.items() if k in keys}  # dòng đã xử lý xong thì bỏ khỏi sổ
    can = []
    for k, t in viec:
        e = st.setdefault(k + "|" + t, {"thay": now, "goi": 0})
        if t == "dang" and ban("dang"):
            continue
        if (t in ("tai", "tai_code") and ban_tai) or (t in ("page", "hoi") and ban_app) or (t == "quet" and ban_quet):
            continue
        if t == "tai_code" and any(x == "tai_code" for _, x in can):
            continue  # 1 lượt tải code / phút
        if now - e["thay"] < cho * 60:
            continue  # laptop nhường máy trực
        if t in ("sua_treo", "bt_treo") and now - e["thay"] < 90 * 60:
            continue  # "Đang sửa" của lượt khác: chờ 90 phút mới coi là kẹt
        if e["goi"] and now - e["goi"] < {"tai": 30, "tai_code": 20, "page": 40, "hoi": 40, "quet": 30, "dang": 80}.get(t, 120) * 60:
            continue  # đã gọi Claude cho dòng này gần đây
        if t in ("dung", "sua", "sua_treo", "bt", "bt_treo") and sum(1 for _, x in can if x in ("dung", "sua", "sua_treo", "bt", "bt_treo")) >= len(lan_ranh) * TOI_DA[a.may]:
            continue  # mỗi làn rảnh nhận 1 video, còn lại lượt sau
        can.append((k, t))
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False)

    # KIỂM DUYỆT BÌNH LUẬN QUA CHROME (28/11 sếp chốt, tac-vu/kiem-duyet-bl-chrome.md): máy trực, 30 phút/lần;
    # sếp bấm Xoá/Chặn/Giữ trong app (BINH-LUAN I 'Sếp: …') → nhận ngay. Nhường làn ĐĂNG (cùng Chrome).
    chay_bl = False
    if a.may == "truc" and not ban("bl") and not ban("dang") and not any(t == "dang" for _, t in can):
        mk_bl = os.path.join(TMP, "bl_chrome_lan_cuoi")
        try:
            co_lenh = any(r.get("I", "").startswith("Sếp: ") for r in doc_tab(xlsx, "BINH-LUAN")[1:])
        except Exception:
            co_lenh = False
        moc_bl = os.path.getmtime(mk_bl) if os.path.exists(mk_bl) else 0
        if (co_lenh and now - moc_bl > 5 * 60) or now - moc_bl > 30 * 60:
            if not a.thu:
                open(mk_bl, "w").write(str(now))
            chay_bl = True
    if a.thu:
        print(json.dumps({"ban": {"tai": ban_tai, "app": ban_app, "lan_dung_ranh": lan_ranh}, "viec": viec, "se_goi": can, "bl": chay_bl}, ensure_ascii=False, indent=1))
        return
    if not can and not chay_bl:
        return

    may = TEN_MAY[a.may]
    # 20/11: công cụ Chrome trong `claude -p --chrome` là công cụ HOÃN TẢI – phải nạp bằng ToolSearch trước, không thì Claude tưởng "không có Chrome"
    nap_chrome = ("BƯỚC 0 BẮT BUỘC: các công cụ Chrome là công cụ hoãn tải – gọi ToolSearch với query "
                  "'select:mcp__claude-in-chrome__list_connected_browsers,mcp__claude-in-chrome__select_browser,mcp__claude-in-chrome__tabs_context_mcp,"
                  "mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__computer,"
                  "mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp' (max_results 9) rồi mới dùng; KHÔNG được kết luận 'không có Chrome' khi chưa nạp. ")
    chung = "Không vượt đăng nhập/captcha, không in token, không đăng bài hay bật quảng cáo. Trả lời ngắn gọn bằng tiếng Việt."
    # giành việc trên Sheet NGAY (nguyên tử) để máy kia/đám mây không nhận trùng
    nhan = []
    for k, t in can:
        ok = True
        if t in ("sua", "sua_treo", "bt", "bt_treo"):
            ok = gianh("QUANG-CAO", "A", k, "I", r"^(Cần sửa|Đang sửa)", f"Đang sửa (máy {may} {gio_vn()})")
        elif t == "dung":
            ok = gianh("SPY-ADS", "J", k, "I", r"^(Đã tải về SPY|Sếp cho dựng|Sếp yêu cầu|Đang edit)", f"Đang edit (máy {may} {gio_vn()})")
        elif t == "tai_code":
            ok = gianh("SPY-ADS", "J", k, "I", r"^Chờ máy tải", f"Đang tải (máy {may} {gio_vn()})")
        elif t == "page":
            ok = gianh("Untitled", "A", k, "I", r"^Cần sửa$", "Đang sửa")
        elif t == "hoi":
            ok = gianh("HOI-SEP", "A", k, "F", r"^$", f"Đang xử lý (máy {may} {gio_vn()})")
        elif t == "quet":
            if any(x == "quet" for _, x in nhan):
                continue  # 1 page / lượt
            ok = gianh("SPY-PAGE", "A", k, "F", r"^Chờ quét", f"Đang quét (máy {may} {gio_vn()})")
        if ok:
            nhan.append((k, t))
            st[k + "|" + t]["goi"] = now
        else:
            log(f"bỏ {k} ({t}): máy/lượt khác đã nhận")
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False)

    tc = [k for k, t in nhan if t == "tai_code"]
    if tc:
        import datetime
        hom_nay = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime("%d-%m-%Y")
        ds = []
        for k in tc:
            r = dong_tai[k]
            iso = ngay_iso(r.get("A", ""))
            ngay = f"{iso[8:10]}-{iso[5:7]}-{iso[:4]}" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso) and "LINK SẾP GỬI" in r.get("H", "") else hom_nay
            ds.append({"k": k, "who": r.get("D", "").strip(), "url": r.get("F", "").strip().split()[0], "ngay": ngay, "h": r.get("H", "")})
        log("TẢI bằng code (không token): " + ", ".join(tc))
        tep = os.path.join(TMP, "tai_code.json")
        json.dump(ds, io.open(tep, "w", encoding="utf-8"), ensure_ascii=False)
        open(khoa("tai"), "w").write(str(time.time()))
        py = sys.executable
        if py.lower().endswith("python.exe"):
            py = py[:-10] + "pythonw.exe"
        base = 0x00000008 | 0x00000200 | 0x08000000
        try:
            subprocess.Popen([py, os.path.abspath(__file__), "--may", a.may, "--chay", "tai_code", "--tep", tep], cwd=KHO, close_fds=True, creationflags=base | 0x01000000)
        except OSError:
            subprocess.Popen([py, os.path.abspath(__file__), "--may", a.may, "--chay", "tai_code", "--tep", tep], cwd=KHO, close_fds=True, creationflags=base)

    tai = [k for k, t in nhan if t == "tai"]
    if tai and not tc:  # cùng khoá làn TẢI: phút này đã chạy tải code thì Claude chờ phút sau
        log("gọi Claude TẢI: " + ", ".join(tai))
        tach_roi(a.may, "tai", (
            nap_chrome + f"Canh SPY (máy {may}) – luồng TẢI. Tab SPY-ADS có dòng 'Chờ máy tải': {', '.join(tai)}. Làm ngay theo tac-vu/spy-tai-video-may.md: "
            f"chọn Chrome máy này bằng select_browser {CHROME[a.may]} (không có thì list_connected_browsers chọn cái còn kết nối), "
            f"đổi I sang 'Đang tải' trước khi tải để máy kia không làm trùng, tải video (yt-dlp trước nếu hợp), đẩy Drive TƯ LIỆU QUẢNG CÁO/SPY/<ngày>, "
            f"cập nhật Sheet (I = 'Đã tải về SPY <ngày>', H giữ 'Drive: SPY/<ngày>'), xoá hẳn tệp tạm + thùng rác. CHỈ TẢI, KHÔNG dựng: "
            f"luồng DỰNG của máy sẽ tự nhận video ở phút kế tiếp. Đóng tab Chrome đã mở. {chung}"))

    # mỗi video 1 làn dựng riêng, chạy song song (video độc lập nhau)
    video = [(k, {"sua_treo": "sua", "bt_treo": "bt"}.get(t, t)) for k, t in nhan if t in ("sua", "sua_treo", "dung", "bt", "bt_treo")]
    for (k, t), lan in zip(video, lan_ranh):
        log(f"gọi Claude {'SỬA' if t == 'sua' else 'BIẾN THỂ' if t == 'bt' else 'DỰNG'} ({lan}): {k}")
        if t == "bt":
            p = (f"Canh việc (máy {may}, làn {lan}) – DỰNG BIẾN THỂ video quảng cáo {k} (tab QUANG-CAO; cột J = 'BIẾN THỂ của <mã gốc>: …'). "
                 f"Làm ĐÚNG mục 'BIẾN THỂ VIDEO NGHỈ MỎI' trong tac-vu/chay-qc-bao-cao.md. Dòng đã được giành: I = 'Đang sửa (máy {may} …)'; thêm dòng cột N '<giờ> – Video – đã tiếp nhận biến thể'. "
                 f"Tải video gốc + tư liệu gốc của mã gốc (cột F/K dòng gốc), dựng PC07 HyperFrames: CHỈ đổi hook 3 giây đầu (cảnh mạnh nhất giữa/cuối video đưa lên đầu + câu hook mới) và đổi nhạc (kho nhạc trend Mixkit, khác bài gốc); "
                 f"GIỮ cảnh thật, kết quả, ưu đãi, logo, outro, che mặt như bản gốc. kiem_tra_muot, soi mọi khung. File: THÀNH PHẨM QUẢNG CÁO/<thư mục ngày của mã gốc>/<yyyy-mm-dd>_VDx-BTn.mp4, bản xem nhẹ tao_ban_xem.py. "
                 f"Ghi dòng {k}: F link Drive, M caption (lấy caption gốc, đổi câu mở đầu), H = page của dòng gốc, I = 'Chờ duyệt đăng', N '<giờ> – Video – biến thể xong: <đổi hook gì, nhạc gì> – chờ Sếp duyệt'. "
                 f"Không làm được thì I = 'Cần sửa' + lý do cột K. Dùng thư mục làm việc riêng tên theo mã {k}. "
                 f"TRƯỚC khi dựng đọc skill .claude/skills/merah-video-qc-bai-hoc (SKILL.md + bai-hoc.md) và tự soát mục B trên bản render. ")
        elif t == "sua":
            p = (f"Canh việc (máy {may}, làn {lan}) – SỬA video quảng cáo {k} theo yêu cầu Sếp (tab QUANG-CAO, cột J = yêu cầu, cột N/K = lịch sử). "
                 f"Dòng đã được giành: I = 'Đang sửa (máy {may} …)'. Thêm 1 dòng cột N '<giờ> – Video – đã tiếp nhận', "
                 f"tải bản cũ + tư liệu gốc, sửa ĐÚNG yêu cầu cột J (xem ảnh khoanh lỗi nếu có link), PC07 HyperFrames, kiem_tra_muot, GIỮ NGUYÊN mã/tên file/thư mục/dòng Sheet "
                 f"(ghi đè file trên Drive cùng tên, bản cũ vào Thùng rác, tạo lại bản xem nhẹ tao_ban_xem.py), ghi I = 'Chờ duyệt đăng', thêm dòng N '<giờ> – Video – sửa xong (vN): <đã sửa gì> – chờ Sếp duyệt'. "
                 f"Không sửa được thì I = 'Cần sửa' + ghi lý do cột K. Máy có thể đang render 1 video khác song song – dùng thư mục làm việc riêng tên theo mã {k}. "
                 f"TRƯỚC khi sửa đọc skill .claude/skills/merah-video-qc-bai-hoc (SKILL.md + bai-hoc.md) và tự soát mục B; SỬA XONG BẮT BUỘC ghi bài học vào bai-hoc.md + thêm/sửa luật mục B theo mục C của skill, commit cùng bản sửa. ")
        else:
            p = (f"Canh việc (máy {may}, làn {lan}) – DỰNG video SPY {k}: làm mục 'DỰNG LUÔN TRÊN MÁY' trong tac-vu/spy-tai-video-may.md cho ĐÚNG video này "
                 f"(KHÔNG giao đám mây). Dòng SPY-ADS đã được giành: I = 'Đang edit (máy {may} …)'. PC07 HyperFrames theo .claude/agents/merah-ads-video.md, up THÀNH PHẨM QUẢNG CÁO, "
                 f"ĐẶT MÃ: ngày = ngày thư mục tư liệu (SPY/<ngày>, KHÔNG phải hôm nay); trước khi đặt mã TÌM dòng QUANG-CAO cũ cùng khoá nguồn (cột G/K) – có thì ghi đè dòng + giữ mã/tên file cũ, không có mới lấy VDn kế tiếp của ngày tư liệu "
                 f"(làn khác có thể đang dựng video khác cùng ngày: đọc lại Sheet ngay trước khi thêm dòng để không trùng mã). "
                 f"Ghi dòng QUANG-CAO 'Chờ duyệt đăng' + caption M, SPY-ADS I = 'Chờ Sếp duyệt (<mã QC>)', lỗi thì I = 'Lỗi dựng (<lý do>)'. "
                 f"Dùng thư mục làm việc riêng tên theo khoá {k}. Xoá hẳn tệp tạm trên máy và thùng rác. "
                 f"TRƯỚC khi dựng đọc skill .claude/skills/merah-video-qc-bai-hoc (SKILL.md + bai-hoc.md) và tự soát toàn bộ mục B trên bản render trước khi nộp. ")
        tach_roi(a.may, lan, p + chung)

    dg = [k for k, t in nhan if t == "dang"]
    if dg:
        log("gọi Claude ĐĂNG (Chrome): " + ", ".join(dg))
        tach_roi(a.may, "dang", (
            nap_chrome + f"Canh việc (máy {may}) – làn ĐĂNG. Sếp vừa duyệt: {', '.join(dg)} (QC:<mã> = dòng tab QUANG-CAO, PAGE:<mã> = bài tab đầu, TIN:<mã> = bài tab đầu ĐÃ ĐĂNG (hoặc 'Đã lên lịch' đã tới giờ hẹn) nhưng CHƯA có Tin 24h → chỉ đăng bù Tin; nếu I='Đã lên lịch' thì trước tiên kiểm bài đã lên đủ các page chưa (Business Suite tab Đã đăng), lên rồi ghi K 'Đã đăng dd/mm HH:MM (n page)' + I='Đã đăng' rồi mới đăng Tin; chưa lên thì báo lỗi, không đăng lại). "
            f"BẮT BUỘC Tin 24h cho MỌI bài page/QC vừa đăng, KHÔNG được bỏ (sếp nhắc 25/11): đăng MỖI ẢNH của bài thành 1 tin (bài 3 ảnh = 3 tin), video = 1 tin, trên ĐỦ các page đã đăng; ảnh tin làm bản 9:16 1080x1920 riêng (tai-nguyen/scripts/anh/anh_page_don_gian.py --ti-le 9:16) để không bị cắt; xong ghi K 'TIN 24H: đã đăng dd/mm HH:MM (n page, m tin)' – thiếu dòng này máy sẽ gọi lại. "
            f"Làm NGAY theo tac-vu/dang-bai-chrome.md: chọn Chrome máy này bằng select_browser {CHROME[a.may]}; giờ đăng QC đọc cột P "
            f"('Đăng ngay' → đăng luôn; 'Hẹn: yyyy-mm-dd HH:MM (giờ VN)' → LÊN LỊCH trên Business Suite đúng giờ đó, I = 'Đã lên lịch'); bài page theo B/C (giờ PH). "
            f"Rồi Tin 24h, seeding, lên ads theo luật gom lô (mục 7). LM:<mã> = dòng QC-TU-DONG 'Chờ lên LM' → lên nhóm Lượt mua theo mục 'VIDEO CLAUDE RA ĐƠN → LÊN LƯỢT MUA' cuối file (200k/ngày, mẹo đổi mục tiêu). NHAP:<mã> = dòng QC-TU-DONG 'Chờ đăng nháp' → mở Ads Manager (act={{ID_TK_QUANG_CAO}}), bấm 'Xem lại và đăng', chỉ đăng các nháp nhóm/quảng cáo tên CLAUDE, rồi đọc lại ngân sách/trạng thái live bằng connector Meta Ads, ghi H = 'Đã làm – đã đăng nháp'. TUYỆT ĐỐI không dùng fb_api/Graph API/token. Ghi Sheet để app hiện; đóng tab Chrome, chuyển FB về tài khoản cá nhân. "
            f"Trả lời ngắn gọn bằng tiếng Việt."))

    if chay_bl:
        log("gọi Claude KIỂM DUYỆT BÌNH LUẬN (Chrome)")
        tach_roi(a.may, "bl", (
            nap_chrome + f"Canh việc (máy {may}) – làn KIỂM DUYỆT BÌNH LUẬN. Làm ĐÚNG tac-vu/kiem-duyet-bl-chrome.md: select_browser {CHROME[a.may]}, tab riêng, "
            f"KHÔNG chuyển tài khoản FB sang page, chỉ thao tác Business Suite Hộp thư → Bình luận trên Facebook/Instagram. "
            f"Lệnh Sếp trước (bl_chrome_ghi.py lenh), rồi quét page theo bl_chrome_ghi.py trang: chế giễu/cười cợt/đùa cợt/tố lừa đảo/chửi/spam → XOÁ; "
            f"nghi ngờ/AI/edited/filter/totoo ba → ẨN; không chắc → Chờ Sếp; khiếu nại thật → không đụng. Ghi bằng bl_chrome_ghi.py ghi + moc. "
            f"TUYỆT ĐỐI không dùng fb_api/Graph API/token. Đóng tab đã mở. Trả lời 1–3 dòng tiếng Việt."))

    qp = [k for k, t in nhan if t == "quet"]
    if qp:
        log("gọi Claude QUÉT PAGE: " + qp[0])
        tach_roi(a.may, "quet", (
            nap_chrome + f"Canh SPY (máy {may}) – làn QUÉT PAGE. Tab SPY-PAGE dòng {qp[0]} (đã giành F = 'Đang quét'): đọc cột C (nền tảng) + D (page), "
            f"làm ĐÚNG tac-vu/spy-quet-page.md: select_browser {CHROME[a.may]} (không có thì list_connected_browsers chọn cái còn kết nối), "
            f"quét 2 luồng VIDEO + ẢNH gần nhất (tối đa 30 mỗi luồng), CHỈ lấy link bài gốc + link ảnh xem trước, KHÔNG tải, KHÔNG lưu Drive, "
            f"ghi bằng python tai-nguyen/scripts/spy_page_ghi.py --ma {qp[0]} --tep <json> (lỗi thì --loi). Đóng tab Chrome đã mở. {chung}"))

    pg = [k for k, t in nhan if t == "page"]
    hoi = [k for k, t in nhan if t == "hoi"]
    if pg or hoi:
        log("gọi Claude APP: " + ", ".join(pg + hoi))
        tach_roi(a.may, "app", (
            nap_chrome + f"Canh việc (máy {may}) – làn APP, làm NGAY theo tac-vu/nhan-vien-truc.md (bước 1 HOI-SEP và mục Yêu cầu sửa) cho đúng các việc sau, việc độc lập thì làm luôn trong lượt này: "
            + (f"(1) Bài fanpage Sếp yêu cầu sửa (tab Untitled, I đã giành = 'Đang sửa'): {', '.join(pg)} – đọc ghi chú cột J + lịch sử cột L + ảnh khoanh (ẢNH YÊU CẦU SỬA), "
               f"ghi L '<giờ> – Media – đã tiếp nhận', sửa đúng yêu cầu (ẢNH – quy trình sếp chốt 29/11, đọc skill merah-anh-bai-hoc + tai-nguyen/mau-thiet-ke/don-gian/README.md: dùng ChatGPT trên Chrome máy trực theo tai-nguyen/chatgpt-anh-mau.md, tab riêng, xong đóng tab; ảnh review/feedback/tin nhắn = ChatGPT vẽ nền mềm mại + tiêu đề có bóng, rồi code ghép ẢNH GỐC vào (tai-nguyen/scripts/anh/ghep_anh_len_nen_ai.py); ảnh người/cơ sở = đưa NGUYÊN ẢNH FULL vào ChatGPT, chỉ thêm chữ đẹp + logo MR (đính kèm logo thật) + icon Giáng sinh CHỈ tông xám–trắng–đỏ (KHÔNG vàng), giữ nguyên mặt/da/nền, soi lại logo + chính tả; che mặt bằng sticker TRƯỚC khi đưa ChatGPT; code thuần chỉ khi ChatGPT lỗi/hết lượt và phải ghi lý do vào L; KÍCH THƯỚC THEO SỐ ẢNH (sếp nhắc 29/11, để FB không che mất chữ/logo): bài 3 ảnh = ảnh 1 DỌC 1080x2160 (1:2) + ảnh 2–3 VUÔNG 1080x1080; bài 1 ảnh/4 ảnh xem README don-gian mục KÍCH THƯỚC – dặn ChatGPT đúng tỉ lệ, soi lại chữ/logo/mặt nằm trọn trong khung; caption tiếng Anh), up Drive bản mới, cập nhật G/H, bản cũ vào Thùng rác Drive, I = 'Chờ duyệt', L '<giờ> – Media – sửa xong (vN) – chờ Sếp duyệt'. " if pg else "")
            + (f"(2) Câu trả lời HOI-SEP chưa xử lý (cột F đã giành 'Đang xử lý (máy …)'): {', '.join(hoi)} – làm theo câu trả lời của Sếp, xong ghi F = 'Đã xử lý <giờ> – <đã làm gì>'. " if hoi else "")
            + "Không đăng bài/quảng cáo khi Sếp chưa duyệt. " + chung))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"lỗi: {e}")
        if "--thu" in sys.argv:
            raise
