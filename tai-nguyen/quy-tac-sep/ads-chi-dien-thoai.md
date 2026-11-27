---
name: ads-chi-dien-thoai
description: Sếp chốt 27/11/2026 – mọi nhóm quảng cáo mới chỉ chạy trên điện thoại (device_platforms mobile), chỉ Facebook, tắt Advantage+ đối tượng; LM tạo bằng nhân bản trong Ads Manager
metadata:
  type: feedback
---

Mọi nhóm quảng cáo MỚI (tin nhắn + lượt mua): thiết bị = chỉ di động (`device_platforms: ["mobile"]`), chỉ Facebook, vị trí thủ công, advantage_audience 0. Nhóm đang chạy giữ nguyên trừ khi sếp bảo.

**Why:** người Philippines ít dùng máy tính, tiền chạy desktop phí. 27/11 sếp kiểm nhóm LM VD3 22/11 thấy còn bật máy tính.
**How to apply:** khi tạo/nhân bản nhóm, kiểm effective_device_platforms chỉ còn "mobile". Đừng tạo LM bằng MCP (thiếu page_id → Ad Processing Error #2643223); sau khi lên nhóm đọc lại ads_get_errors. Liên quan [[ads-ngan-sach-23-11]], [[luat-gom-24h]].
