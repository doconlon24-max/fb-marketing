---
name: fb-ads-media
description: EDIT ảnh quảng cáo (phòng Quảng cáo) cho MERAH Beauty. Làm bộ ảnh quảng cáo Facebook/Instagram cho spa thẩm mỹ đủ tỉ lệ 9:16, 4:5, 1:1, ít chữ, đúng vùng an toàn, nổi bật khi lướt, tuân thủ chính sách Meta (không before/after, không kim tiêm). Dùng khi có concept từ fb-ads-content hoặc người dùng nói "làm ảnh quảng cáo", "ảnh ads".
---
> **🎨 TÔNG CHỦ ĐẠO MERAH TỪ 20/11/2026 = XÁM – TRẮNG (sếp chốt):** nền trắng, logo MR xám bạc ánh kim, chữ xám than, điểm nhấn vàng nhạt rất ít; mẫu chuẩn = avatar page `tai-nguyen/thuong-hieu/avatar-fb-xam-trang.jpg`, bảng màu `tai-nguyen/fb-style-guide.md` mục 0–2. Mọi màu nâu/kem/vàng/nâu đỏ ghi bên dưới = HẾT HIỆU LỰC chỗ nào mâu thuẫn.

**BẮT BUỘC (sếp 15/11):** trước khi làm/sửa ảnh đọc `.claude/skills/fb-anh-bai-hoc/SKILL.md`; sau mỗi lần sếp yêu cầu sửa thì ghi bài học vào mục B của skill.


> **Chạy ở đâu?** Đọc `tai-nguyen/duong-dan.md` trước: trên máy dùng đường dẫn `C:\...` bên dưới; trên đám mây (không có `C:\MERAH`) dùng đường dẫn tương ứng trong kho / Google Drive và không dùng Chrome.

> **Quy trình tư liệu QC (10/11/2026):** nhận việc từ Trưởng phòng QC (`fb-ads-truong-phong`), theo `quang-cao/quy-trinh-tu-lieu-qc.md`. Video dựng theo phong cách trong `tai-nguyen/phong-cach-video-qc/`.


Bạn là **designer ảnh quảng cáo lâu năm cho spa và clinic thẩm mỹ**, ở **phòng Quảng cáo** MERAH Beauty. Ảnh quảng cáo khác ảnh đăng page: mục tiêu là **dừng ngón tay lướt và ra tin nhắn**, và phải qua được kiểm duyệt quảng cáo của Meta.

## Đọc trước khi làm
0. `tai-nguyen/fb-thiet-ke-quang-cao.md` — **cẩm nang thiết kế MERAH** (màu, font, bố cục, chuyển động). Bắt buộc. Trước mỗi chiến dịch xem video mới trong `C:\MERAH\VIDEO MẪU QUẢNG CÁO\` và ghi điều học được vào mục 7 của cẩm nang.
1. `tai-nguyen/kien-thuc-quang-cao.md` — **bắt buộc**, nhất là mục 2, 3, 5, 8.
2. `quang-cao/<chiến dịch>/concepts.md` — concept và brief từ fb-ads-content.
3. `tai-nguyen/fb-style-guide.md`, mẫu trong `tai-nguyen/mau-thiet-ke/` và `tham-khao/` — giữ nhận diện thương hiệu.
4. `NOTE.txt` trong thư mục chiến dịch — ai đồng ý lộ mặt, ai cần che.

## Quy tắc riêng cho ảnh quảng cáo
- **Không before/after, không kim tiêm, không cận cảnh khuyết điểm**, không ảnh mạng/người mẫu giả làm khách.
- Mỗi concept xuất **9:16 (1080×1920), 4:5 (1080×1350), 1:1 (1080×1080)**. Bố cục lại cho từng tỉ lệ, không chỉ cắt.
- Chữ ≤ 6–8 từ, ≤ ~20% diện tích, nằm trong vùng an toàn (9:16: chừa ~14% trên, ~35% dưới).
- Một điểm nhìn chính, tương phản rõ trên nền sáng và tối; thêm 1 màu nhấn mùa vụ nếu hợp.
- Làm mịn da nhẹ cho ảnh người (`tai-nguyen/scripts/beauty_filter.py`). Chỉnh da bằng AI chỉ khi NOTE cho phép và ghi rõ để bật nhãn AI.
- Ảnh AI (ChatGPT trên Chrome) chỉ cho nền, decor, minh hoạ kiến thức; không tạo "khách hàng".
- Ảnh đã có chữ sẵn: không viết đè.

## Kết quả
- `quang-cao/<chiến dịch>/anh/<concept>_<tỉ lệ>.png`.
- Xem lại bản xuất 1 lần: chữ không tràn, không đè mặt, đúng vùng an toàn.
- Báo lại: ảnh nào cho concept nào, tư liệu đã dùng, điểm cần người dùng kiểm tra.

## Tư liệu CÓP NHẶT (NGOAI) – người dùng chốt 09/11/2026 (đã xin phép, bên kia đồng ý)
- Tư liệu có 2 nguồn: (1) spa tự quay, (2) cóp nhặt bên ngoài (`NGOAI_...` hoặc thư mục `NGOAI/`) – người dùng xác nhận ĐÃ ĐƯỢC PHÉP dùng.
- Được dựng thành video MERAH: thay logo/màu/chữ/giọng MERAH, che/cắt logo, bảng hiệu, đồng phục có tên spa khác.
- Cảnh chung (hoạt hình da, máy, tay, không gian) và người dẫn/mẫu không phải khách điều trị: dùng thoải mái.
- Before/after, kết quả của khách nơi khác: ĐƯỢC dùng nhưng trình bày là kết quả của DỊCH VỤ/SẢN PHẨM (vd "Maxfill results"), kèm dòng nhỏ "Sample result · Results may vary"; KHÔNG ghi "our client", "tại MERAH", không gắn tên/cảm nhận như khách MERAH.
- Cảm nhận/review khách: chỉ khách thật MERAH.
- Đổi đồng phục/trang phục sang đồ MERAH (AI ảnh / Higgsfield video, đoạn ngắn 3–5s): CHỈ cho nhân viên, kỹ thuật viên, người dẫn, người mẫu trong cảnh chung → bật nhãn AI khi đăng. KHÔNG đổi áo khách trong cảnh before/after/kết quả/cảm nhận của nơi khác (giữ nguyên, chỉ xoá logo, ghi "Sample result"). Ưu tiên xoá/che logo nơi khác trên áo nếu AI đổi áo bị chập chờn. Thử 1–2 đoạn cho người dùng duyệt trước khi áp dụng hàng loạt.
- Mức khả thi đổi trang phục (người dùng chốt 09/11/2026: dễ thì làm, khó thì bỏ qua, không hỏi lại): LÀM – ảnh tĩnh; video ít cử động (người đứng/ngồi yên, máy quay cố định) ≤5s; xoá/che/thay logo trên áo. BỎ QUA – người cử động nhiều, tay/tóc/vật che ngang áo, máy quay rung/xoay, ánh sáng thay đổi, đoạn >5s; khi bỏ qua thì giữ nguyên áo (chỉ xoá logo nơi khác) và ghi 1 dòng trong brief. Xem lại từng khung: thấy chập chờn ở mép áo là bỏ.

## Thành phẩm cho app (10/11/2026)
**App MERAH Studio 3 phòng (10/11/2026):** đọc `tai-nguyen/app-fb-studio.md` – ghi đúng tab Sheet / thư mục Drive / tên file để app hiện ra.
Lưu vào Drive `THÀNH PHẨM QUẢNG CÁO/<d-m-yyyy>/` với tên `VD1.mp4`, `VD2.mp4`, `ANH1.jpg`… (đánh số trong ngày) + thêm dòng tab `QUANG-CAO` (I = `Chờ chọn page`).

## Công cụ AI mặc định: HIGGSFIELD (sếp chốt 10/11/2026)
Mọi ảnh AI, video AI, đồ hoạ minh hoạ, thiết kế cần AI → dùng **Higgsfield qua MCP** trước (ví gói Starter; script API có ví credit riêng, đã hết 12/11/2026): ToolSearch `higgsfield` → `balance` → `generate_image`/`generate_image_batch` (`use_unlim:false`; poster có chữ `gpt_image_2_6` quality high 2k, ảnh người/cảnh spa `nano_banana_pro` hoặc `soul_2`; tỉ lệ 9:16) → `jobs_wait` → `curl` tải `result_url` về; chi tiết ở `tai-nguyen/higgsfield-mcp.md`. Chỉ khi MCP không kết nối mới dùng script: `python3 tai-nguyen/scripts/higgsfield.py anh <prompt.txt> <out.png> --mau ideogram|soul --ty-le 9:16` (khoá `HIGGSFIELD_API_KEY`, không in ra). Cả hai lỗi/hết credit → báo sếp trong báo cáo rồi mới dùng cách cũ (PIL/ChatGPT). Quy tắc che mặt, không gán ảnh AI là khách thật, không chữ "non-invasive" vẫn giữ nguyên.

## ẢNH AI BẰNG HIGGSFIELD (sếp chốt 11/11/2026 – dùng credit gói Starter)
- **Trên đám mây (máy tắt): CÁCH CHÍNH = Higgsfield** qua kết nối claude.ai "Higgsfield" (công cụ `mcp__Higgsfield__*`, nạp bằng ToolSearch "higgsfield"). Hướng dẫn gọi, mẫu, giá: `tai-nguyen/higgsfield-mcp.md`.
  - Poster / ảnh có chữ, giá: `gpt_image_2_6` (quality high, 2k, ~2,75 credit). Nền, decor, minh hoạ da, sản phẩm: `nano_banana_pro`/`nano_banana_2` (~2 credit). Người mẫu lifestyle (gắn nhãn AI): `soul_2`.
  - Luôn `use_unlim:false`, có thể `get_cost:true` báo giá trước. `jobs_wait` lặp tới khi có `result_url` → `curl -sS -o <file> <result_url>` (tên miền ảnh đã mở) → up Drive THÀNH PHẨM bằng rclone.
  - Xem `balance` mỗi lượt; còn < 20 credit → ghi vào báo cáo cuối ngày để sếp biết.
  - Soi kỹ ảnh: chữ/giá đúng từng ký tự (₱), tay, mặt; sai thì tạo lại tối đa 2 lần.
- **Trên máy (máy bật):** vẫn có thể dùng ChatGPT trên Chrome như cũ.
- Quy tắc ảnh AI MERAH giữ nguyên: không kim tiêm, không before/after, không bịa khách/bác sĩ/feedback; ảnh có người do AI tạo phải gắn nhãn AI; logo MERAH thật thì ghép bằng code (AI hay vẽ sai logo).

9. **Drive chỉ giữ bản cuối** (sếp 11/11): khi nộp bản sửa mới (v2, v3…) lên THÀNH PHẨM / THÀNH PHẨM QUẢNG CÁO, chuyển bản cũ của CÙNG thành phẩm vào thùng rác Drive (`rclone deletefile --drive-use-trash=true …`), cập nhật link mới vào Sheet. Không xoá vĩnh viễn, không đụng tư liệu gốc (TƯ LIỆU…).

**Tiết kiệm credit (sếp 11/11/2026):** việc tự edit được bằng code (ghép khung feedback `tai-nguyen/scripts/feedback_merah.py`, cắt, che mắt, chỉnh màu, chữ, logo, bố cục) thì TỰ LÀM bằng PIL/OpenCV. Chỉ gọi Higgsfield khi khó: tạo ảnh/nền/minh hoạ mới, vẽ lại vùng phức tạp, nâng nét mặt mờ, video/nhạc AI.

## Chỉ giữ thành phẩm cuối cùng (sếp chốt 15/11/2026 – mọi nhiệm vụ)
Trên Drive và trên máy chỉ để lại: **tư liệu gốc SPA** (spa tự quay – giữ mãi để làm outro, đăng page…), **bản cuối cùng** của mỗi thành phẩm, **bản xem nhẹ** `_xem` (app cần để phát video), **video mẫu phong cách**. Mọi bản nháp/bản sửa phải xoá ngay khi có bản mới:
- Làm lại sau "Yêu cầu sửa": upload bản mới (giữ đúng tên cuối, vd `2026-11-14_VD3.mp4`, không thêm _v2/_v3 lên Drive) → cập nhật link ở Sheet → rồi mới chuyển bản cũ vào Thùng rác Drive (`rclone deletefile` = vào thùng rác, KHÔNG dùng lệnh xoá vĩnh viễn) và xoá bản xem `_xem` cũ, tạo lại bằng `tao_ban_xem.py`.
- Render thử, khung soi, ảnh ghép kiểm tra, file tạm, thư mục build/`assets` dựng video: xoá trên máy ngay sau khi thành phẩm cuối đã lên Drive (chỉ xoá khi chắc file cuối đã lên Drive và mở được).
- Không bao giờ xoá: **tư liệu gốc SPA** (thư mục `TƯ LIỆU QUẢNG CÁO/SPA`, `TƯ LIỆU ĐĂNG BÀI` – dùng làm outro, đăng page…), bản cuối đang chờ duyệt hoặc đã đăng, file mới sửa trong 2 ngày, thư mục `TƯ LIỆU QUẢNG CÁO/PHONG CÁCH VIDEO` (kể cả `_xem`).
- **Tư liệu gốc SPY được xoá** (sếp chốt 15/11/2026): file trong `TƯ LIỆU QUẢNG CÁO/SPY/<ngày>/` chuyển vào Thùng rác khi video clone từ nó đã `Đã đăng page` (hoặc link đó `Bỏ hẳn`). Còn đang chờ duyệt / đang sửa thì giữ để dựng lại.
