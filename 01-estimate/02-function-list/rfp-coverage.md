# Đối chiếu RFP với estimate — Product B

> Nguồn: `../01-requirements-input/product-b-rfp-ja-v2.0-rc4.pdf` (YCL-RFP-2026-01 v2.0). Bản chính: sheet RFP Coverage trong file Excel; file này sinh từ cùng dữ liệu.
> Bản 04/12: **Có** 25 · **Một phần** 23 · **Không** 30 · **Ngược** 4 / 82 dòng. Bản 05/12 đã bổ sung đủ.

| Mã RFP | Ưu tiên RFP | Yêu cầu (tóm tắt) | Bản 04/12 | Đáp ứng bởi (bản 05/12) |
|---|---|---|---|---|
| FR-REC-01 | P1 | Lịch hẹn nhập: ETA, dải nhiệt xe, số dòng; cảnh báo trùng tham chiếu | Một phần | B1 |
| FR-REC-02 | P0 | Kiểm hàng nhập từng dòng: bao bì, số lượng, lô, loại hạn, hạn, nhiệt, ảnh | Một phần | B2 |
| FR-REC-03 | P1 | Nhận / từ chối / giữ theo số lượng + mã lý do | Không | B2 |
| FR-REC-04 | P0 | Tạo lô bất biến từ hàng đã nhận, retry không trùng khóa | Có | B2, C1 |
| FR-REC-05 | P0 | Lỗi nhiệt / truy xuất → chuyển cách ly | Có | B2, C4 |
| FR-INV-01 | P1 | Sức chứa, dải nhiệt, trạng thái từng vị trí | Một phần | A3 |
| FR-INV-02 | P1 | Gợi ý vị trí hợp lệ (dải, sức chứa, FEFO) | Một phần | B4 (Low → Must) |
| FR-INV-03 | P0 | Ghi mọi lần chuyển: nguồn, đích, lô, số lượng, người, thiết bị, giờ | Một phần | C2 |
| FR-INV-04 | P1 | Kiểm kê mù, điều chỉnh vượt ngưỡng cần 2 người duyệt | Không | C2 |
| FR-INV-05 | P0 | Trạng thái available / quarantine / release / scrap, lịch sử bất biến | Một phần | C4 |
| FR-INV-06 | P1 | Tra cứu tồn theo nhiều tiêu chí, theo quyền kho | Có | C1 |
| FR-OUT-01 | P0 | Dòng đơn: khách, SKU, số lượng, ngày, điều kiện giao | Có | D1, H1 |
| FR-OUT-02 | P0 | Phân bổ nguyên tử theo hạn, an toàn, khung hạn, 日付逆転, FEFO | Có | D2, D4, C3 |
| FR-OUT-03 | P1 | Gom task picking theo khu, tuyến, thứ tự xếp xe | Không | D5 |
| FR-OUT-04 | P0 | Kiểm picking / xếp xe: SKU, lô, số lượng, xe, seal | Một phần | D6 |
| FR-OUT-05 | P0 | Kiểm trước xuất: nhiệt xe, nhiệt hàng, seal, giờ | Một phần | D6 |
| FR-OUT-06 | P0 | POD theo điều kiện giao, hàng đợi offline mã hóa | Một phần | F9 |
| FR-OUT-07 | P1 | Trả hàng / khiếu nại gắn dòng giao, lô, bằng chứng | Không | D7 |
| FR-SCH-01 | P0 | Lập tuyến từ đơn, dải nhiệt xe, khung giờ, service time, giờ depot | Có | F3, F4a, F4c |
| FR-SCH-02 | P0 | Kiểm tra giờ lái theo phiên bản quy tắc chính thức | Có | F1, F4b |
| FR-SCH-03 | P1 | Chèn điểm nghỉ trước 4h lái liên tục | Có | F4b |
| FR-SCH-04 | P0 | Phát hành tuyến có phiên bản, sửa sau phát hành phải có lý do | Không | F7 |
| FR-SCH-05 | P1 | Ghi sự cố bất khả kháng, tách khỏi tuân thủ thường | Không | F8 |
| FR-TEMP-01 | P0 | Import CSV datalogger có hash, idempotent | Ngược | E1 (thay cổng IoT) |
| FR-TEMP-02 | P0 | Đánh giá từng bản ghi theo ngưỡng có phiên bản | Một phần | E4 |
| FR-TEMP-03 | P0 | Hàng đợi cảnh báo, review lần đầu ≤15 phút | Một phần | E4 |
| FR-TEMP-04 | P0 | Hồ sơ sai lệch: điều tra, bằng chứng, khắc phục, quyết định | Một phần | E7 |
| FR-TRC-01 | P0 | Tìm theo lô / SKU / NCC / nguồn gốc gạo / mã bò | Có | E6 |
| FR-TRC-02 | P0 | Ca thu hồi + đối chiếu số lượng | Không | E9 |
| FR-TRC-03 | P1 | Thông báo thu hồi có phiên bản, cần duyệt | Không | E10 |
| FR-RPT-01 | P1 | 12 báo cáo vận hành, lọc, CSV | Một phần | G1 |
| FR-RPT-02 | P0 | Xuất bằng chứng kiểm toán có manifest checksum | Không | G4 |
| BR-TEMP-01 | — | Ngưỡng 3 dải có phiên bản theo ngày hiệu lực | Có | A4 |
| BR-TEMP-02 | — | So dải SKU / vị trí / nhiệt đo khi nhập, xuất; lệch → chặn | Có | B2, D6, A3 |
| BR-EXP-01 | — | Mỗi SKU khai 賞味 hoặc 消費, nhánh xử lý khác nhau | Có | A5, C3 |
| BR-EXP-02 | — | 消費期限 đến hạn → chặn phân bổ và giao | Có | C3, D2 |
| BR-FEFO-01 | — | FEFO, cùng hạn thì FIFO theo giờ nhập | Có | D2 |
| BR-DATE-01 | — | 日付逆転 theo khách – SKU, không so với hôm nay | Có | D3, D4 |
| BR-DELWIN-01 | — | Khung hạn theo hợp đồng khách – SKU | Không | A10, C3 |
| BR-POD-01 | — | POD rẽ nhánh 車上渡し / 軒先渡し | Không | F9 |
| BR-HACCP-01 | — | Đủ bản ghi HACCP theo nhịp, thiếu → completeness queue | Một phần | E5, E8 |
| BR-TRACE-01 | — | Làn gạo: giao dịch, số lượng, đối tác, nguồn gốc | Có | B3, E6 |
| BR-TRACE-02 | — | Làn bò: mã cá thể 10 chữ số xuyên suốt | Có | B3, E6 |
| BR-TRACE-03 | — | Làn nội bộ: liên kết NCC / khách dạng dữ liệu có cấu trúc | Một phần | E6, A6 |
| DR-MST-01 | — | Master có vòng đời duyệt và ngày hiệu lực | Không | A9 |
| DR-HIST-01 | — | Lịch sử giao bất biến, sửa bằng sự kiện đảo | Một phần | D3 |
| DR-LOT-01 | — | Lô: lô NCC, hạn, loại hạn, mã pháp định | Có | B2, B3 |
| DR-TEMP-01 | — | Bản ghi nhiệt: thiết bị, giờ, hash file, lô ảnh hưởng | Ngược | E1, E4 |
| DR-POD-01 | — | Metadata POD, hash, giám hộ | Không | F9 |
| DR-ROUTE-01 | — | Phiên bản tuyến gắn phiên bản quy tắc | Không | F7 |
| DR-TRACE-01 | — | Nguồn gốc gạo / mã bò có kiểu, tìm được | Có | B3, E6 |
| DR-MIG-01 | — | Lineage chuyển đổi: file, dòng, biến đổi, kết quả | Không | Migration-Training |
| DR-RET-01 | — | Lưu trữ 3 năm / 1 năm, legal hold | Không | BE-05, Infra |
| DR-PRIV-01 | — | Hồ sơ tài xế / người nhận tối thiểu | Không | A2 |
| IF-ERP-01 | — | CSV UTF-8 qua SFTP với ERP, checksum, idempotency | Không | H1, Infra |
| IF-LOG-01 | — | Upload CSV logger theo ca / ngày, không kết nối live | Ngược | E1 |
| IF-MAP-01 | — | Dịch vụ bản đồ có bản quyền, timeout, cache | Có | F3 |
| IF-IDP-01 | — | OIDC với IdP công ty | Không | A1, Infra |
| IF-MAIL-01 | — | Mail relay công ty, không SMS, retry | Một phần | E4, Infra |
| IF-ARCH-01 | — | Lưu trữ PDF / CSV có index, manifest | Không | G4 |
| NFR-PERF-01 | — | p95 đọc ≤2s, ghi ≤3s, 80 người dùng đồng thời | Không | BE-06, QA load test |
| NFR-PERF-02 | — | Truy vết 3 năm ≤60s (300.000 dòng, 2,5 triệu bản ghi nhiệt) | Không | BE-06, QA |
| NFR-BCP-01 | — | RTO 4h, RPO 15 phút, diễn tập khôi phục hằng quý | Một phần | Infra |
| NFR-AVL-01 | — | 99,5% / tháng trong 05:00–23:00 JST | Có | Infra (Multi-AZ) |
| NFR-AVL-02 | — | Hàng đợi POD offline mã hóa tối đa 8h | Không | F9, QA |
| NFR-OPS-01 | — | Metrics, log, trace, alert, runbook có correlation ID | Một phần | BE-04, Infra |
| NFR-SEC-01 | — | SSO, MFA vai trò đặc quyền, xác thực thiết bị tài xế | Không | A1, A2 |
| NFR-SEC-02 | — | RBAC tối thiểu quyền, tách người lập / người duyệt | Một phần | A1, A9 |
| NFR-SEC-03 | — | Mã hóa đường truyền, DB, tệp, hàng đợi offline | Một phần | BE-05, Infra |
| NFR-AUD-01 | — | Sự kiện chỉ ghi thêm cho trạng thái, master, duyệt, export, đăng nhập | Một phần | G3 |
| NFR-LOC-01 | — | Giao diện, lỗi, báo cáo tiếng Nhật / JST | Có | FE-01 |
| NFR-ACC-01 | — | WCAG 2.2 AA | Không | Design, QA, FE-01 |
| OPS-TRN-01 | — | Đào tạo tiếng Nhật theo vai trò, sandbox, kiểm tra | Không | Migration-Training |
| OPS-SUP-01 | — | Hypercare 4 tuần, severity matrix, SLA | Ngược | Migration-Training |
| OPS-ENV-01 | — | Tách dev / test / UAT / prod, dữ liệu che | Một phần | Infra |
| OPS-TEST-01 | — | Test truy vết tới yêu cầu, dữ liệu, môi trường, defect | Không | QA |
| OPS-GOV-01 / CHG-01 / RISK-01 | — | Biên bản, RAID, nhật ký quyết định, ảnh hưởng thay đổi | Có | PM |
| OPS-LAW-01 | — | Kiểm lại nguồn pháp lý trước khi chốt thiết kế | Có | BrSE |
| ACC-FUN / TEMP / DATE / SCH / TRC | — | Cổng nghiệm thu nghiệp vụ | Có | QA |
| ACC-MIG-01 | — | 2 rehearsal, lineage, loại bỏ, ký nghiệm thu | Không | Migration-Training |
| ACC-NFR-01 | — | Hiệu năng, bảo mật, khôi phục, accessibility, observability | Không | QA, Infra |
| ACC-GO-01 | — | 6 chủ sở hữu ký, rủi ro còn lại, sẵn sàng rollback | Không | Migration-Training (cutover) |
