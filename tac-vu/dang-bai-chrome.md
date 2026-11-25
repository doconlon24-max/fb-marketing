# Tác vụ MÁY: ĐĂNG BÀI QUA CHROME (Business Suite) – thay fb_api từ 23/11/2026

Sếp chốt 23/11/2026: KHÔNG đăng qua app/API/token nữa (app MERAH bị Meta xoá → bài đăng qua app bị gỡ). Mọi bài page + bài QC + Tin 24h + seeding làm bằng **Claude in Chrome** trên Meta Business Suite như người làm tay. Kích hoạt chính: **canh_spy.py làn ĐĂNG** (lịch Windows 1 phút, đọc Sheet bằng code, không tốn token) – sếp duyệt xong 1–2 phút là gọi `claude -p --chrome` (sếp chốt 24/11). Dự phòng: lịch app "MERAH – Đăng bài + lên ads Chrome" 3 tiếng/lần (bù Tin 24h, seeding, gom lô ads, việc bị lỡ) – nếu file khoá `%TEMP%\fb-canh-spy\dang_chay_dang.lock` mới hơn 80 phút thì làn ĐĂNG đang chạy → lịch dự phòng dừng ngay. Không có việc → trả lời 1 dòng, dừng ngay (tiết kiệm token).

## 0. Chuẩn bị
- Chrome máy chính; máy chính tắt → Chrome máy trực (`select_browser` 4f6b6d4a…). Đóng bảng tiện ích META.VN nếu che. Xong việc ĐÓNG mọi tab đã mở.
- Sheet `{{ID_DRIVE}}`: tab đầu (bài page) + tab `QUANG-CAO`.
- KHÔNG gõ mật khẩu, không đổi cài đặt page/tài khoản. Không đăng lên Beauty Jobs Makati, Beauty Jobs Manila, Fine Beauty Clinic.

## 1. Tìm việc (đọc Sheet)
- Tab đầu: I = `Đã duyệt` (chưa có `Đã hẹn giờ`/`Đã đăng` trong K); hoặc I = `Đã đăng`/`Đã lên lịch` mà K chưa có `TIN 24H: đã đăng` và giờ đăng đã tới.
- Tab QUANG-CAO: I = `Đã duyệt` mà L trống; hoặc I = `Đã đăng page` mà K chưa có `TIN 24H`.
- Seeding: dòng QUANG-CAO đã có L (ID post) mà O chưa có `Seeding bài mới` → seeding (mục 5).
- Lên ads: dòng QUANG-CAO `Đã đăng page` (có L) mà chưa có quảng cáo → xét luật gom lô 24h (mục 7).
- Không có gì → `Đăng Chrome: không có việc.` và dừng.

## 2. Đăng / hẹn giờ bài page (ảnh hoặc video)
- Business Suite composer: `business.facebook.com/latest/composer/?asset_id=<page id>` (bài ảnh) hoặc `/latest/reels_composer/?asset_id=<page id>` (reel). Chọn NHIỀU page trong cùng 1 composer khi bài đăng 10 page (ô chọn trang ở đầu composer).
- Tải file từ Drive về thư mục tạm (rclone `merah:`), video nén ≤10MB/lần (ffmpeg 2-pass ~9,3MB, `-nostdin`).
- Gắn file: JS chặn `HTMLInputElement.prototype.click` cho input file → bấm "Thêm ảnh/video" → `file_upload`.
- Giờ đăng (B/C, giờ PH): đã qua → "Đăng ngay"; tương lai → "Lên lịch" đúng ngày giờ PH. Bỏ tích "Phụ đề" tự động.
- CAPTION: lúc tạo thước phim caption KHÔNG lưu → đăng xong mở bài theo ID: `business.facebook.com/latest/composer/?asset_id=<page>&business_content_id=<post_id>&ref=biz_tools_published_fb_posts_tab_edit_composer` → focus ô contenteditable → GÕ PHÍM (`computer type`) → Esc → "Đăng"/"Lưu". Bài ảnh thường: gõ caption bằng phím ngay trong composer, kiểm lại sau khi đăng.
- Lấy post ID từ danh sách Bài viết (React props từng dòng, regex `122\d{12,}`), luôn mở theo ID, không theo vị trí dòng.
- Ghi Sheet đúng mẫu `tai-nguyen/app-fb-studio.md` mục "GHI MỐC ĐĂNG BÀI PAGE" (I + K, giờ VN, Post ID từng page). Đăng khác giờ ghi → sửa B/C/D + K "Dời lịch …".

## 3. Bài QC (tab QUANG-CAO, I = Đã duyệt)
Giờ đăng = cột **P** (sếp chọn trong app khi duyệt): `Đăng ngay` (hoặc trống) → đăng luôn; `Hẹn: yyyy-mm-dd HH:MM (giờ VN)` → LÊN LỊCH trên Business Suite đúng giờ đó (giờ PH = VN + 1), I = `Đã lên lịch`, K thêm `Đã hẹn giờ dd/mm HH:MM`; tới giờ lượt sau kiểm bài đã lên rồi ghi L + I = `Đã đăng page`, Tin 24h, seeding, ads. Đăng reel lên ĐÚNG page cột H (mục 2) → L = ID post, I = `Đã đăng page`, K thêm `Đã đăng dd/mm HH:MM (<page>). Post ID: …` → Tin 24h (mục 4) → seeding (mục 5).

## 4. Tin 24h
Business Suite → Tạo tin (`business.facebook.com/latest/story_composer/?asset_id=<page>`) → gắn ảnh đầu/video của bài → chọn đúng các page của bài → Chia sẻ. K thêm `TIN 24H: đã đăng dd/mm HH:MM (n page)`. Lỗi → `TIN 24H: lỗi – <lý do>`, lượt sau thử lại.

## 5. Seeding (bài QC mới) – theo bộ nhớ fb-khong-dang-qua-app
`facebook.com/<page id>` → "Chuyển ngay" sang page → kiểm ô bình luận ghi "Bình luận dưới tên <page>" (KHÔNG phải tên cá nhân, sai thì dừng) → `facebook.com/permalink.php?story_fbid=<post>&id=<page id>` → input file ẩn (bank) + `file_upload` 10 ảnh feedback (nữ/nam đúng khách trong video) → JS gán từng file vào input của ô bình luận, chờ 4s → gõ 1 câu EN + CTA → Enter → kiểm đủ 10. Xong chuyển lại tài khoản cá nhân (menu avatar). O thêm `Seeding bài mới: đã bình luận dd/mm (10 ảnh, page …, qua Chrome)`.

## 6. Báo sếp
Chỉ báo qua app (Sheet I/K/L/O để app hiện), không email trừ khi lỗi. Quá giờ >2 tiếng mà không đăng được → ghi HOI-SEP cho sếp chọn Dời/Bỏ.

## 7. Lên ads cho bài QC (24/7, tự lên – không hỏi lại)
Luật gom lô 24h (bộ nhớ fb-luat-gom-24h, `quang-cao/quy-chuan-1-1-3.md` mục 2 + mục 8): đủ ≥5 video chờ (cùng tệp) → LÊN NGAY 5 video theo thứ tự đăng; video thừa mở cửa sổ 24h mới, hết 24h không có video mới → lên nhóm riêng 1 video; <5 video → gom 1 lô lên lúc 0h00 VN – nếu đã qua 0h00 nhưng CHƯA tới giờ nhóm bật (06:00 PH = 05:00 VN) thì VẪN LÊN LUÔN, không chờ 0h hôm sau (sếp nhắc 24/11); lô đã lên lịch mà CHƯA chạy (trước 06:00 PH) đang 3–4 video → video mới cùng tệp THÊM VÀO lô đó tới đủ 5 (nhân bản 1 quảng cáo trong nhóm, đổi bài, ngân sách nhóm = 75k × số video), video thừa mở cửa sổ 24h mới; nam/nữ tách lô; 75k/video (theo lô cũ BACK UP: 26k × số QC khi sếp dặn); trong trần 3tr CLAUDE.
Cách lên (không API): MCP `ads_create_ad_set` / `ads_create_ad` tạo NHÁP trong camp CLAUDE tin nhắn (start_time 06:00 PH hôm sau, tuổi 26–64, chỉ Facebook, bỏ Reels overlay, 16km Makati) → Ads Manager trên Chrome (BM MERAH TKQC): "Chọn bài viết" đúng caption/ID ở cột L (chỉ 1/1) → "Mẫu đã lưu" = "MAXFILL bốc thăm" → bỏ tick 3 đề xuất Meta → "Xem lại và đăng". Tên theo quy chuẩn `CLAUDE - …`. Ghi O + tab QUANG-CAO tên lô/ID nhóm; báo qua app (QC-TU-DONG "Đã làm – Lên lô").

## LÔ CŨ / BACK UP RA ĐƠN → LÊN LƯỢT MUA NGAY (sếp chốt 24/11/2026)
- CHỈ áp cho nhóm tên có "BACK UP" (video đã từng chạy, có số liệu cũ: Lô 1–5 BACK UP + 2 nhóm riêng 13/11 VD2, 15/11 VD3). Lô MỚI chưa từng có số liệu → vẫn theo luật cũ (quy chuẩn mục 60: video có đơn ≤750k mới đưa sang LM, video thắng ngày 4–7…).
- Mỗi lượt canh (0h + 3 tiếng) đọc `onsite_conversion_purchase` (và các khoá lượt mua) của từng quảng cáo trong nhóm BACK UP. Có đơn mới so với lần ghi trước VÀ video đó chưa có nhóm LM đang chạy với bài mới → ghi tab QC-TU-DONG: B `Chờ lên LM` · D ID quảng cáo · E tên video · F `post <ID bài mới cột L>` · G `<n> đơn, chi <x>đ` · H theo GIỜ VN lúc phát hiện: **trước 14h00 → `Chờ làm`** (lên ngay, nhóm chạy luôn để kịp ngân sách trong ngày); **từ 14h00 trở đi → `Chờ 0h`** (máy lên lúc 0h, nhóm bật 06:00 PH sáng hôm đó). Không ghi trùng video đã có dòng `Chờ lên LM` chưa xong.
- Cách lên (máy, Chrome – không API): camp LM xuyên suốt {{ID_FACEBOOK}}, nhân bản nhóm LM có sẵn (bỏ 3 đề xuất), tên `CLAUDE - LM - dd/mm - MAXFILL - <VDx> - <Nữ/Nam> 26-64 - Makati 16km`, 100k/ngày, tuổi 26–64, chỉ Facebook, bỏ Reels overlay + Stories, 16km; quảng cáo `CLAUDE - LM - <ngày thành phẩm> - MAXFILL - VDx`: Nhập ID bài viết MỚI (cột L) + gỡ bài cũ + "Mẫu đã lưu" = MAXFILL bốc thăm. Start: `Chờ làm` → chạy NGAY; `Chờ 0h` → 06:00 PH. Xong: QC-TU-DONG H = `Đã làm – nhóm <ID>`, QUANG-CAO O thêm `LM: <tên nhóm> (<ID>)`. Giữ tổng CLAUDE ≤ 3tr.
