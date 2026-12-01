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
- Lên ads: dòng QUANG-CAO `Đã đăng page` (có L) mà chưa có quảng cáo → xét luật gom lô mốc 0h (mục 7).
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
- **Biến thể (mã có `-BT`, sếp duyệt 25/11):** KHÔNG gom lô 24h – thêm vào chính nhóm của video gốc theo mục 'BIẾN THỂ VIDEO NGHỈ MỎI' trong tac-vu/chay-qc-bao-cao.md.
Luật gom lô MỐC 0h (sếp chốt 27/11, thay cửa sổ 24h; quy-chuan-1-1-3.md mục 2): đủ 4 video chờ cùng tệp → lên ngay lô 4, HẸN start 06:00 PH gần nhất; chưa đủ 4 → chờ 0h VN rồi lên đúng số đang có, hẹn 06:00 PH; 0h–06:00 PH có video mới cùng tệp → CHÈN vào lô đang hẹn giờ cho đủ 4 (nhân bản 1 QC trong nhóm, đổi bài, ngân sách = 75k × số video). Chưa lên thì chỉ ghi `Ads: chờ …`, đã lên mới ghi `Lên ads: dd/mm HH:mm <nhóm>`. Nam/nữ tách lô; chỉ điện thoại + chỉ FB; trong trần 3tr CLAUDE.
Cách lên (không API): MCP `ads_create_ad_set` / `ads_create_ad` tạo NHÁP trong camp CLAUDE tin nhắn (start_time 06:00 PH hôm sau, tuổi 26–64, chỉ Facebook, bỏ Reels overlay, 16km Makati) → Ads Manager trên Chrome (BM MERAH TKQC): "Chọn bài viết" đúng caption/ID ở cột L (chỉ 1/1) → "Mẫu đã lưu" = "MAXFILL bốc thăm" → bỏ tick 3 đề xuất Meta → "Xem lại và đăng". Tên theo quy chuẩn `CLAUDE - …`. Ghi O + tab QUANG-CAO tên lô/ID nhóm; báo qua app (QC-TU-DONG "Đã làm – Lên lô").

## VIDEO CLAUDE RA ĐƠN → LÊN LƯỢT MUA (sếp chốt 24/11; mở rộng mọi video CLAUDE + chờ 72h + ≤750k/đơn 25/11/2026)
- Áp cho MỌI quảng cáo tên bắt đầu `CLAUDE` trong camp tin nhắn (BACK UP lẫn lô mới). Bài học 25/11: VD3 22/11 (Lô 6) ra 2 đơn mà bị sót vì trước đây chỉ quét nhóm BACK UP.
- Điều kiện (sếp chốt 25/11):
  - **Lô mới:** video camp tin nhắn đã chạy ĐỦ 72h (tính từ lúc nhóm bắt đầu chạy) VÀ có ≥1 đơn (`onsite_conversion_purchase`, từ trước tới nay) VÀ tổng chi ÷ số đơn **≤ 750k** (ngưỡng camp TIN NHẮN – đúng chỗ dùng 750k; 600k là mức chạy/tắt của camp LƯỢT MUA sau khi lên) VÀ **giá tin (`cost_per_action_type:onsite_conversion.messaging_conversation_started_7d`, từ trước tới nay) ≤ 20k** (sếp chốt 28/11 – LM VD5 14/11 giá tin 24,6k ra 1 đơn chỉ là may; giá tin cao = khách chưa thật sự quan tâm) VÀ chưa có nhóm LM đang chạy (đọc camp LM {{ID_FACEBOOK}}, khớp theo tên VDx + ngày thành phẩm hoặc creative/bài viết). Chưa đủ 72h thì chưa ghi, chờ lượt canh sau.
  - **Nhóm BACK UP** (sếp chốt 28/11, thay luật 24/11): lên LM theo ĐÚNG luật lô mới ở trên (đủ 72h + có đơn + ≤750k/đơn + giá tin ≤20k), xét ĐỒNG LOẠT mọi video đủ điều kiện mỗi lượt 0h.
  - Sau khi lên LM: video LM chạy tới mức (số đơn + 1) × 600k mà chưa có đơn tiếp theo thì tắt (luật camp lượt mua).
  - Lý do chờ: 1 đơn đầu trên tiền nhỏ hay là may. LM VD2 16/11 (505k, 0 đơn) và VD3 Nam 15/11 (272k, 0 đơn) đều lên quá sớm.
- Mỗi lượt canh (0h + 3 tiếng) đọc đơn của từng quảng cáo CLAUDE tin nhắn. Có đơn mới so với lần ghi trước và đủ điều kiện → ghi tab QC-TU-DONG: B `Chờ lên LM` · D ID quảng cáo · E tên video · F `post <ID bài cột L>` (hoặc `creative <creative_id>` của quảng cáo tin nhắn) · G `<n> đơn, chi <x>đ` · H theo GIỜ VN lúc phát hiện: **trước 14h00 → `Chờ làm`** (lên ngay, nhóm chạy luôn); **từ 14h00 → `Chờ 0h`** (máy lên lúc 0h, nhóm bật 06:00 PH sáng hôm đó). Không ghi trùng video đã có dòng `Chờ lên LM` chưa xong.
- Cách lên (đã chạy được 25/11):
  1. MCP `ads_create_ad_set` NHÁP trong camp {{ID_FACEBOOK}}. Tên `CLAUDE - LM - dd/mm - MAXFILL - <VDx ngày thành phẩm> - <Nữ/Nam> 26-64 - Makati 16km`, **200k/ngày (sếp chốt 25/11)**, MESSAGING_PURCHASE_CONVERSION, MESSENGER, IMPRESSIONS, 1 ngày click. Tuổi 26–64, đúng giới của video, Makati 16km, chỉ Facebook (feed, instream_video, marketplace, search, facebook_reels, profile_feed), **chỉ ĐIỆN THOẠI `device_platforms: ["mobile"]` (sếp chốt 27/11 – người Philippines ít dùng máy tính; Ads Manager: Vị trí → Thiết bị = Thiết bị di động)**, advantage_audience 0 (tắt Advantage+ đối tượng), vị trí thủ công (tắt Advantage+ vị trí). **MỚI 27/11: KHÔNG tạo nhóm/quảng cáo LM bằng MCP nữa** – nhóm 26/11 VD3 tạo bằng MCP thiếu page (promoted_object trống) → "Ad Processing Error #2643223", 0đ. Làm trong Ads Manager: nhân bản 1 nhóm LM đang chạy tốt → đổi tên, giới, ngân sách 200k → quảng cáo "Nhập ID bài viết" + mẫu MAXFILL bốc thăm → Đăng → đọc lại promoted_object có page_id. Start: `Chờ làm` → ngay; `Chờ 0h` → 06:00 PH.
  2. MCP `ads_create_ad` tên `CLAUDE - LM - <ngày thành phẩm> - MAXFILL - VDx`, creative = `{"creative_id": <creative của quảng cáo tin nhắn gốc>}`. Cách này giữ đúng bài + mẫu tin đang chạy.
  3. MCP sẽ báo "Performance goal isn't available" (lỗi giả). Xử lý trong Ads Manager (Chrome, BM MERAH TKQC), mở nhóm nháp:
     - đổi mục tiêu tạm sang "Tăng tối đa số cuộc trò chuyện", rồi chọn lại "Tăng tối đa số lượt mua qua tin nhắn" (chọn option bằng ref, KHÔNG bằng toạ độ);
     - Meta tự đổi ngân sách sang mức đề xuất → gõ lại 200000 vào ô ngân sách trên giao diện (không sửa bằng MCP sau bước này, lỗi sẽ quay lại);
     - kiểm ngày bắt đầu, rồi bấm nút xanh "Đăng".
  4. Đọc lại live: `optimization_goal` = MESSAGING_PURCHASE_CONVERSION, ngân sách 200000, start đúng. Sai mục tiêu thì không sửa được (bị khoá): tạm dừng nhóm sai, lên lại.
- Xong: QC-TU-DONG H = `Đã làm – nhóm <ID>`, QUANG-CAO O thêm `LM: <tên nhóm> (<ID>)`. Giữ tổng CLAUDE ≤ 3tr; vượt trần thì ghi đề xuất, không lên.

## Bài học 25/11 (đăng lại bài 20261125-1700)
- Composer ảnh chỉ đăng 1 page/lần → lặp 10 page. Gắn ảnh: chặn `HTMLInputElement.click`, bấm "Thêm ảnh/video", gắn input file vào body (`aria-label`) → `find` → `file_upload` 3 ảnh. Caption bài ẢNH: dán bằng sự kiện `paste` (DataTransfer text/plain) vào ô `[role=combobox][contenteditable]` → LƯU ĐƯỢC (kiểm innerText ≥ độ dài caption + bản xem trước). Bấm "Đăng" bằng JS, đọc `ID: <post>` trong hộp gợi ý quảng cáo rồi bấm "Để sau".
- Gỡ bài: danh sách Bài viết → nút "Mở menu thả xuống" của đúng dòng (lọc dòng theo caption + giờ, hoặc ô chọn "Chọn mục có ID …") → "Quản lý bài viết" (mouseover + click) → "Xóa bài viết" → hộp "Chuyển vào thùng rác" (khôi phục được 30 ngày). Danh sách tải chậm: chờ đủ dòng rồi mới chọn.
- Tin 24h BẮT BUỘC sau MỌI lần đăng (sếp 25/11: "duyệt xong chả bao giờ đăng tin"): MỖI ẢNH của bài = 1 tin (bài 3 ảnh = 3 tin, tải nhiều ảnh cùng lúc trong 1 lần tạo tin), trên đủ các page. canh_spy tự gọi làn ĐĂNG với `TIN:<mã>` khi bài đã đăng mà K chưa có `TIN 24H: đã đăng`. `story_composer/?asset_id=<page>` (1 page/lần), dùng ảnh 9:16 RIÊNG (1080×1920) – ảnh 1:2 bị cắt mất chữ đáy. Bấm "Chia sẻ" → trang tự chuyển sang `content_calendar` = đã đăng.
- Bài 3 ảnh: ảnh 1 = 1080×2160, ảnh 2–3 = 1080×1080 (FB hiển thị 1:2 + 2 ô vuông).

## Bài học 27/11 (Tin 24h cho video QC)
- Tin video Facebook tối đa **30 giây** (Business Suite báo "Thu ngắn thời lượng video"). Video QC 45–48s → làm bản tin 29,5s bằng ffmpeg: 20s đầu (hook) + 9,5s cuối (ưu đãi + CTA), afade 0,3s ở chỗ nối. Nhiều video thì thêm từng file vào cùng 1 lần tạo tin (mỗi file = 1 tin, mỗi lần file_upload <10MB).
- file_upload chỉ nhận file trong thư mục làm việc (C:\MERAH\he-thong\...), không nhận %TEMP%.

## Bài học 27/11 tối (bài 20261127-1901, reel hẹn 28/11 19:00 PH)
- reels_composer chọn "Lên lịch" (múi Asia/Jakarta = giờ VN), hộp báo "Đã lên lịch… 28 Tháng 11" NHƯNG thước phim lên page NGAY (tab Đã lên lịch trống, timeline hiện "4 phút"). Lần sau hẹn giờ reel: làm 1 page trước, kiểm timeline/tab "Đã lên lịch" rồi mới làm 9 page còn lại; sai thì dùng composer bài thường (`/latest/composer/`, gắn video) để hẹn giờ.
- Caption dán lúc tạo thước phim chỉ giữ ở page đầu; 9 page sau mất → sửa bằng link `business_content_id` (bấm ô Văn bản → paste DataTransfer → bấm "Đăng"). Lấy ID: danh sách Đã đăng → bấm tiêu đề dòng đầu → `content_id` trên URL.
- file_upload tính tổng dung lượng cả browser_batch (≤10,4MB) → mỗi batch chỉ 1 lần tải video 8MB.

## Bài học 28/11 (bài ảnh 20261128-1900 đăng ngay + 1901 hẹn giờ)
- Composer bài ảnh có công tắc "Chia sẻ lên tin trên Facebook" BẬT SẴN → bài đăng tự share lên tin (ảnh 1:1). Vẫn đăng Tin 9:16 riêng như luật; công tắc này bấm bằng click/JS không tắt được, để nguyên.
- Hẹn giờ bài ảnh: bật input aria-label "Đặt ngày và giờ" → JS focus input aria-label "giờ" → phím "1 8" → focus "phút" → phím "0 0" → blur, kiểm text khung giờ = HH:MM rồi bấm "Lên lịch", chờ chữ "Đã lên lịch đăng bài viết". Giờ trong composer + danh sách = GIỜ VN (múi trình duyệt GMT+7) → 19:00 PH nhập 18:00. Bài ảnh hẹn giờ KHÔNG bị lên sớm như thước phim (kiểm tab Đã lên lịch).
- Ref input file sau `find` thường lặp lại theo page (ref_242/248/236; story_composer ref_149) → mỗi page vẫn gọi `find` rồi file_upload trong cùng batch.

## Bài học 29/11 (bài ảnh 20261129-1901 đăng ngay 10 page)
- Trong `browser_batch`, `localStorage.getItem` trả về null → ô caption bị dán chữ "null". Caption phải nhúng thẳng trong JS (template literal), kiểm `innerText` bắt đầu đúng câu đầu + độ dài khớp rồi mới bấm "Đăng".
- Xoá nội dung ô caption bằng execCommand('selectAll'/'delete') làm composer vỡ giao diện (ô Văn bản biến mất) → tải lại trang làm từ đầu. Lỡ dính chữ thừa: đặt con trỏ đầu ô bằng Range rồi bấm phím Delete.
- Ref input file composer đổi theo page (ref_242/248/236) – luôn đọc ref từ `find` trước khi file_upload; story_composer luôn ref_149, tải 3 ảnh TIN 1 lần → 3 tin/page.
