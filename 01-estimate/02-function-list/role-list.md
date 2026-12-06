# Role List

> Theo RFP S1-02 (職務 / してはならないこと). Mỗi vai trò có việc **không được làm**, hệ thống phải chặn (NFR-SEC-02).

| Mã | Vai trò | Thiết bị | Việc chính | Không được làm |
|---|---|---|---|---|
| ADM | Quản trị dữ liệu gốc / hệ thống | Web | SKU, khách, NCC, hợp đồng, quy tắc, thiết bị; RBAC | Tự duyệt bản ghi do mình đề xuất |
| WM | Quản lý kho | Web | Lịch hẹn nhập, đơn xuất, tồn kho, duyệt điều chỉnh / ngoại lệ | — |
| WS | Nhân viên nhập hàng & kho | Mobile web (máy dùng chung) | Kiểm hàng nhập, cất, chuyển, picking, kiểm kê, xếp xe | Tự giải phóng hàng cách ly; sửa master / lịch sử |
| QA | Quản lý chất lượng (HACCP) | Web | Review cảnh báo, hồ sơ sai lệch, giải phóng / hủy, thu hồi, sổ HACCP | Xóa sự kiện |
| DSP | Điều phối giao hàng | Web | Lập tuyến, gán xe / tài xế, phát hành, sự cố | Bỏ qua ràng buộc cứng |
| DRV | Tài xế | Mobile web (thiết bị quản lý) | Nhận lịch trình, ghi sự kiện, POD, báo sự cố | Sửa đơn / lô |
| CS | Chăm sóc khách hàng / khiếu nại | Web | Tạo khiếu nại, liên lạc khách | Phán định chất lượng |
| AUD | Kiểm toán | Web | Tìm kiếm, xuất bằng chứng có checksum | Sửa dữ liệu nghiệp vụ |
