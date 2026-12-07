# Wireframe chi tiết — Product B

> Mới tạo cho LAB-4 (spec-standard không có biểu mẫu wireframe; BM-2-901-51 chỉ yêu cầu ảnh layout trong `assets/`).

- Mỗi màn hình: `{SCREEN_ID}.html` — mở trực tiếp bằng trình duyệt. Thêm `?clean` để ẩn huy hiệu đánh số.
- Huy hiệu cam (`A-2`) khớp ID item ở mục 4 của screen spec tương ứng.
- Ảnh PNG nhúng trong spec được chụp tự động, không vẽ tay:

```bash
# desktop 1440px (đặt WF_HEIGHT nếu trang dài hơn 1000px)
./capture-wireframe-screenshots.sh ORDER_ALLOCATION ../../outbound/screen-specification/assets
# mobile 390px
./capture-wireframe-screenshots.sh INBOUND_CHECK ../../inbound/screen-specification/assets mobile
```

- `index.html`: danh sách màn hình và luồng chuyển màn hình.
