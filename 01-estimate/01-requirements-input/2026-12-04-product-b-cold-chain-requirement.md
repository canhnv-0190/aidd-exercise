# Product B — Hệ thống quản lý chuỗi kho lạnh thực phẩm (giả lập)

> Nguyên văn yêu cầu nhận ngày 2026-12-04. Không chỉnh sửa file này; mọi phân tích ghi ở `../02-function-list/`.

Product B (chuỗi kho lạnh thực phẩm) là hệ thống quản lý kho lạnh 3 dải nhiệt độ (三温度帯) phục vụ thực phẩm tươi và đông lạnh cho chuỗi bán lẻ. Khách hàng hư cấu là Công ty CP Logistics Lạnh Yuki, quy mô vừa (khoảng 30-50 nhân viên), đang chịu sức ép từ 2 phía: quy định HACCP bắt buộc từ tháng 6/2021 đòi hỏi hệ thống hỗ trợ ghi chép tuân thủ, và quy định giới hạn giờ lái xe tải áp dụng từ năm 2024 (物流2024年問題 — thường gọi tắt là "vấn đề logistics năm 2024") khiến lịch giao hàng cũ không còn khả thi, buộc phải có hệ thống lập lịch mới có ràng buộc giờ lái xe.

Cái khó của nghiệp vụ này nằm ở các quy tắc đặc thù không thể suy đoán theo kiến thức chung: mỗi công ty logistics tự công bố ngưỡng nhiệt độ riêng cho 3 dải nhiệt (thường/mát/đông); có 2 loại "hạn dùng" khác nhau về bản chất pháp lý — hạn NGON NHẤT (賞味期限) và hạn TIÊU THỤ AN TOÀN (消費期限) — phải xử lý khác nhau; quy tắc cấm giao lô hàng có hạn dùng cũ hơn lô đã giao trước đó cho cùng một khách (日付逆転禁止) phải so theo lịch sử giao dịch từng khách, không phải so tĩnh với ngày hôm nay; và nghĩa vụ truy xuất nguồn gốc chỉ bắt buộc theo luật với gạo và thịt bò, còn lại chỉ khuyến khích.

- **Khách hàng:** doanh nghiệp logistics kho lạnh quy mô vừa, chịu áp lực tuân thủ HACCP và quy định giờ lái xe mới từ 2024.
- **Nghiệp vụ lõi:** quản lý kho theo 3 dải nhiệt, kiểm hàng nhập/xuất theo nguyên tắc vào trước ra trước, chặn giao hàng vi phạm thứ tự hạn dùng, lập lịch giao hàng có ràng buộc giờ lái xe.
