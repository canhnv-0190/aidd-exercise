---
id: SPEC-AUTH-001
title: Màn hình đăng nhập (SSO công ty)
type: ui
screen_id: LOGIN
feature: auth
feature_id: A1
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-DASH-001, SPEC-INB-001]
---

# LOGIN — Màn hình đăng nhập (SSO công ty)

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list A1, RFP IF-IDP-01 / NFR-SEC-01 / NFR-SEC-02; thay form email + mật khẩu của prototype LAB-2 bằng OIDC | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [LOGIN.html — wireframe desktop 1440](../../_common/wireframes/LOGIN.html) (mở `?clean` để ẩn huy hiệu)

![LOGIN layout](./assets/LOGIN_layout.png)

![LOGIN annotated](./assets/LOGIN_annotated.png)

> Bên trái là bố cục mặc định; bên phải là 6 trạng thái của vùng thông báo `B-1` và nút `B-2` (đang chuyển hướng, phiên hết hạn / máy dùng chung bị khoá, chưa cấp quyền, IdP lỗi, thiếu MFA, đã có phiên). Màn hình không có modal.

---

## 3. Description

Điểm vào duy nhất của hệ thống cho mọi vai trò (`ADM`, `WM`, `WS`, `QA`, `DSP`, `DRV`, `CS`, `AUD`). Người dùng **không** nhập email / mật khẩu tại hệ thống kho: bấm một nút để chuyển sang trang đăng nhập của IdP công ty (OIDC + PKCE, Cognito làm broker). IdP xác thực (kèm MFA cho vai trò đặc quyền), trả về `AUTH-2`; máy chủ đối chiếu `users.idp_subject`, `users.is_active`, `user_roles` rồi phát cookie phiên HttpOnly.

- Thành công → về URL đích đã giữ (common-spec §2), không có thì: `DRV` → `DRIVER_SCHEDULE`; vai trò khác → `DASHBOARD`.
- Thất bại → quay lại chính màn hình này với tham số `?error=` để hiện thông báo ở `B-1`.
- Màn hình cũng là đích khi phiên hết hạn (API trả 401) hoặc máy dùng chung bị khoá sau 5 phút không thao tác.

**Khác với prototype LAB-2:** prototype dùng form email + mật khẩu (`POST /api/auth/login`, Supabase Auth). Bản thiết kế thật bỏ form đó theo A1 / IF-IDP-01; luồng chuyển hướng + cookie HttpOnly + middleware chặn trang khi chưa đăng nhập (`src/proxy.ts`) đã chạy được ở prototype và giữ nguyên ý tưởng.

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `A-2`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Khối thương hiệu** | | | |
| 1.0 | Logo công ty | Image | - | Trang trí, có `alt` "Kho lạnh Yuki" |
| 2.0 | Tên hệ thống "Kho lạnh Yuki — Quản lý kho 3 dải nhiệt" | Label | - | Đổi theo ngôn ngữ `C-1` |
| 3.0 | Phụ đề "ユキ低温物流 倉庫管理システム · 常温 / 冷蔵 / 冷凍" | Label | - | Thuật ngữ Nhật giữ nguyên ở cả hai ngôn ngữ |
| **B** | **Khối đăng nhập** | | | |
| 1.0 | Vùng thông báo | Label | - | Ẩn khi không có lỗi. Hiện `M_04` (vàng) / `M_05` / `M_09` (đỏ) theo `?error=` hoặc `?reason=`, xem mục 5 |
| 2.0 | Nút "Đăng nhập bằng tài khoản công ty" | Button | - | Cao ≥ 48px. Khi đang chuyển hướng: spinner + chữ "Đang chuyển sang trang đăng nhập công ty…", vô hiệu hoá. Ở ca lỗi đổi chữ thành "Thử lại" / "Đăng nhập bằng tài khoản khác" / "Đăng nhập lại" |
| 3.0 | Hướng dẫn "Bạn sẽ được chuyển sang trang đăng nhập của công ty (SSO). Quản trị viên, QA và quản lý kho cần xác thực 2 lớp (MFA)." | Label | - | Danh sách vai trò cần MFA chờ xác nhận (Q2 mục 6) |
| 4.0 | Ghi chú máy dùng chung "Máy dùng chung trong kho: phiên tự khoá sau 5 phút không thao tác. Hết ca hãy bấm Đăng xuất." | Label | - | Luôn hiện (A1: máy dùng chung phiên ngắn, tự khoá) |
| **C** | **Chân trang** | | | |
| 1.0 | Chọn ngôn ngữ `日本語` / `Tiếng Việt` | Button | - | Toggle 2 nút; mặc định theo `Accept-Language`, lưu lựa chọn ở cookie `lang` (không phải dữ liệu nhạy cảm) |
| 2.0 | Dòng "Không đăng nhập được? Liên hệ quản trị hệ thống (ADM) của kho — máy lẻ {số}" | Label | - | Chữ tĩnh, số máy lẻ lấy từ cấu hình môi trường. Không phải liên kết |
| 3.0 | Phiên bản + môi trường "v0.1.0 · STG" | Label | - | Ẩn tên môi trường ở `prod` |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

Màn hình **không có ô nhập liệu** nên không có dòng validation cho người dùng. Hai tham số URL được máy chủ / client kiểm trước khi dùng:

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| B-2 (`return_to`) | String (đường dẫn) | 1 | 512 | `/` | Chỉ nhận đường dẫn tương đối cùng origin, bắt đầu bằng `/` và **không** bắt đầu bằng `//`; sai → bỏ qua, dùng mặc định theo vai trò. Không sinh thông báo (chống open redirect) |
| B-1 (`error`, `reason`) | Enum | - | - | *(trống)* | `error` ∈ {`not_provisioned`, `inactive`, `mfa_required`, `idp_unavailable`, `state_invalid`}; `reason` ∈ {`session_expired`, `idle_locked`}. Giá trị lạ → không hiện gì |

> Cố ý không validate: không có email / mật khẩu ở màn hình này — chính sách mật khẩu, khoá tài khoản sau N lần sai, MFA đều do IdP công ty sở hữu.

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| B-2 | API | `AUTH-1` | `GET /api/v1/auth/oidc/authorize` | `return_to` | Điều hướng trình duyệt (full page), không gọi bằng `fetch`. Máy chủ sinh `state`, `nonce`, `code_verifier` (PKCE), lưu ở cookie tạm HttpOnly 10 phút rồi 302 sang IdP |
| B-1 | API | `AUTH-2` | `GET /api/v1/auth/oidc/callback` | `code`, `state` → kết quả `error` | IdP gọi về; thành công: `Set-Cookie` phiên + 302 tới `return_to`; thất bại: 302 về `/login?error=…` |
| - | API | `AUTH-4` | `GET /api/v1/me` | — | Gọi khi mở màn hình để biết đã có phiên chưa; 200 → chuyển trang, 401 → hiển thị form |
| C-1 | Cookie | — | — | `lang` | `ja` / `vi` |

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | - | Mở màn hình | 1. Gọi `AUTH-4`<br>2. 200 → chuyển tới `return_to` hợp lệ, không có thì `DRV` → `DRIVER_SCHEDULE`, vai trò khác → `DASHBOARD`<br>3. 401 → hiển thị màn hình, `B-1` theo tham số URL, `B-2` bấm được | Ca "đã có phiên" (trạng thái ⑥ ở wireframe) |
| B-1 | URL có `reason=session_expired` | Mở màn hình | `B-1` hiện `M_04` (khung vàng) | Do common-spec: API trả 401 → về LOGIN |
| B-1 | URL có `reason=idle_locked` | Mở màn hình | `B-1` hiện `M_04` kèm dòng phụ "Lý do: không thao tác 5 phút trên máy dùng chung." | Khoá phiên WS theo common-spec §2 |
| **Standard Process（通常処理）** | | | | |
| B-2 | - | Bấm nút | 1. Vô hiệu hoá `B-2`, hiện spinner<br>2. Điều hướng trình duyệt tới `AUTH-1` kèm `return_to` (lấy từ URL hiện tại)<br>3. IdP hiển thị trang đăng nhập công ty (và MFA nếu cần) | Không gửi dữ liệu cá nhân nào từ màn hình này |
| - | Người dùng đăng nhập thành công ở IdP | IdP chuyển về `AUTH-2` | 1. Máy chủ đổi `code` lấy token, kiểm `state`, `nonce`, chữ ký<br>2. Tra `users` theo `idp_subject` (sub của IdP) và `is_active = true`, nạp `user_roles`<br>3. Tạo phiên, `Set-Cookie` HttpOnly · Secure · SameSite=Lax<br>4. Ghi `audit_events` (`action = LOGIN_SUCCEEDED`)<br>5. 302 tới `return_to` | Phiên WS: khoá sau 5 phút không thao tác. Thời lượng phiên vai trò khác: Q3 |
| C-1 | - | Bấm `日本語` hoặc `Tiếng Việt` | Đổi toàn bộ nhãn màn hình sang ngôn ngữ chọn, lưu cookie `lang` | Không tải lại trang |
| **Error Handling（エラー制御）** | | | | |
| B-1 | Quay về từ `AUTH-2` | `error=not_provisioned` (sub IdP không có trong `users`) | `B-1` hiện `M_05` khung đỏ kèm dòng phụ "Tài khoản công ty {email} chưa được đăng ký trong hệ thống kho. Liên hệ ADM."; `B-2` đổi chữ "Đăng nhập bằng tài khoản khác" | Ghi `audit_events` `LOGIN_DENIED`. Không tự tạo người dùng (A2: ADM cấp tài khoản) |
| B-1 | Quay về từ `AUTH-2` | `error=inactive` (`users.is_active = false` hoặc không có vai trò nào) | Như ca trên, dòng phụ "…đã bị ngừng." | |
| B-1 | Quay về từ `AUTH-2` | `error=mfa_required` (vai trò đặc quyền nhưng token không có `amr` chứa MFA) | `B-1` hiện `M_05`, dòng phụ "Vai trò {role} yêu cầu MFA…"; `B-2` đổi chữ "Đăng nhập lại" | NFR-SEC-01. Vai trò nào đặc quyền: Q2 |
| B-1 | Quay về từ `AUTH-2` hoặc lỗi khi gọi `AUTH-1` | `error=idp_unavailable` (IdP / Cognito lỗi hoặc quá 10 giây) | `B-1` hiện `M_09` với `{service}` = "đăng nhập công ty (IdP)" và mã tham chiếu (correlation ID); `B-2` đổi chữ "Thử lại" | `EXTERNAL_UNAVAILABLE` 502 |
| B-1 | Quay về từ `AUTH-2` | `error=state_invalid` (state / nonce sai hoặc cookie tạm quá 10 phút) | `B-1` hiện `M_04` | Thường do để trang IdP quá lâu hoặc mở 2 tab |
| B-2 | - | Người dùng huỷ ở trang IdP (`error=access_denied` từ IdP) | Về LOGIN, không hiện thông báo | |

> Mã message tra ở [`error-codes.md`](../../_common/error-codes.md). Event chung (401, 403, 5xx, khoá máy dùng chung) ở [`common-spec.md`](../../_common/common-spec.md), không lặp lại.

---

## 6. Other Notes

**Truy vết yêu cầu**

| Nguồn | Nội dung | Thể hiện ở màn hình |
|---|---|---|
| Function list **A1** | SSO OIDC với IdP công ty; MFA vai trò đặc quyền; 8 vai trò; máy dùng chung phiên ngắn, tự khoá | Toàn bộ màn hình; `B-3`, `B-4`, các ca lỗi mục 5 |
| RFP **IF-IDP-01** | OIDC với IdP công ty | `AUTH-1` / `AUTH-2` |
| RFP **NFR-SEC-01** | SSO, MFA vai trò đặc quyền | ca `mfa_required` |
| RFP **NFR-SEC-02** | RBAC tối thiểu quyền | Vai trò nạp từ `user_roles`, không lấy từ claim IdP |
| RFP **NFR-AUD-01** / function **G3** | Sự kiện đăng nhập ghi vào audit chỉ ghi thêm | `audit_events` `LOGIN_SUCCEEDED` / `LOGIN_DENIED` |
| RFP **NFR-LOC-01** / NFR | Giao diện tiếng Nhật + tiếng Việt | `C-1` |

**Bảng hiển thị theo vai trò**

Màn hình công khai (chưa đăng nhập nên chưa biết vai trò) — mọi người thấy cùng một bố cục. Khác biệt chỉ ở thông báo và đích chuyển hướng:

| Vai trò | Thấy `A`, `B-2`, `B-3`, `B-4`, `C` | Ca `mfa_required` có thể xảy ra | Đích sau đăng nhập (khi không có `return_to`) |
|---|---|---|---|
| ADM | Có | Có (đề xuất) | `DASHBOARD` (thẻ G-2, không có số liệu) |
| WM | Có | Có (đề xuất) | `DASHBOARD` |
| QA | Có | Có (đề xuất) | `DASHBOARD` |
| WS | Có | Không | `DASHBOARD`; máy dùng chung khoá sau 5 phút |
| DSP | Có | Không | `DASHBOARD` |
| DRV | Có | Không | `DRIVER_SCHEDULE` (thiết bị quản lý) |
| CS | Có | Không | `DASHBOARD` (thẻ G-2) |
| AUD | Có | Không | `DASHBOARD` (thẻ G-2) |

Không vai trò nào **sửa** được dữ liệu trên màn hình này.

**Tiền đề và ranh giới**

- Tài khoản do ADM cấp trong `users` / `user_roles` (A2). Đăng nhập lần đầu **không** tự tạo người dùng.
- Vai trò lấy từ `user_roles` của hệ thống, **không** từ group của IdP — để tách quản trị IdP khỏi RBAC nghiệp vụ.
- Token IdP không lưu ở trình duyệt; client chỉ có cookie phiên HttpOnly (không đọc được bằng JS, không ghi `localStorage`).
- Màn hình không đếm số lần sai, không biết tài khoản IdP bị khoá — IdP xử lý.

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | IdP công ty là gì (Entra ID / Google Workspace / khác)? WS thời vụ và tài xế có tài khoản công ty không? Nếu không, cần cách đăng nhập thay thế (qa.md #11) | Toàn màn hình, A2 | Khách (qua BrSE) | 2026-12-18 | open |
| Q2 | "Vai trò đặc quyền" bắt buộc MFA gồm những vai trò nào? Đề xuất: ADM, QA, WM | `B-3`, ca `mfa_required` | Khách | 2026-12-18 | open |
| Q3 | Thời lượng phiên của vai trò không dùng máy chung (đề xuất 8 giờ = 1 ca) | Event `AUTH-2` | Khách / Tech Lead | 2026-12-18 | open |
| Q4 | Số máy lẻ / kênh hỗ trợ hiển thị ở `C-2` | `C-2` | Khách | 2026-12-18 | open |
