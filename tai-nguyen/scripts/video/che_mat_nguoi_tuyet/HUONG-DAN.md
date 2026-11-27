# Che mặt người tuyết trong video (27/11/2026, video sảnh 848x464)
1. `1_do_mat.py <thư mục>` – YuNet x3 mọi khung + chuyển động camera (optical flow) → raw.pkl (+ bản nháp).
2. `2_bam_theo_camera.py` – chỉ lấy điểm ≥0.42, ghép vết theo toạ độ thế giới (bù lia máy), bỏ vết <10 khung / nằm thấp (bàn, túi) → mat_video.json.
3. Người hay bị sót (nhân viên đứng quầy, mặt nghiêng): đọc toạ độ bằng `4_kiem_luoi.py` (lưới 50px), ghi mốc mỗi 20 khung → them.json (bám thêm điểm dò gần ≤22px).
4. `3_dan_sticker.py <thư mục> them` – dán sticker_nguoi_tuyet.png (rộng 1.9× mặt), xuất che.mp4. LUÔN xem tờ ảnh mỗi 20–30 khung trước khi dùng.
5. Video ngang → dọc: `5_lop_phu_9x16.py` (logo bạc, icon Noel, tiêu đề xám) + ffmpeg nền = chính video phóng to boxblur + phủ trắng 62%, video ở y=664, nhạc Mixkit -14 LUFS.
Ảnh: `anh/anh_page_don_gian.py --che "x,y,w;x,y,w..."` (nhiều mặt), toạ độ từ YuNet ảnh phóng 2x.
