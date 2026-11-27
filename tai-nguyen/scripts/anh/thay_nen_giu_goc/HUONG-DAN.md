# Thay nền, GIỮ NGUYÊN ảnh gốc (sếp chốt 25/11/2026)
Dùng khi sếp nói "giữ nguyên ảnh gốc, chỉ thay background" (ảnh khách, ảnh review điện thoại).
1. ChatGPT (Chrome máy trực, hoặc Higgsfield nếu còn credit): đính ảnh gốc (đã che mặt) + mẫu; prompt "PHOTO EDIT… keep person 100% unchanged, ONLY replace background, portrait 3:4, zoom out, original content lower ~75%, title…, plain strip top center for logo". Tải về.
2. `python 1_canh_khop.py ai.png goc.jpg x0,y0,x1,y1 k` – vùng mẫu = phần người/điện thoại; khớp ≥0.85 mới dùng (ra k_M.npy).
3. Mặt nạ người/điện thoại: GrabCut có đánh dấu (xem lệnh mẫu trong bài học merah-anh-bai-hoc 25/11 v6), SOI ảnh phủ xanh, xoá mảng tường/sofa sót.
3b. Lệch (khớp <0.8, lộ viền đôi) → `python 1b_canh_theo_vien.py ai.png goc.jpg x0,y0,x1,y1 k` (khớp theo đường viền).
4. `python 2_ghep_nguoi_goc.py ai.png goc.jpg mask.png k_M.npy ra.png` – đặt pixel gốc đúng chỗ người AI vẽ (viền hoà vào người AI, không lộ kiểu cắt dán).
5. `python 3_logo_bac.py ra.png anh.jpg - <cao_logo> <y> [cx]` – logo MR bạc thật (tham số 3 "x,y,w" để dán tim che mặt nếu cần).
6. ẢNH NGƯỜI (sếp 25/11): KHÔNG thay nền – AI chỉ thêm chữ/trang trí + mở rộng khung; bước 4 dùng mặt nạ người để trả pixel gốc, giữ tường bản AI nối tiếp.
