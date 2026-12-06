# Function List — Product B (Cold Chain WMS)

> Nguồn: `../01-requirements-input/product-b-rfp-ja-v2.0-rc4.pdf` (RFP v2.0) và requirement ban đầu. Sinh từ `estimate_workbook/input_functions.py`; đối chiếu RFP: `rfp-coverage.md`.
> Ưu tiên: **Must** · **Nice to have** · **Low**. Vai trò: xem `role-list.md`.

## A. Nền tảng
| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |
|---|---|---|---|---|---|
| A1 | Đăng nhập SSO, MFA, phân quyền RBAC | OIDC với IdP công ty; MFA vai trò đặc quyền; 8 vai trò; tách người lập / người duyệt; máy dùng chung: phiên ngắn, tự khóa | Tất cả | Must | — |
| A2 | Quản lý người dùng, tài xế, thiết bị | Xác thực thiết bị quản lý cho tài xế; hồ sơ tài xế / người nhận tối thiểu (DR-PRIV-01) | ADM | Must | A1 |
| A3 | Kho / khu / vị trí kệ | Vị trí gắn 1 dải nhiệt, sức chứa, trạng thái đóng; khu cách ly -Q | ADM, WM | Must | — |
| A4 | Ngưỡng nhiệt 3 dải | 15–25 / 0–5 / ≤-18°C; phiên bản theo ngày hiệu lực; giao dịch cũ giữ phiên bản đã dùng | ADM, QA | Must | — |
| A5 | Sản phẩm | Dải nhiệt; loại hạn 賞味/消費; làn truy xuất (gạo / bò / nội bộ) | ADM | Must | — |
| A6 | Khách hàng, điểm giao, nhà cung cấp | Khung giờ nhận hàng từng điểm; nhà cung cấp gắn làn truy xuất | ADM | Must | — |
| A7 | Xe | Loại xe, khoang nhiệt, tải trọng | ADM, DSP | Must | — |
| A8 | Nhập dữ liệu gốc từ CSV | Báo lỗi từng dòng | ADM | Nice to have | A3, A5, A6, A7 |
| A9 | Duyệt & phiên bản dữ liệu gốc | created → review → active → retired; người đề xuất không tự duyệt; effective_from/to (DR-MST-01) | ADM | Must | A1 |
| A10 | Hợp đồng khách – SKU | Điều kiện giao 車上/軒先; quy tắc khung hạn ONE_THIRD / ONE_HALF / LABEL_DATE_ONLY; chưa chốt → business review (R-04) | ADM | Must | A5, A6 |

## B. Nhập kho
| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |
|---|---|---|---|---|---|
| B1 | Lịch hẹn nhập (appointment) | ETA nhà cung cấp, dải nhiệt xe, số dòng dự kiến; cảnh báo trùng mã tham chiếu | WM | Must | A5, A6 |
| B2 | Kiểm hàng nhập (mobile) | Quét mã; bao bì, số lượng, lô, loại hạn, hạn, nhiệt, ảnh; nhận / từ chối / giữ theo mã lý do; thiếu trường P0 → chặn | WS | Must | A3, A4, A5, B1 |
| B3 | Mã truy xuất gạo / bò | Gạo: nguồn gốc + giao dịch; bò: đúng 10 chữ số; thiếu → chặn | WS | Must | A5, B2 |
| B4 | Gợi ý vị trí cất hàng | Theo dải nhiệt, sức chứa, FEFO; chọn vị trí khác phải có lý do; vị trí sai luôn chặn | WS | Must | A3, B2 |

## C. Tồn kho
| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |
|---|---|---|---|---|---|
| C1 | Tra cứu tồn | Theo SKU / lô / nhà cung cấp / hạn / loại hạn / dải / trạng thái / vị trí | WM, WS | Must | B2, B4 |
| C2 | Chuyển vị trí, kiểm kê mù, điều chỉnh | Ghi nguồn / đích / thiết bị; kiểm kê không hiện số sổ; điều chỉnh vượt ngưỡng cần 2 người duyệt | WM | Must | C1 |
| C3 | Quy tắc hạn dùng & khung hạn giao | 消費期限 quá hạn → chặn cứng; 賞味期限 cảnh báo; khung hạn theo hợp đồng khách – SKU (BR-DELWIN-01) | WM, QA | Must | A5, A10, C1 |
| C4 | Trạng thái lô: cách ly / giải phóng / hủy | Chỉ cho chuyển trạng thái hợp lệ; lịch sử bất biến; lô cách ly không phân bổ, không picking | WM, QA | Must | C1 |

## D. Xuất kho
| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |
|---|---|---|---|---|---|
| D1 | Đơn xuất | Nhập tay + file ERP (H1); báo lỗi master chưa định nghĩa, trùng tham chiếu | WM | Must | A5, A6 |
| D2 | Phân bổ lô FEFO/FIFO | Loại theo thứ tự: 消費期限 → dải nhiệt → cách ly → khung hạn → 日付逆転; phân bổ nguyên tử, không phân bổ trùng | Hệ thống | Must | C1, C3, C4, D1 |
| D3 | Lịch sử giao theo lô | Khách × SKU × hạn; bất biến, sửa bằng sự kiện đảo có người duyệt (DR-HIST-01) | Hệ thống | Must | A5, A6 (dữ liệu ghi khi giao hoàn tất) |
| D4 | Chặn 日付逆転 | So với lô đã giao cho cùng khách – SKU; không mượn lịch sử khách khác; ngoại lệ cần duyệt | Hệ thống, WM | Must | D2, D3 |
| D5 | Picking (mobile) | Gom task theo khu / tuyến / thứ tự xếp xe; quét sai lô → chặn | WS | Must | D2, D4 |
| D6 | Kiểm xếp xe, kiểm trước xuất, phiếu giao | Quét SKU / lô / số lượng / xe / số seal; nhiệt xe + hàng; ngoài ngưỡng → sai lệch, chặn xuất | WS | Must | D5 |
| D7 | Trả hàng / khiếu nại | Gắn dòng giao, lô, bằng chứng, trạng thái, lịch sử giám hộ; xử lý tồn tách riêng | CS, QA | Must | F9 |

## E. HACCP & nhiệt độ
| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |
|---|---|---|---|---|---|
| E1 | Import CSV datalogger | Lưu hash SHA-256; file trùng xử lý idempotent; lỗi định dạng từ chối theo số dòng; timezone thiết bị | QA | Must | E2 |
| E2 | Quản lý thiết bị logger | Gắn khu; hiệu lực vận hành | ADM | Must | A3 |
| E3 | Biểu đồ nhiệt theo khu | Từ dữ liệu đã import | WM, QA | Nice to have | E1 |
| E4 | Đánh giá & hàng đợi cảnh báo | Theo phiên bản ngưỡng; first/last/peak/duration; review lần đầu ≤15 phút, quá hạn đánh dấu; email qua mail relay | QA, WM | Must | A4, E1 |
| E5 | Sổ HACCP & hàng đợi thiếu bản ghi | Logger 15 phút, mỗi lần nhập/xuất, vệ sinh mỗi ca, ra vào; thiếu → completeness queue, không tự đóng; review ngày / tháng | QA | Must | B2, D6, E4, E8 |
| E6 | Truy xuất nguồn gốc | Tìm theo lô / SKU / NCC / nguồn gốc gạo / mã bò; hiện điểm dữ liệu kết thúc | QA | Must | B3, D3 |
| E7 | Hồ sơ sai lệch (deviation case) | Cảnh báo → điều tra → bằng chứng → khắc phục → quyết định giải phóng / hủy; thiếu lý do hoặc tệp → không đóng | QA | Must | C4, E4 |
| E8 | Nhật ký vệ sinh ca, khách & tài xế ra vào | Bản ghi HACCP hằng ngày (lưu 1 năm) | WS, QA | Must | A1 |
| E9 | Ca thu hồi (recall case) | Phạm vi, lô, khách, đầu mối, task, hạn; đối chiếu affected = on-hand + shipped = returned + unresolved + disposed | QA | Must | E6 |
| E10 | Thông báo thu hồi | Sinh từ dữ liệu ca; có phiên bản; cần duyệt trước khi gửi | QA | Must | E9 |

## F. Lập lịch giao
| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |
|---|---|---|---|---|---|
| F1 | Quy tắc giờ lái 2024 | Năm 960h / 3.300h, tháng 284h, ngày 13–15h, nghỉ 11h (tối thiểu 9h), lái TB, liên tục 4h; có phiên bản | ADM | Must | — |
| F2 | Ghi giờ làm tài xế (mobile) | Bắt đầu / nghỉ / kết thúc | DRV | Must | A2, F1 |
| F3 | Ma trận quãng đường | Dịch vụ bản đồ có bản quyền; timeout + cache; ước tính quá 24h → không phát hành | Hệ thống | Must | A6 |
| F4a | Tối ưu tuyến – mô hình VRP | Khung giờ, tải trọng, khoang nhiệt xe, service time, giờ depot | Hệ thống | Must | A6, A7, D1, F3 |
| F4b | Tối ưu tuyến – ràng buộc giờ lái | Chèn điểm nghỉ trước 4h lái liên tục; vi phạm → hiện khoảng thời gian chính xác | Hệ thống | Must | F1, F2, F4a |
| F4c | Tối ưu tuyến – API, chạy nền, giới hạn thời gian giải | Đơn chưa xếp và lý do luôn hiển thị | DSP | Must | F4a, F4b |
| F5 | Màn điều phối | Xem đề xuất, kéo thả chỉnh tay, kiểm tra lại ràng buộc | DSP | Must | F4c |
| F6 | Màn tài xế | Lịch trình, điểm nghỉ, checkpoint POD | DRV | Must | F7 |
| F7 | Phát hành tuyến có phiên bản | Gắn phiên bản quy tắc lúc phát hành; sửa sau phát hành phải nhập lý do; tài xế nhận bản mới | DSP | Must | F5 |
| F8 | Sự cố bất khả kháng | Tai nạn, hỏng xe, thiên tai có bằng chứng; tách khỏi báo cáo tuân thủ, không ghi đè kết quả | DRV, DSP | Must | F6 |
| F9 | POD theo điều kiện giao + hàng đợi offline | 車上/軒先: bằng chứng khác nhau; ảnh băm hash, sửa = phiên bản mới; mất mạng: hàng đợi mã hóa tối đa 8h, đồng bộ không trùng | DRV | Must | D6, F6 |

## G. Báo cáo
| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |
|---|---|---|---|---|---|
| G1 | 12 báo cáo vận hành | Theo catalog RFP (tồn theo hạn, cận hạn, cách ly, thiếu HACCP, vượt nhiệt, SLA cảnh báo, chênh lệch nhập, giao hàng, POD, giờ lái, đối chiếu thu hồi, thay đổi); lọc + CSV | WM, ADM | Must | C1, C3, E4, E5, F9 |
| G3 | Audit log | Sự kiện chỉ ghi thêm: trạng thái, master, phê duyệt, export, đăng nhập | ADM, QA | Must | A1 |
| G4 | Xuất bằng chứng kiểm toán | Hồ sơ, sự kiện, tệp đính kèm, index, hash nguồn; manifest checksum; tái tạo được; lưu trữ PDF/CSV | QA, AUD | Must | G3 |

## H. Giao tiếp
| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |
|---|---|---|---|---|---|
| H1 | Trao đổi file ERP qua SFTP | orders / inbound / inventory-result CSV UTF-8; theo lịch batch; schema version, idempotency key; sai checksum / trùng key → từ chối cả file | Hệ thống | Must | D1, B1, C1 |
