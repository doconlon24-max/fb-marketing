# SPY bằng PAGE – máy trực quét page Facebook / Instagram (sếp yêu cầu 20/11/2026)

App QUẢN TRỊ MERAH → Sản xuất quảng cáo → **SPY bằng PAGE**: sếp dán tên/link page → app ghi tab Sheet `SPY-PAGE`
(A Mã `SPP-…`, B Ngày gửi, C Nền tảng, D Page, E Dịch vụ, F Trạng thái, G Ảnh JSON, H Video JSON, I Ghi chú) với F = `Chờ quét`.
`canh_spy.py` (lịch 1 phút máy trực) giành dòng (F → `Đang quét (máy …)`) rồi gọi Claude làm file này.

## Nguyên tắc (sếp chốt 20/11)
- CHỈ QUÉT ĐỂ XEM: lấy link bài gốc + link ảnh xem trước (CDN gốc của Facebook/Instagram, sống vài giờ là đủ).
- KHÔNG tải ảnh/video, KHÔNG lưu Drive, KHÔNG chép ảnh xem trước. Sếp bấm **Tải** trên app mới tải (đi đường SPY bằng link → `tac-vu/spy-tai-video-may.md`).
- Không đăng nhập hộ, không vượt captcha. Page riêng tư / bắt đăng nhập → ghi lỗi.

## Cách quét (Chrome máy trực, đã đăng nhập Facebook)
1. Nạp công cụ Chrome trước (công cụ hoãn tải): `ToolSearch` query `select:mcp__claude-in-chrome__list_connected_browsers,mcp__claude-in-chrome__select_browser,mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp`. Rồi `select_browser` Chrome máy trực, `tabs_context_mcp {createIfEmpty:true}`.
2. **Facebook** (`https://www.facebook.com/<page>`):
   - VIDEO: mở `<page>/reels` và `<page>/videos`, cuộn 3–5 lần. Lấy thẻ `a[href*="/reel/"]`, `a[href*="/videos/"]` có `img` bên trong.
   - ẢNH: mở `<page>/photos` (hoặc `photos_by`), cuộn 3–5 lần. Lấy `a[href*="/photo"]` có `img`.
3. **Instagram** (`https://www.instagram.com/<tên>/`):
   - ẢNH: lưới bài `a[href*="/p/"]` (ảnh/carousel). VIDEO: mở `<tên>/reels/`, lấy `a[href*="/reel/"]`.
4. **KHÔNG đọc link ảnh về chat** (tiện ích Chrome chặn trả về link có chữ ký `?…` – sẽ thấy `[BLOCKED: Cookie/query string data]`).
   Để TRANG tự gom vào `localStorage` rồi tự tải 1 tệp JSON. Ở MỖI trang đã cuộn xong chạy `javascript_tool`
   (LOAI = 'img' cho trang ảnh / bài `/p/`, 'vid' cho trang reels/videos):
   ```js
   const LOAI='vid';const sel=LOAI==='vid'?'a[href*="/reel/"],a[href*="/videos/"]':'a[href*="/photo"],a[href*="/p/"]';
   const k='merah_spp';const o=JSON.parse(localStorage.getItem(k)||'{"img":[],"vid":[]}');
   const best=i=>{const s=(i.srcset||'').split(',').map(x=>x.trim().split(' ')).filter(x=>x[0]);s.sort((a,b)=>parseInt(b[1])-parseInt(a[1]));return s.length?s[0][0]:i.src};
   [...document.querySelectorAll(sel)].forEach(a=>{const im=a.querySelector('img');const u=a.href.split('?')[0];
     if(im&&im.getBoundingClientRect().width>80&&!o[LOAI].some(x=>x.u===u)&&o[LOAI].length<30)o[LOAI].push({u,t:best(im),c:(im.alt||'').slice(0,80)})});
   localStorage.setItem(k,JSON.stringify(o));'img '+o.img.length+' / vid '+o.vid.length
   ```
   Trang đầu tiên của mỗi lượt: chạy `localStorage.removeItem('merah_spp')` trước. Instagram chỉ có 1 trang hồ sơ: chạy LOAI='img' trên lưới bài, rồi mở `/reels/` chạy LOAI='vid'.
5. Ở trang CUỐI chạy (MA = mã dòng):
   ```js
   const MA='SPP-…';const f=new File([localStorage.getItem('merah_spp')],'spp_'+MA+'.json',{type:'application/json'});
   const a=document.createElement('a');a.href=URL.createObjectURL(f);a.download=f.name;document.body.appendChild(a);a.click();a.remove();localStorage.removeItem('merah_spp');'ok'
   ```
   Tệp về `%USERPROFILE%\Downloads\spp_<MA>.json` (instagram.com đã được sếp cho phép tải nhiều tệp 20/11; facebook.com lần đầu có thể hỏi – chỉ 1 tệp/lượt nên thường không bị chặn). Rồi chạy:
   `python tai-nguyen/scripts/spy_page_ghi.py --ma <SPP-…> --tep "%USERPROFILE%\Downloads\spp_<SPP-…>.json"` (F → `Đã quét …`), xong XOÁ tệp JSON đó.
   Không thấy tệp sau 20 giây / lỗi: `python tai-nguyen/scripts/spy_page_ghi.py --ma <SPP-…> --loi "<lý do ngắn>"`.
6. Đóng tab Chrome đã mở.
