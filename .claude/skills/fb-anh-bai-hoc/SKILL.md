---
name: fb-anh-bai-hoc
description: Sổ bài học LÀM ẢNH MERAH (ảnh page, carousel, ảnh quảng cáo, ảnh feedback/seeding) rút từ mọi lần sếp góp ý. BẮT BUỘC đọc trước khi làm hoặc sửa bất kỳ ảnh nào, và BẮT BUỘC ghi thêm bài học sau mỗi lần sếp yêu cầu sửa. Dùng khi "làm ảnh", "thiết kế ảnh", "carousel", "ảnh quảng cáo", "ảnh feedback", "che mặt", "Higgsfield".
---
> **🚨 CHUẨN MỚI ẢNH PAGE TỪ 25/11/2026 – ĐƠN GIẢN (ưu tiên trên mọi mục bên dưới):** ảnh thật để nguyên tràn khung; logo MR trắng/bạc nhỏ góc trên trái; icon Giáng sinh nho nhỏ góc trên phải; tiêu đề (pill chữ hoa + serif; CHỮ CHỈ TRẮNG/XÁM, KHÔNG vàng – nền sáng xám than, nền tối trắng); watermark mờ nếu được. **CẤM** frame/khung/băng rôn/viền/nền AI/thay nền – khách phản ánh ảnh trong khung "không đáng tin". Mẫu + quy tắc: `tai-nguyen/mau-thiet-ke/don-gian/README.md`; LÀM BẰNG `python tai-nguyen/scripts/anh/anh_page_don_gian.py vao ra --ti-le 3:4|4:3 [--cat] [--che x,y,w] [--pill/--dong1/--nhan]` (logo + icon_noel.png + watermark tự có). Bài 3 ảnh: 1 dọc người + 2 ngang feedback cắt cận. Các bài học về khung, băng rôn, khung xám trắng, khung kem bên dưới = HẾT HIỆU LỰC.

> **🎨 TÔNG CHỦ ĐẠO MERAH TỪ 20/11/2026 = XÁM – TRẮNG (sếp chốt):** nền trắng, logo MR xám bạc ánh kim, chữ xám than, điểm nhấn vàng nhạt rất ít; mẫu chuẩn = avatar page `tai-nguyen/thuong-hieu/avatar-fb-xam-trang.jpg`, bảng màu `tai-nguyen/fb-style-guide.md` mục 0–2. Mọi màu nâu/kem/vàng/nâu đỏ ghi bên dưới = HẾT HIỆU LỰC chỗ nào mâu thuẫn.

# Sổ bài học ảnh MERAH

Mục tiêu: lỗi sếp đã bắt một lần thì không lặp lại. Áp dụng mọi máy (laptop, PC trực) và đám mây.

## A. Trước khi làm – tự soát theo mục B, đặt thành phẩm CẠNH mẫu đã đăng để so.

## B. Luật đã học
- **(25/11 v3) Ảnh khách đơn bị chê "xấu ghê, thiết kế xấu, cho vào AI làm cho chuyên nghiệp" khi chỉ dán ảnh chụp tường phòng vào khung nền:** làm kiểu STUDIO – tách khách khỏi nền (GrabCut + mặt nạ gợi ý, soi mặt nạ trước), đặt lên nền spa Noel AI (`tai-nguyen/thu-ai/nen_spa_giang_sinh.png`, làm mờ chiều sâu, kéo 45% về xám trắng), quầng sáng mềm + bóng nhẹ, chữ tối giản trên dải mờ trắng, KHÔNG khung dày. Code: `tai-nguyen/scripts/anh/anh_khach_studio_ai.py`. Có khoá Higgsfield thì tạo nền mới hợp ảnh.
- **(25/11 v4) Sếp chê che mặt chưa kỹ + thiết kế xấu (bài 20261125-1700):** CHE MẶT KHÁCH = TRÁI TIM HỒNG bóng viền trắng, to kín từ chân tóc tới cằm (không để lộ trán/cằm; sticker Santa nhỏ bị chê). Phong cách Sếp thích = BĂNG RÔN NOEL: nền trắng bokeh, ruy băng đỏ viền vàng 2 góc trên, cành thông + châu đỏ/vàng + đèn ấm ở góc, logo MR bạc, "Merry Christmas" chữ thư pháp BẠC, dòng "THANK YOU FOR CHOOSING MERAH" có gạch 2 bên (mẫu `sua_page_20261125-1700_202611251541_1.jpg`). Ảnh ngang review dùng cùng phong cách (tiêu đề bạc + 5 sao, review cắt cận chữ to). Code: `tai-nguyen/scripts/anh/bai_khach_banner_noel.py` (khách tách nền bằng mask + `--tim x,y,w`).
- **(25/11) Bài 3 ảnh khách + review (20261125-1700):** ảnh KHÁCH là ảnh 1 (dọc 3:4, đăng đầu) → FB xếp 1 ảnh dọc lớn + 2 ảnh review NGANG bên cạnh (4:3, cắt cận phần chữ review). Khung nền MỎNG, ảnh chiếm ~90% (sếp chê khung dày "bí", che ảnh). Che mặt: sticker Noel nhỏ chỉ vùng mắt–miệng, KHÔNG che cả đầu/bảng cầm tay. Code: `tai-nguyen/scripts/anh/bai_3anh_khach_review.py`. Font script dùng MTCORSVA (font VNI ra ô vuông).
- **(22/11) Bài nhiều khung ảnh feedback: KHÔNG dán thẳng vào khung AI** (góc vuông lòi ra khung bo tròn, viền bạc mất chỗ, khung lệch cỡ → sếp: "chưa khớp khung, nhìn rất xấu"). Luôn chạy `ghep_khung_xam_logo_bac.py … --khung-tron`: tự vẽ khung cùng cỡ, ảnh bo góc nằm gọn trong viền bạc đều 4 cạnh + bóng đổ. Soi ảnh phóng to vùng khung trước khi nộp.
- **(22/11) Ảnh khách đơn = mẫu "Merry Christmas" 9:16 sếp gửi** (`tai-nguyen/mau-thiet-ke/xam-trang/mau_sep_gui_merry_christmas_nau.jpg`): ảnh khách TRÀN NGANG khung, đầu có logo + "Merry Christmas" script + "THANK YOU FOR CHOOSING MERAH", cuối hộp viền "Christmas gifts up to 10,000 PESO this season / MESSAGE US TO BOOK YOUR VISIT" + "Makati City • +63 956 244 3206", quà Giáng sinh đè mép ảnh; có thêm ảnh khách thì 2 ảnh nhỏ nghiêng 2 bên, không có thì bỏ. ĐỔI TÔNG xám trắng: khung sẵn `xam-trang/khung_merry_christmas_916.jpg` (vùng xám #D0D0D0) → `ghep_khung_xam_logo_bac.py khung.jpg ra.jpg anh_khach.jpg --may 0.22` (sếp thích MÂY MỜ trắng ở mép trên/dưới ảnh khách cho hòa vào nền – 22/11). Khung sẵn khác: `khung_3_review_34.jpg` (3 ảnh 3:4), `khung_thank_you_1anh.jpg` (1 ảnh 2:3).
- **(22/11) Khách tự đăng review/feedback (như chị Ella, review Google + ảnh tại MERAH) → KHÔNG che mặt** (sếp: "không cần che mặt khách"). Chỉ che khi sếp dặn hoặc ảnh khách chưa đồng ý. Khung ảnh phải ĐÚNG TỈ LỆ ảnh thật (ảnh điện thoại 3:4) – khung cao hẹp làm xén mất chữ review, sếp chê "chưa khớp với ảnh tôi gửi"; không lặp ảnh để lấp khung.
- **(22/11) MÙA GIÁNG SINH MỌI BÀI CÓ ICON GIÁNG SINH:** ảnh/video/Reels page đều có decor Giáng sinh (ruy băng đỏ viền vàng, châu vàng, quà, cây thông, tuyết) ở góc/viền trên nền trắng xám. Cách nhanh đẹp: ChatGPT vẽ nền theo avatar + khung xám #D0D0D0 → `tai-nguyen/scripts/anh/ghep_khung_xam_logo_bac.py nen.png ra.jpg anh1 anh2 [anh3] [--che "i:x,y,r"]` (dán ảnh thật trái→phải, che mặt bằng sticker Noel, chèn logo MR bạc cắt từ avatar).
- **(20/11) TÔNG CHỦ ĐẠO XÁM – TRẮNG:** nền trắng/xám rất nhạt, logo MR xám bạc ánh kim, chữ xám than; vàng chỉ là gạch mảnh/điểm nhấn nhỏ; decor Giáng sinh (ruy băng đỏ, châu vàng) chỉ ở góc/viền, KHÔNG nền nâu/nâu đỏ nữa (thay luật 18/11 "nền Giáng sinh nâu đỏ"). Mẫu: avatar 12 page `tai-nguyen/thuong-hieu/avatar-fb-xam-trang.jpg`.
**Chọn ảnh đúng nội dung (07/11)**
1. Hậu trường / một ngày ở MERAH / sự kiện → ảnh thật spa, nhân viên, khách. Lợi ích / dịch vụ → ảnh thật khách, dịch vụ. Feedback → ảnh feedback thật (review, tin nhắn, trước–sau). Kiến thức da, mẹo → ảnh AI minh hoạ đúng nội dung. KHÔNG gán ảnh khách cầm quà cho bài kiến thức.

**Thiết kế (11/11)**
2. Ảnh page luôn là ảnh THIẾT KẾ như các bài đã đăng: logo MR, tiêu đề serif, khung, decor, pill – không đăng ảnh thô.
3. Bài ảnh chỉ 1, 3 hoặc 4 ảnh.
4. Ảnh đã có chữ sẵn → không đặt chữ đè lên; đặt ảnh thành thẻ, chữ ở ngoài.
5. Mùa Giáng sinh: đồng bộ mẫu XMAS GIFT 5.11 / LUCKY XMAS 6.11 (dây thông, tuyết, kim tuyến, thẻ đỏ/nâu viền vàng).

**Che mặt / quyền ảnh**
6. Che mặt khách bằng sticker (Giáng sinh: mặt ông già Noel); CẤM ô vuông mờ/pixel.
7. Ảnh trong thư mục ẢNH SEEDING đã được khách cho phép → dùng NGUYÊN, không che (12/11). Chỉ loại ảnh có kim tiêm hoặc số điện thoại.

**Công cụ (11/11)**
8. Tự edit bằng code trước (ghép khung, cắt, che, chỉnh màu, chữ, logo – vd `tai-nguyen/scripts/feedback_merah.py`). Higgsfield (MCP, `gpt_image_2_6`, ảnh thật + mẫu làm tham chiếu) chỉ khi khó: ảnh/nền/minh hoạ mới, vẽ lại vùng phức tạp, nâng nét. Credit ít – hỏi "code làm được không?" trước.

**Quảng cáo (chính sách Meta)**
9. Ảnh quảng cáo: không before/after vi phạm, không kim tiêm, không cảnh phẫu thuật/da trầy đỏ; không chữ "non-invasive/no needles"; kết quả phòng khám khác không gọi là "our client".

**Quy trình**
10. Chỉ giữ bản cuối: bản nháp/sửa xoá ngay, bản cũ vào Thùng rác Drive. Làm xong tự đẩy Drive chờ duyệt.

11. Ảnh ghép nhiều ảnh khách: ChatGPT/AI hay vẽ lại các ảnh nhỏ giống hệt ảnh chính → sếp thấy "dùng chung 1 ảnh". Ảnh nhỏ/polaroid phải DÁN ẢNH THẬT bằng code (mỗi khung 1 ảnh khác nhau, cắt cận khác nhau), AI chỉ làm nền/khung (18/11, 20261118-1100).
12. Sếp muốn "khác biệt 1 chút" mà giữ tông: đổi BỐ CỤC (khung vòm, polaroid, thẻ quà treo…), giữ bảng màu kem–đỏ–vàng và chữ serif (18/11, 20261118-1100).

13. Ảnh khách Giáng sinh kiểu "basic" sếp chọn: nền = ảnh khách cười tươi tràn khung, đầu ảnh kem có logo MR + 'Merry Christmas' (Brush Script đỏ) + lời cảm ơn, cành thông 2 góc, băng rôn đỏ viền vàng 'CHRISTMAS PRIZES UP TO 10,000 PESO', icon quà, 2 ảnh nhỏ thật bo góc viền trắng; mẫu code `tai-nguyen/scripts/anh/xmas_basic_khach.py`. Sếp chốt tiếp: ảnh DỌC 9:16 (1080x1920), KHÔNG nền kem – ảnh khách tràn toàn khung, chữ trắng/đỏ có bóng đặt thẳng lên ảnh → `xmas_basic_khach_9x16.py` (cần anh1-3.jpg + bản v4 làm nguồn cành thông) (18/11, 20261118-1100).

14. Bản code thuần (chữ + hình vẽ tay) sếp chê "xấu, không chuyên nghiệp". Cách sếp chịu: ChatGPT (máy trực) vẽ poster cao cấp với ảnh khách làm nền + dặn để TRỐNG khung ảnh nhỏ màu xám phẳng #D0D0D0, rồi code dò vùng xám và dán ảnh thật vào (`tai-nguyen/scripts/anh/dan_anh_vao_khung_xam.py`). Hướng sang: nền NÂU ĐỎ (không đỏ tươi – tông MERAH là nâu vàng chủ đạo; đỏ thì chuyển hue bằng `doi_do_sang_nau.py`) + bokeh, chữ script vàng, dải lụa đỏ viền vàng, hộp quà thật (18/11, 20261118-1100 v7).

15. Khách KHÔNG trúng thưởng thì KHÔNG làm giải thưởng/₱10,000 to (băng rôn, số lớn) – chỉ 1 dòng chữ nhỏ 'Christmas gifts up to 10,000 PESO this season'. Giải thưởng to chỉ cho ảnh khách trúng thật (18/11, 20261118-1100 v9).
- Ảnh page có thiết kế → làm HẲN bằng AI (Higgsfield), ảnh thật làm đầu vào; KHÔNG tự cắt người/tách nền + dựng PIL ("claude làm quá xấu"); máy không có Higgsfield thì nhả cho đám mây, không làm bản code thay (25/11, 20261125-1700)
- **(25/11 v6, 20261125-1700) "Giữ nguyên ảnh gốc, chỉ thay background" + "xem lại file gốc mà làm":** đọc NOTE.txt tư liệu TRƯỚC (ảnh khách "không AI đẹp da, không làm mịn"; review "giữ nguyên"). AI (ChatGPT/Higgsfield) CHỈ làm nền + chữ trang trí; người, bảng, tay, điện thoại PHẢI là pixel gốc → AI vẽ cả ảnh rồi đặt lại người gốc đúng chỗ người AI (khớp mẫu ≥0.85, mặt nạ GrabCut có soi, xoá mảng tường/sofa sót). Quy trình + script: `tai-nguyen/scripts/anh/thay_nen_giu_goc/HUONG-DAN.md`. Higgsfield hết credit → làm NGAY bằng ChatGPT Chrome máy trực, không treo "chờ đám mây"; Chrome chặn tải nhiều file → tự bật Cho phép.
- **(25/11 v7, 20261125-1700) Bố cục bài 3 ảnh:** ảnh 1 DỌC 3:4 = ảnh người (đăng đầu), ảnh 2–3 NGANG 4:3 = feedback → FB xếp 1 dọc trái + 2 ngang phải, khớp đẹp. ẢNH NGƯỜI: KHÔNG tách/thay nền gốc – giữ nguyên cả tường phòng, chỉ THÊM chữ + trang trí (ảnh sát mép thì cho AI MỞ RỘNG khung lên trên, nối tiếp tường gốc, đặt băng rôn ở phần mở rộng). Sau đó trả pixel gốc cho người/tim/bảng; KHÔNG dán cả khối chữ nhật tường gốc (lệch tông → lộ khung), tường lấy bản AI đã nối tiếp. Viền tim đôi → dán tim mới to hơn đè lên. Ảnh feedback điện thoại thì thay nền Noel được. Sếp viết 'haloowen' trong mùa Noel = hiểu là Giáng sinh, ghi rõ khi báo.
- **(25/11 v8) Che mặt khách mùa Noel:** Sếp chê TRÁI TIM HỒNG che mặt "xấu quá" → chọn sticker NGƯỜI TUYẾT trắng-bạc đội mũ len, khăn đỏ (ChatGPT, file `tai-nguyen/scripts/anh/sticker_nguoi_tuyet.png`, đã lấp kín khe – che kín từ trán tới cằm). Mùa Noel mặc định dùng sticker này; muốn đổi thì làm 2–3 mẫu cho Sếp chọn. Tách nền xanh sticker: tính bằng int, tránh tràn uint8 (lỗi ra màu tím).

## C. Sau mỗi lần sếp yêu cầu sửa ảnh – BẮT BUỘC
Thêm 1 dòng vào mục B (nhóm phù hợp) dạng: `<luật ngắn> (<ngày>, <mã bài>)`. Luật cũ sai thì sửa lại, không để 2 dòng mâu thuẫn. Commit + push.

- **27/11 – bài nhiều ảnh phải ĐỒNG BỘ MÀU:** ảnh chụp từ máy khác (tối, ám xám) đặt cạnh ảnh sáng ấm thì sếp chê "lệch màu xấu". Trước khi ghép bài: so màu cả bộ; ảnh lệch thì chuyển màu LAB (mean/std) theo trung bình các ảnh còn lại, độ mạnh ~0.85, rồi mới dán sticker/logo. Che mặt nhiều người: `anh_page_don_gian.py --che "x,y,w;x,y,w"`.

- **27/11 18:05 – ĐỔI ICON CHE MẶT:** sếp chọn **trái tim đỏ đội mũ Noel** (`anh/sticker_tim_mu_noel.png`, vẽ bằng `anh/tao_sticker_tim_noel.py`) thay người tuyết cho mọi ảnh/video che mặt mùa Giáng sinh. Ảnh: `anh_page_don_gian.py --sticker sticker_tim_mu_noel.png --che "x,y,w;..."`; video: `video/che_mat_nguoi_tuyet/3_dan_sticker.py`. (Trái tim TRƠN không mũ 25/11 bị chê xấu – phải có mũ Noel, viền trắng sticker.)
