# BÁO CÁO MKT HẰNG NGÀY → Sheet + Telegram (sếp chốt 28/11/2026)

Lịch: **03:00 sáng mỗi ngày** (máy trực, Chrome 4f6b6d4a luôn bật). Báo cáo của **ngày hôm qua (giờ VN)** = D.
VD 03:00 ngày 29/11 → làm báo cáo ngày 28/11. Script: `tai-nguyen/scripts/bao_cao_mkt.py`.

- Sheet: "MERAH - REPORT MARKETING" `{{ID_DRIVE}}` – CHỈ NHÂN VIÊN XEM, KHÔNG chia sẻ ra ngoài, chỉ thao tác qua Chrome máy trực.
  Tab ngày tên `d/m` (vd `28/11`, `1/12`), mẫu = tab "MẪU THEO NGÀY" (gid 0).
  Ô điền: Budget/Mess – HẢI I/J, HUYỀN N/O, THÁI S/T, HOÀNG X/Y; hàng Maxfill 4 FULLFACE,5 CHIN,6 CHEEK,7 EYES,8 LIP,9 JAWLINE,10 TEMPLE;
  Ultra Lift 15 FULLFACE,16 CROWFEET,17 FOREHEAD,18 JAW; Stemcell 23 FULLBODY. Đơn: HẢI K, HUYỀN P, THÁI U, HOÀNG Z (máy điền từ Pancake – sếp dạy 28/11).
- Telegram: bot @merah_baocao_mkt_bot → nhóm "MR - Team MKT", chủ đề "Báo cáo" (mã ở `C:\MERAH\.bao-mat\telegram*.json/txt`, không in ra).
- Nguồn số: **Báo cáo BM MERAH ADS - TKQC gộp mọi tài khoản, NGÀY CỤ THỂ** (không dùng preset "Hôm qua": preset tính theo múi giờ BM → lệch;
  chọn ngày cụ thể thì ra đúng giờ từng tài khoản = số MKT điền tay, đối chiếu 27/11 khớp MR 1 / MR 3).

## Các bước (D = hôm qua, dạng YYYY-MM-DD; D1 = D+1)
1. Nạp công cụ Chrome 1 lần (ToolSearch select: list_connected_browsers, select_browser, tabs_context_mcp, navigate, computer, find, javascript_tool, browser_batch, tabs_close_mcp).
   `select_browser` {{ID_KET_NOI}}, `tabs_context_mcp {createIfEmpty:true}`.
2. **Lấy số**: navigate
   `https://adsmanager.facebook.com/adsmanager/reporting/business_view?act={{ID_FACEBOOK}}&business_id={{ID_FACEBOOK}}&global_scope_id={{ID_FACEBOOK}}&filter_set=had_delivery-STRING%1EEQUAL%1E%221%22&metrics=spend%2Cactions%3Aonsite_conversion.messaging_conversation_started_7d%2Cactions%3Aonsite_conversion.purchase&breakdowns=account_name%2Ccampaign_name%2Cadset_name%2Cad_name&time_range=<D>_<D1>&target_currency=VND`
   chờ 10s → `find` nút "Xuất" → bấm → chọn "CSV (.csv)" → bấm Xuất. Tệp về `%USERPROFILE%\Downloads\Báo-cáo-chưa-đặt-tên-Tháng-<M>-<DD>-<YYYY>.csv` (kiểm đúng ngày trong tên + hàng tổng có ngày D).
2b. **Đơn (Pancake)**: page ads thị trường MAKATI lấy từ sheet "MERAH - PAGE LIST" `{{ID_DRIVE}}` (cột Thị trường = MAKATI; Cagayan de Oro KHÔNG tính).
   Mở `https://pancake.vn/dashboard` → "Gộp trang" → tab "Mặc định": chỉ tick các page MAKATI (bỏ Cagayan de Oro) → "Vào chế độ gộp trang" → menu trên "Thống kê" → trái "Thẻ hội thoại"
   → ô "Tìm kiếm thẻ hội thoại" gõ `MKT` → bảng 7 ngày gần nhất. Đọc bằng JS (lấy đúng cột ngày D):
   `['Jay MKT','Sienna MKT','Sunny MKT','James MKT'].map(n=>{const es=[...document.querySelectorAll('*')].filter(x=>x.children.length===0&&(x.innerText||'').trim()===n);let r=es[es.length-1];while(r&&r.children.length!==10)r=r.parentElement;return n+': '+(r?[...r.children].map(c=>c.innerText.trim()||'0').join(','):'?')}).join('
')`
   (hàng tiêu đề: Thẻ, 7 ngày dd/mm, Tổng). Thẻ: Jay MKT = HOÀNG, Sienna MKT = HUYỀN, Sunny MKT = THÁI, James MKT = HẢI.
3. **Tab ngày**: mở sheet (`.../edit?gid=0`), lấy danh sách tab bằng JS:
   `const h=await (await fetch('/spreadsheets/d/<ID>/htmlview')).text(); [...h.matchAll(/\{name: "([^"]+)", pageUrl: "[^"]*gid=(\d+)/g)].map(x=>x[1]+'='+x[2])`
   Thiếu tab `d/m` của D hoặc của hôm nay → tạo: chuột phải tab "MẪU THEO NGÀY" → "Sao chép" (Duplicate) → chuột phải tab "Bản sao của MẪU THEO NGÀY" → Đổi tên → gõ `d/m` → Enter. (Mỗi ngày tạo sẵn tab cho ngày hôm sau – sếp dặn.)
4. **Xếp số**: JS lấy giá trị hiện tại `await (await fetch('/spreadsheets/d/<ID>/export?format=csv&gid=<gidD>&range=I4:Z23')).text()` → ghi ra tệp tạm (scratchpad) →
   `python tai-nguyen/scripts/bao_cao_mkt.py xep "<csv BM>" --hien-tai <tệp tạm> --don "Jay MKT=<n>,Sienna MKT=<n>,Sunny MKT=<n>,James MKT=<n>"` → JSON: `o` (ô cần ghi, "" = xoá), `tong`, `la` (TK lạ), `td` (tuyển dụng bỏ ra), `ghi_chu`.
   Kiểm: tổng `tong` 4 MKT + `td` + `la` = `tong_file`.
5. **Ghi ô** (1 browser_batch): mỗi ô `ctrl+j` → gõ địa chỉ → Return → gõ số → Return (ô Mess ngay cạnh Budget: sau Budget bấm phím `Tab` rồi gõ Mess – KHÔNG gõ ký tự tab trong chữ). Ô "" → `Delete`.
   Đọc lại range I4:Z23 để chắc đã đúng.
6. **Ảnh**: navigate thẳng (không dùng fetch+download – Chrome chặn tải nhiều tệp)
   `https://docs.google.com/spreadsheets/d/<ID>/export?format=pdf&gid=<gidD>&range=A1:AA25&size=A4&portrait=false&fitw=true&gridlines=false&printtitle=false&sheetnames=false&pagenum=UNDEFINED&top_margin=0.1&bottom_margin=0.1&left_margin=0.1&right_margin=0.1&horizontal_alignment=CENTER`
   → tệp `Downloads\MERAH - REPORT MARKETING - <d_m>.pdf` → `python bao_cao_mkt.py anh "<pdf>" C:\MERAH\bao-cao-mkt\MKT_BAO_CAO_<dd-mm>.png`
   → SAU khi chạy `dong-bo` (bước 7b, để BC-MKT có số ngày D): `python bao_cao_mkt.py chu-thich <D> C:\MERAHao-cao-mkt\cap_<dd-mm>.txt`
   → `python bao_cao_mkt.py gui <png> "@C:\MERAHao-cao-mkt\cap_<dd-mm>.txt"` (MẪU SẾP DUYỆT 28/11: ảnh bảng sheet + chữ HTML: tổng ngày so hôm trước, từng MKT 1 dòng, từng dịch vụ, Điểm nhanh, dẫn sang app).
7. **TK lạ** (`la` có tiền) → `python bao_cao_mkt.py bao-app "TK lạ tiêu tiền ngày <d/m>: <tên> <số>đ – không có tên MKT, chưa tính vào báo cáo"` (sếp dặn: phải báo ngay).
   Lỗi bất kỳ (FB bắt đăng nhập, không xuất được…) → `bao-app "Báo cáo MKT <d/m> lỗi: <lý do>"`, KHÔNG gửi ảnh sai lên nhóm.
7b. **ĐỒNG BỘ LÊN APP** (mục "Báo cáo tự động" – app QUẢN TRỊ MERAH đọc tab BC-MKT / BC-MKT-NGAY / PAGE-LIST của sheet hệ thống):
   - Sau khi ghi ô xong: JS lấy lại range I4:Z23 của tab D → tệp tạm → `python bao_cao_mkt.py dong-bo <D> <tệp tạm> --tt MAKATI --nguon "Máy lấy"`.
   - Gửi Telegram xong: `python bao_cao_mkt.py tele <D> "Đã gửi" --tt MAKATI` (lỗi gửi → `tele <D> "Lỗi" --ghi-chu "<lý do>"`); TK lạ → thêm `--ghi-chu "TK lạ: …"`.
   - PAGE LIST: mở sheet `{{ID_DRIVE}}`, JS `await (await fetch('/spreadsheets/d/{{ID_DRIVE}}/export?format=csv&gid=0&range=B3:F300')).text()`
     → tệp tạm → `python bao_cao_mkt.py page-list <tệp>` (app tự chia thị trường theo cột Thị trường; thị trường mới tự hiện).
8. Xoá tệp CSV/PDF vừa tải trong Downloads + tệp tạm; giữ PNG trong `C:\MERAH\bao-cao-mkt` 7 ngày (xoá PNG cũ hơn). Đóng tab Chrome đã mở.

## Luật chia ĐƠN (sếp dạy 28/11)
- Tổng đơn mỗi MKT = số hội thoại gắn thẻ MKT ngày D trên Pancake (gộp page MAKATI).
- Dịch vụ: camp dịch vụ nào (khác Fullface) có "Lượt mua trên Meta" trong báo cáo BM → điền đơn dịch vụ đó = số lượt mua (không vượt tổng Pancake); còn lại → Maxfill FULLFACE.
  VD Jay 3 đơn, Meta có 1 lượt mua camp Môi → Môi 1, Fullface 2.

## Luật xếp
- MKT theo **tên tài khoản** (HOÀNG/HUYỀN/THÁI/HẢI). Tài khoản không có tên MKT mà tiêu tiền trong BM → báo sếp (bước 7).
- Dịch vụ: xét tên **chiến dịch → nhóm → quảng cáo**; dịch vụ cụ thể (môi, cằm, má, bọng mắt, hàm, thái dương, Ultra Lift, Stemcell/béo) ở cấp cao nhất có ghi;
  chỉ có Maxfill/Fullface hoặc không có gì → Maxfill FULLFACE. "Ultra" trong tên video (vd "v2 Ultra") KHÔNG phải Ultra Lift; "mới" ≠ "môi".
- Camp tuyển dụng (TD, tuyển dụng, tuyển mẫu) bỏ ra khỏi bảng (thuộc tab "BÁO CÁO ADS PHÁT SINH").
- Camp có chữ "Cagayan"/"CDO" KHÔNG vào bảng Makati. Thị trường Cagayan TẠM BỎ QUA (chưa có sheet – sếp dặn 28/11): không báo cáo, không ghi chú, chờ sếp làm sheet riêng.
- "BODY" trong tên camp (vd MR-BODY của Thái) = Stemcell.
- KHÔNG đổi tab bằng location.hash (không chuyển sheet thật → ghi nhầm tab). Mỗi ngày: chờ 5s cho lưu xong → navigate edit?gid=… → chờ 5s → ghi.
- Ghi ô nhanh: 1 lệnh key "ctrl+j x 4 Return 3 9 5 0 4 6 4 Return" (xoá: "ctrl+j x 2 3 Return Delete").
- 28/11 đã sửa lại 1/11–27/11 theo Ads (Budget/Mess, chia dịch vụ); Đơn giữ số MKT; TK "MR 19" = HUYỀN (page Merah Ultra Lift, camp giảm béo – sếp xác nhận 28/11), đã cộng vào Stemcell Huyền 5–12/11; script có bảng TK_MKT cho TK chưa gắn tên.
- Sửa 27/11 (28/11): THÁI trước đó điền theo preset "Hôm qua" (3,80tr) → đúng giờ VN 2,07tr; HUYỀN trống → 1,49tr; HOÀNG bỏ camp TD 227k.
