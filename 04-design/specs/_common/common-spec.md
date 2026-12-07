# Đặc tả dùng chung mọi màn hình — Product B

> File dùng chung theo quy ước BM-2-901-51 mục 5 ("event áp dụng cho mọi màn hình viết một lần ở `_common/common-spec.md`").

## 1. Khung màn hình (desktop)

- Thanh bên trái: menu theo vai trò (chỉ hiện mục người dùng được dùng); dưới cùng là tên, vai trò, nút Đăng xuất.
- Đầu trang: tiêu đề màn hình, breadcrumb, đồng hồ ngày giờ JST.
- Màn mobile (WS, DRV): thanh trên + nút quay lại; nút thao tác chính cố định cuối màn hình, cao ≥ 48px (đeo găng trong kho lạnh).

## 2. Sự kiện chung

| Given | When | Then |
|---|---|---|
| Chưa đăng nhập | Mở bất kỳ URL nào ngoài `LOGIN` | Chuyển sang `LOGIN`, giữ URL đích để quay lại sau khi đăng nhập |
| Đã đăng nhập | Vai trò không được xem màn hình | Hiển thị trang 403 với M_05; không gọi API dữ liệu |
| Bất kỳ | API trả 401 | Hiện M_04, chuyển `LOGIN` |
| Bất kỳ | API trả 403 | Toast M_05, giữ nguyên dữ liệu trên màn hình |
| Bất kỳ | API trả 409 `STALE` | Dialog M_07, nút "Tải lại" gọi lại API khởi tạo |
| Bất kỳ | Mạng lỗi / 5xx | Toast M_08 (5xx kèm correlation ID); nút đang bấm trở lại trạng thái bấm được |
| Đang tải dữ liệu lần đầu | — | Skeleton đúng bố cục bảng / thẻ, không hiện bảng trống |
| Đang gửi thao tác ghi | — | Nút hiển thị spinner, vô hiệu hoá để chống bấm 2 lần |
| Danh sách rỗng | — | Trạng thái rỗng có câu giải thích (vd. "Không có cảnh báo mở") |
| Máy dùng chung (WS) | Không thao tác 5 phút | Khoá phiên, yêu cầu đăng nhập lại (A1) |

## 3. Quy ước hiển thị

| Mục | Quy ước |
|---|---|
| Ngày | `YYYY-MM-DD`; giờ `HH:mm` JST |
| Nhiệt độ | 1 chữ số thập phân, đơn vị °C; ngoài dải tô đỏ |
| Dải nhiệt | Nhãn màu cố định: thường (xám), mát (xanh), đông (tím) — kèm chữ, không chỉ dựa vào màu |
| Trạng thái lô | `available` → "Khả dụng" (xanh lá) · `quarantine` → "Cách ly" (cam) · `scrapped` → "Đã huỷ" (xám) |
| Thông báo chặn | Khung đỏ, mở đầu bằng mã lý do (vd. `日付逆転`) rồi đến câu M_xx |
| Mã nghiệp vụ Nhật | Giữ chữ Nhật, kèm chú thích tiếng Việt lần đầu xuất hiện trên màn hình |
| Truy cập | Tương phản ≥ 4.5:1; mọi icon có nhãn; dùng được bằng bàn phím |
