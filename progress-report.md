# Báo cáo tiến độ — Iteration "Sprint 1"

> Thời gian giả lập: **15/02/2027 – 26/02/2027** (10 ngày làm việc). Dữ liệu tiến độ là kịch bản giả lập; backlog, SWP, giờ và board là thật.
> Board: [GitHub Project](https://github.com/users/canhnv-0190/projects/1), lọc Iteration = Sprint 1.
> Bản gửi khách (văn phong khách hàng, có mục đề nghị hỗ trợ): [`05-tasks-progress/04-progress-reports/weekly/2027-02-26-sprint-01-progress-report.md`](05-tasks-progress/04-progress-reports/weekly/2027-02-26-sprint-01-progress-report.md)

**Tóm tắt:** cam kết 16 issue (86 SWP, 209 giờ), thêm 1 bug giữa sprint (1 SWP, 3 giờ). Cuối sprint: **13 / 17 issue Done,
62 / 87 SWP (71%)**, đội làm 191 / 212 giờ, còn 21 giờ chuyển sang Sprint 2. Nhập hàng và nền tảng đạt; đăng nhập bằng IdP thật
chưa xong do tenant IdP test của khách bàn giao trễ 4 ngày. Mốc M3 (code complete 16/04/2027) vẫn giữ, nhưng có rủi ro ở Sprint 4.

## 1. Trạng thái

| Trạng thái | Số issue | Tổng SWP | Ghi chú |
|---|---|---|---|
| Done | 13 | 62 | T-105, T-106, T-107, T-108 (nền tảng) · T-203, T-204, T-205 (màn đăng nhập, dashboard) · T-301, T-302, T-303 (kiểm hàng nhập) · T-305 (bug -18°C) · T-901, T-903 (giờ lái: spike luật, phiên bản quy tắc) |
| In Progress | 3 | 19 | T-201 đăng nhập OIDC (còn 6 giờ: ghép IdP thật + MFA) · T-202 phân quyền (còn 4 giờ: test ma trận 403 với phiên thật) · T-304 QA nhập hàng (còn 6 giờ: 9 / 22 case) |
| In Review | 0 | 0 | |
| Blocked | 1 | 6 | T-206 QA đăng nhập / dashboard (còn 5 giờ): chờ đăng nhập IdP thật |
| Todo | 0 | 0 | |
| **Tổng Sprint 1** | **17** | **87** | Gồm bug T-305 thêm ngày 23/02 (D7). Giờ: 191 đã làm, 21 còn lại |

Toàn backlog sau Sprint 1: S0 xong 4 issue (33 SWP); còn 271 SWP cho Sprint 2–4 (246 kế hoạch + 25 chuyển từ Sprint 1). 3 issue làm rõ
(#78, #79, #80) đã gửi khách, nằm ở Iteration Sprint 2.

## 2. Burndown

![Burndown Sprint 1](05-tasks-progress/03-sprints/sprint-01/sprint-01-burndown.svg)

Đơn vị: giờ còn lại của các issue trong sprint (giờ dễ đếm theo ngày hơn SWP; SWP dùng cho velocity ở mục 1).

| Ngày | D0 | 15/02 | 16/02 | 17/02 | 18/02 | 19/02 | 22/02 | 23/02 | 24/02 | 25/02 | 26/02 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lý tưởng | 209 | 188 | 167 | 146 | 125 | 105 | 84 | 63 | 42 | 21 | 0 |
| Thực tế | 209 | 198 | 184 | 164 | 139 | 114 | 84 | 63 | 40 | 26 | 21 |

**Chỗ lệch so với kế hoạch và vì sao:**

1. **15/02 – 19/02 chậm hơn đường lý tưởng 9–18 giờ.** Tenant IdP test của khách chưa có; TL phải dựng IdP giả lập (PREMISE A-03)
   trước khi T-201 chạy được, và T-202, T-206 đứng chờ theo.
2. **22/02 bắt kịp.** Các task nhập hàng (T-301–T-303) và nền tảng không phụ thuộc đăng nhập thật nên chạy song song, bù lại.
3. **23/02 có thêm 3 giờ phạm vi** (bug T-305: hàng ở đúng -18°C bị xếp ngoài dải 冷凍, QA tìm ra khi test biên). Đã sửa trong
   sprint; đường thực tế vẫn xuống vì các task khác về đích.
4. **25/02 – 26/02 gần như đi ngang** (26 → 21 giờ): 4 issue còn lại đều phụ thuộc đăng nhập bằng IdP thật, tenant bàn giao ngày 22/02 (D6)
   nhưng chưa có tài khoản MFA test cho ADM / QA / DSP.

Kết quả: theo giờ đội đạt 91% (191 / 209 cam kết ban đầu); theo SWP chỉ 71% vì 4 issue dở đều nằm ở EP-02 có SWP cao (T-201 10 SWP).

## 3. Rủi ro trễ tiến độ

| Rủi ro | Issue | Ảnh hưởng tới mốc nào | Hành động | Ai làm, khi nào |
|---|---|---|---|---|
| R-01 IdP / MFA của khách chưa đủ để test (đang xảy ra) | #11 T-201, #12 T-202, #16 T-206 | Sprint 2 (kết thúc 12/03): 15 giờ chuyển sang; mọi màn cần đăng nhập thật | Tiếp tục với IdP giả lập; xin khách tài khoản MFA test cho 3 vai trò | PM gửi yêu cầu trong họp tuần 01/03, hạn khách trả 03/03/2027 |
| R-03 Sprint 4 dồn việc giờ lái: 240 giờ / năng lực ~230, trong đó 128 giờ là giờ lái, chuỗi phụ thuộc T-905 → T-906…908 → T-912 → T-913 | #61, #62–#64, #67–#69, #70, #73 | **M3 code complete 16/04/2027** | Làm T-905 và các quy tắc ngày ngay đầu Sprint 3; PoC chèn điểm nghỉ (T-911) 1 ngày ở Sprint 2; T-916, T-918 (P2) sẵn sàng lùi sau M3 | Tech Lead, chốt phương án ở planning Sprint 2 ngày 01/03; đánh giá lại 12/03/2027 |
| R-04 Velocity SWP thấp: 62 / 87 SWP. Giữ tốc độ này thì 271 SWP còn lại cần khoảng 4,4 sprint, trong khi còn 3 | Toàn backlog | M3 16/04/2027 (có thể trễ 2–3 tuần) | Mới 1 sprint và có blocker bên ngoài; theo giờ đạt 91%. Nếu Sprint 2 vẫn < 70 SWP thì đề xuất khách lùi phần P2 hoặc thêm 1 BE | PM, sau Sprint 2 (12/03/2027) |
| R-02 Khách chưa chốt tháng / năm 協定 / 起算日 và danh sách tài xế có thỏa thuận lao động | #78 Q-01, #64 T-908, #65 T-909, #58 T-902 | Sprint 3–4 → M3 | Làm theo giả định PREMISE A-01, để cấu hình được | BrSE hỏi lại trong họp 01/03, hạn trả lời 05/03/2027 |
| R-09 Nguồn giờ lái thực tế (デジタコ hay sự kiện ca) chưa chốt | #79 Q-02, #60 T-904, #63 T-907 | Sprint 3 (bắt đầu 15/03) | Làm theo PREMISE A-02; nếu khách cần デジタコ thì tách thành change request | BrSE, hạn 05/03/2027 |
| R-05 Khoá / 日付逆転 khi phân bổ và xuất chạy song song | #34 T-504, #39 T-601, #77 T-1002, #80 Q-03 | Sprint 2–3 | TL tự làm T-504; test tranh chấp (S-504-4, T-1002) bắt buộc trước khi Done; chốt Q-03 trước khi code T-502 | Tech Lead; BrSE chốt Q-03 trước 01/03/2027 |
| R-08 Ngoại lệ 日付逆転 (OUT-6) chưa có spec và chưa có issue | #30 EP-05 | Go-live (không chặn M3); thiếu thì mọi ca 日付逆転 bị chặn cứng | Báo khách như change request; nếu đồng ý thì viết spec ở Sprint 2, break vào Sprint 4 hoặc sau M3 | PM + BrSE, đưa vào họp 01/03/2027 |
| R-06 Chưa có khoá API Google Maps | #50 T-802 | Sprint 4 | Dev dùng ma trận giả lập; xin khách cấp key | PM, hạn 15/03/2027 |

Sổ rủi ro đầy đủ: [`05-tasks-progress/05-risks-issues-qa/risk-register.md`](05-tasks-progress/05-risks-issues-qa/risk-register.md).
