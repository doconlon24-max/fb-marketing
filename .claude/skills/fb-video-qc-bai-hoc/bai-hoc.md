# Nhật ký bài học sửa video QC (mới nhất ở cuối)

### 11/11 – QC-20261110-VD1..VD4 (v3–v7)
- **Sếp góp ý:** video giật/lag; còn chữ Trung đầu video; thiếu logo; khung nền chữ quá to; không quay chậm; bỏ "Sample result".
- **Luật rút ra:** mượt 1x, bỏ chữ ngoại mọi khung, luôn có logo, khung chữ vừa đủ, không "Sample result" (B3, B6, B7, B16).

### 13–14/11 – QC-20261113, QC-20261114 v1 (spy_merah)
- **Sếp góp ý:** "quá xấu / cực kỳ xấu", chỉ PC07 là đẹp.
- **Luật rút ra:** chỉ PC07 HyperFrames (B1).

### 15/11 01:25 – QC-20261114-VD2 v3, v4
- **Sếp góp ý:** chữ + nền đáy quá lớn, chỉ 15%; giây đầu lỗi; cảnh cuối BEFORE/AFTER không có BEFORE.
- **Luật rút ra:** dải đáy ≤15%; hook sạch; so sánh phải đủ BEFORE + AFTER (B2, B14, B15).

### 15/11 01:22–08:19 – QC-20261114-VD3 v2→v4
- **Sếp góp ý:** chỉ 3 vấn đề (má hóp, rãnh cười sâu, mặt thiếu cân đối); clone toàn bộ video gốc, chỉ dừng hình khi nói vấn đề; ảnh khách xấu bị đặt nhầm vào chỗ SAU.
- **Luật rút ra:** chỉ ghi vấn đề thật; clone toàn bộ + dừng hình; xác định đúng TRƯỚC/SAU (B10, B11, B12, B13).

### 15/11 01:46–02:02 – QC-20261114-VD4 v4, v5
- **Sếp góp ý:** đoạn đẹp có video thì dùng video, không ảnh cắt; thêm đoạn cuối khách quay mặt trái→phải vào phần kết quả.
- **Luật rút ra:** B4, B8.

### 15/11 01:20 – QC-20261114-VD5 v3
- **Sếp góp ý:** voice mở đầu "đã đẹp rồi, nhưng còn đẹp hơn" → cảnh đẹp → cảnh xấu + vấn đề → 3D collagen → so sánh.
- **Luật rút ra:** làm đúng thứ tự kịch bản sếp đặt (B18).

### 15/11 01:15–10:55 – QC-20261114-VD7 v3→v5
- **Sếp góp ý:** chỉ rãnh cười sâu + mặt to, bỏ eyebag; after bị nhảy ảnh, giật; tư liệu nhiều chuyển động sao cứ lặp 1 ảnh cắt; phần "Hello glow" phải tìm đoạn mặt ở giữa khung, luôn cân đối.
- **Luật rút ra:** B5, B6, B9, B12.

### 15/11 01:16–08:18 – QC-20261114-VD8 v2, v3
- **Sếp góp ý:** đẩy VIDEO khách xấu lên đầu (không phải ảnh); khách không bị eyebag.
- **Luật rút ra:** B4, B12.

### 15/11 11:40 – QC-20261114-VD7 v6 (máy PC TRỰC)
- **Sếp góp ý:** phần "Hello, new glow" và phía sau – tìm đoạn đẹp mặt ở giữa khung, luôn cân đối mặt ở giữa.
- **Lỗi gốc:** tư liệu SPY quay mặt lệch trái (cx≈450/1080) + tay chuyên viên chiếm mép trái; v5 dùng nguyên khung.
- **Luật rút ra:** B9 – mọi cảnh quay phải căn mặt giữa khung bằng can_giua_mat.py; dò mặt YuNet hay nhảy giữa 2 khung → không làm mượt trung bình thô (gây giật từng khung), phải cố định trục dọc + lọc trung vị trục ngang; kiểm tra lại bằng kiem_tra_muot.
- **Đã sửa:** reframe v_glow / v_talk / v_hook (zoom 1,3–1,45) và s_aft.png; giữ s_bef.png; render PC07, MƯỢT, ghi đè cùng link.

### 16/11 00:30 – QC-20261115-VD3 v2 (máy PC TRỰC)
- **Sếp góp ý:** chuyển động chưa mượt; đoạn xấu lúc đầu phải cho VIDEO xấu chạy, đừng dùng ảnh – chỉ dùng ảnh lúc nói vấn đề khách gặp; sau đó làm 3D chuyển sang đẹp + so sánh, rồi cho chạy video đoạn sau khi đẹp.
- **Lỗi gốc:** v1 đặt hook + khoanh vấn đề trên 1 ảnh tĩnh BEFORE suốt 0–8s; đoạn sau dùng nhiều chớp/quét sáng + ảnh tĩnh, video đẹp chỉ chạy rời rạc → cảm giác đứng, không mượt. Thư mục làm việc v1 không lưu Drive → phải dựng lại từ đầu.
- **Luật rút ra:** B4 (mở rộng) – đầu video = video khách xấu chạy 1x, dừng hình đúng khung cuối của video đó để khoanh vấn đề; ảnh tĩnh chỉ ở vấn đề + so sánh; kết thúc phần kết quả bằng video đẹp chạy. B19 – luôn lưu thư mục làm việc lên Drive.
- **Đã sửa:** builder mới `build_pc07_xau_chay.py`: hook video xấu 5,3–6,85s gốc (đoạn 4,05–5,15 gần như đứng yên, nhìn như ảnh → bỏ) → dừng hình khung 6,8s khoanh cùng lúc 3 vấn đề (eye bags, deep smile lines, sagging jawline) → 3D collagen 30 phút → lật 3D BEFORE→AFTER → trượt so sánh BEFORE|AFTER → video sau khi đẹp 7,6–8,75 + 10,3–11,15 + 13,0–13,85s gốc chạy 1x (bỏ đoạn zoom sát mặt 13,9–14,5s – cận quá xấu) → khách thật → ưu đãi until Dec 24 → CTA. Xoá chữ "Escribe YO QUIERO" bằng inpaint mặt nạ chữ sáng từng khung (không crop mất đầu). Dải đáy 290px (≤15%). Voice Mely mới 7 đoạn đúng thứ tự cảnh.
- **Kiểm tra:** kiem_tra_muot không GIẬT; báo NHẢY ở 3 chỗ có chủ đích/không tránh được (chữ hook hiện + tay chuyên viên 0s, lật 3D 11,9s, 3 shot after gốc ngắn 16,2s) – đã soi khung, ghi rõ ở cột K. Lưu ý: chọn đoạn "video chạy" phải soi có CHUYỂN ĐỘNG thật (kiem_tra báo "đứng yên" thì đoạn đó nhìn như ảnh tĩnh → bỏ).

### 23/11 14:50 – QC-20261123-VD1 v1 (máy PC TRỰC, dựng mới theo ghi chú sếp ở SPY-ADS)
- **Sếp ghi chú:** đồ hoạ giữ như cũ, nội dung khác đi để test (khách đã nhàm): nhiều chuyển động khách hơn, phần 3D chỉ chèn NỬA màn hình, khai thác tối đa phần before.
- **Cách làm:** builder mới `PC07-hyperframes/build_pc07_nua3d.py`: 2 đoạn video xấu chạy liền (ở nhà + studio) → dừng hình khoanh vấn đề → video morph trước→sau CHẠY phía trên, thẻ 3D cơ chế lật lên ở nửa dưới (y 1010–1870) → so sánh 2 thẻ ảnh BEFORE|AFTER căn cùng cỡ mặt (crop riêng từ gốc theo khoảng cách 2 mắt) → video sau khi đẹp chạy. Biển chữ đối thủ trên tường → crop 1,3x + dải đầu tối (không làm mờ).
- **Lưu ý kỹ thuật:** nhãn trên cùng đặt trên video có mặt khách ở cao sẽ đè mắt → bỏ nhãn đó; zoom dừng hình phải ≥1%/giây (1.0→1.08 cho ~5,6s).
- Chờ sếp chấm để biết hướng "nửa 3D" có thắng không (theo số liệu ads).

### 23/11 14:58 – QC-20261123-VD2 v1 (máy PC TRỰC, làn dung2 – dựng mới, chưa có góp ý)
- **Ghi chú sếp ở SPY-ADS H:** giữ đồ hoạ cũ, nội dung khác đi: nhiều chuyển động khách hơn, 3D chỉ chèn ở 1 nửa màn hình, khai thác tối đa phần before.
- **Cách làm:** builder `build_nua3d.py` (sửa từ build_pc07_xau_chay, lưu ở Drive `THƯ MỤC LÀM VIỆC QC/QC-20261123-VD2/code`): hook = video xấu chạy dài (3,5s) → dừng hình khoanh → cảnh cơ chế chia đôi: nửa trên VIDEO xấu chạy tiếp, nửa dưới thẻ 3D collagen (nghiêng rotateX) → so sánh bằng trượt BEFORE|AFTER (bỏ lật 3D toàn màn hình) → video after chạy dài 6,5s. Watermark bác sĩ chữ trên nền tối/áo trắng: inpaint mặt nạ chữ (lệch so với trung vị) là sạch.

### 23/11 15:40 – QC-20261123-VD3 v1 (máy PC TRỰC, làn dung1, IG-DMYChdbMhQK)
- **Cách làm:** cùng ghi chú sếp như VD1/VD2 → dùng lại build_nua3d (bản VD2: nửa trên video before chạy, nửa dưới 3D). Vấn đề thật: má phẳng, cằm ngắn, đường hàm mờ (facial balancing).
- **Lưu ý kỹ thuật:** chữ/mũi tên vẽ tay trên mặt (màu hồng) gỡ bằng mặt nạ màu HSV + inpaint được sạch; chữ to trên áo inpaint để lại vệt → phóng khung after 1,45 (can_giua_mat `1.45 0.40 1.45`) để vệt nằm dưới dải đáy. Nguồn có crossfade 3,8–4,2s → bỏ khỏi cả before lẫn after. can_giua_mat 1080x1920 chạy >10 phút → chạy nền, timeout dài.

### 23/11 15:50 – QC-20261123-VD4 v1 (máy PC TRỰC, làn dung2 – dựng mới, chưa có góp ý)
- **Ghi chú sếp ở SPY-ADS H:** giữ đồ hoạ cũ, nội dung khác đi: nhiều chuyển động khách hơn, 3D nửa màn hình, khai thác tối đa before.
- **Cách làm:** build_nua3d.py (như VD2), hook = video xấu 0–4,6s (bỏ cú lia mờ 2,33–2,63s gốc, thay rack-focus blur-cut), dừng hình khoanh 3 vấn đề theo lời gốc, nửa trên video xấu chạy tiếp. Lưu Drive `THƯ MỤC LÀM VIỆC QC/QC-20261123-VD4/code`.
- **Lưu ý kỹ thuật:** phụ đề gốc nằm giữa ngực (không crop được) → inpaint/nội suy để lại vệt mờ dễ thấy; cách sạch nhất = lấy vùng đó từ **khung không phụ đề gần nhất cùng cảnh** (khoảng nghỉ giữa các từ), căn bằng `cv2.phaseCorrelate`, sai lệch viền >9 thì mới nội suy (`go_chu.py`). Soi khung ĐẦU/CUỐI tư liệu: gốc có khung đen cuối + zoom sát mũi → bỏ trước khi lấy ảnh dừng cuối.

### 23/11 16:00 – QC-20261123-VD5 v1 (máy PC TRỰC, làn dung1, IG-Df8CzQUs86_)
- **Cách làm:** cùng ghi chú sếp (nhiều chuyển động khách, 3D nửa màn hình, khai thác before) → build_nua3d: hook video before chạy 4,45s (khách quay mặt/biểu cảm) → dừng hình khoanh rãnh cười, nếp nhăn, chảy xệ hàm → nửa trên cảnh 3D = video before nghiêng mặt 5s → trượt so sánh → after 7,5s căn mặt giữa. Nguồn 720p sạch chữ, chỉ đoạn so sánh cuối có logo đối thủ → bỏ hẳn đoạn đó.
- **Lưu ý kỹ thuật:** nguồn có khung chớp sáng (flash) giữa các đoạn → dò bằng độ sáng trung bình >200 / chênh khung lớn, chỉ cắt trong đoạn sạch. Mặt lệch phải trong đoạn before → crop dịch tâm cố định (zoom 1,22, tâm x≈625) để mặt ra giữa mà không cần can_giua_mat. kiem_tra_muot báo NHẢY khi khách quay đầu nhanh trong 1 shot liền → soi khung xác nhận rồi ghi cột K. Thư mục làm việc tải từ Drive của video trước có cả `hf/assets` cũ (v_aft, s_aft, vo*.mp3) → xoá trước khi dựng. Thành phẩm QC nằm ở `merah:THÀNH PHẨM QUẢNG CÁO/<ngày>` (gốc remote), KHÔNG phải `merah:MERAH/THÀNH PHẨM QUẢNG CÁO`.

### 23/11 16:15 – IG-DdkXk6Fvg8o (máy PC TRỰC, làn dung2 – dựng xong, CHƯA up: Drive hết dung lượng)
- **Cách làm:** build_nua3d (như VD4). Tư liệu sạch, nhiều shot gốc ~1s. Vấn đề thật: rãnh cười sâu, trũng dưới mắt, môi mỏng.
- **Lưu ý kỹ thuật:** nửa trên cảnh 3D chắp 4 góc quay ngắn → kiem_tra báo NHẢY → dùng 1 góc chính diện chạy tới–lùi 1x. Phần after nhiều shot gốc ~1s → chèn 2 khung chớp sáng giữa các shot (đúng kiểu chuyển cảnh gốc) → MƯỢT. Vòng khoanh trên ảnh dừng có zoom: bù toạ độ theo hệ số zoom giữa cảnh (~1,04) cho khỏi lệch.
- **Drive 23/11 16:16:** còn 15 MB (thùng rác 527 MB, Other 7,2 GB) → upload 403 storageQuotaExceeded; cần sếp dọn dung lượng.

### 23/11 19:40 – QC-20261123-VD6 v1 (máy PC TRỰC, làn dung1, IG-DdkXk6Fvg8o – nộp bản 16:15)
- **Cách làm:** Drive đã có dung lượng → không dựng lại, soát mục B trên final.mp4 có sẵn (MƯỢT, đủ BEFORE/AFTER, xám–trắng) rồi up `THÀNH PHẨM QUẢNG CÁO/23-11-2026/2026-11-23_VD6.mp4`.
- **Lưu ý:** caption.txt do builder sinh còn dòng "Sample result · Results may vary" (vi phạm B16) → luôn soát caption trước khi ghi cột M. Upload rclone 24 MB có thể >10 phút → chạy nền.

### 23/11 20:00 – QC-20261123-VD3 v2 (máy PC TRỰC, làn dung2, IG-DMYChdbMhQK)
- **Sếp góp ý (cột J):** "nhiều đoạn bị che mờ quá, thay vì che mờ nhìn ảo ảo vậy thì sao không che bằng text có tag nền, và các khuyết điểm như video gốc".
- **Lỗi gốc:** v1 inpaint mũi tên hồng trên MẶT + chữ to trên ÁO + biển neon → vệt mờ loang trên da/áo, nhìn giả; lại phóng khung 1,45 để giấu vệt; vòng khoanh tự vẽ thay cho mũi tên gốc.
- **Luật rút ra:** chữ/logo đối thủ che bằng thẻ chữ nền xám-trắng MERAH đúng vị trí (không inpaint vùng lớn); mũi tên/nét chỉ khuyết điểm của gốc thì giữ, gắn tag tên vấn đề cạnh mũi tên (→ luật B16b).
- **Đã sửa:** `code/tag_nen.py` (vẽ tag PIL lên khung nguồn trước khi căn mặt) + builder `build_nua3d.py` thêm `tcard()` (thẻ tiêu đề nền trắng đặt trùng chữ gốc ở hook / dừng hình / so sánh), defs có `"xy"` = tag đặt cạnh mũi tên, `"o": []` = không vòng khoanh; cảnh so sánh có bảng đáy nền trắng 240px che phần tag ngực của ảnh AFTER. Hook dùng nguyên khung (bỏ zoom 1,3), 0–3,73s để mũi tên hiện dần như gốc. kiem_tra: NHẢY 19,2s = chuyển so sánh→after có chủ đích (như v1).

### 23/11 19:45 – QC-20261123-VD1 v2 (máy PC TRỰC, làn dung1)
- **Sếp góp ý:** "phần after mặt bị đẩy lên cao quá, tôi muốn cho mặt nằm ở giữa chính giữa video".
- **Lỗi gốc:** v1 cắt v_aft bằng 1 khung cố định crop 1,3x lấy từ y=340 (để bỏ biển chữ "TOP" trên tường) → mặt khách lên ~15–30% chiều cao, mắt nằm ngay dưới tiêu đề "Christmas-ready", nửa dưới khung toàn ngực/tóc. Né chữ nền bằng cách đẩy khung xuống là sai ưu tiên.
- **Luật rút ra:** B9 mở rộng – phần after (và mọi cảnh quay khách) phải có **tâm mặt ≈ giữa khung theo CẢ chiều dọc (~50%, ±5%)**, không chỉ chiều ngang; đo bằng YuNet trên bản cắt trước khi render. Nguồn mặt ở cao → tăng zoom (≈1,5x) để có khoảng trên đầu, căn theo TỪNG shot (dò điểm cắt bằng chênh khung) bằng crop cố định mỗi shot. Chữ nền còn sót ở mép trên thì để dải đầu tối + tiêu đề che, không hy sinh vị trí mặt.
- **Đã sửa:** v_aft làm lại từ goc 12,80–17,467s, 4 shot (cắt ở 13,25 / 13,717 / 14,65s), crop 697x1239 (zoom 1,55) x = 105/277/310/197, y = 0/0/0/10 → mặt ở giữa khung; s_aft_end.png lấy lại khung cuối; giữ nguyên thời lượng 140 khung nên index.html không đổi. Caption bỏ dòng "Sample result" (B16).
