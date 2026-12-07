# LAB-4 spec cross-review (Product B, cold-chain WMS)

- Date: 2026-12-06 · Reviewer: independent AI reviewer (Claude)
- Scope: `04-design/specs/**/*.md` + `_common/wireframes/*.html`. Did not touch: `_templates/`, `README.md`, `PREMISE.md`, `AI-report.md`, `_index.md`.
- Method: Python/grep checks (scripts in the session scratchpad), then reading only the flagged spots.
  - Every API ID checked against `api-list.md`; every `M_xx` and `BR_*` against `error-codes.md`.
  - Every relative link and image checked to resolve.
  - `table.column`, `INSERT`/`UPDATE`/`WHERE` columns checked against `COLDCHAIN_DB.md` §4.
  - `##` headings compared with the BM-50/51/52/53 templates.
  - Frontmatter `id` / `related` checked for uniqueness and dangling references.
  - Sidebar menus compared with the api-list roles.

## Counts per check

| # | Check | Found | Fixed | Reported |
|---|---|---|---|---|
| 1 | Reference integrity (API / M_xx / BR_* / links / images) | 1 | 0 | 1 |
| 2 | Shared items added recently but not reflected in specs | 23 files · 37 open questions now answerable | 37 questions marked `resolved` + inline text updated | 4 (UI not designed for new APIs) |
| 3 | Data model / enum consistency | 9 | 9 | 1 |
| 4 | Business-rule consistency | 5 | 3 | 2 |
| 5 | Role visibility (api-list ↔ role tables ↔ sidebars) | 6 | 5 (4 wireframes + 8 PNGs recaptured, OUT_2 role line) | 1 |
| 6 | Template conformance / ids / placeholders | 0 | — | — |
| 7 | Customer-constraint coverage | 8 gaps / partial | — | 8 |

**Check 1 notes.** All API IDs resolve; the regex was tuned so it does not match `SPEC-INB-001` or `FR-OUT-04`. All `M_xx` and `BR_*` resolve; `BR_DRIVER_*` and `BR_TRACE_*` are wildcards. All image paths resolve.

**Check 6 notes.** All 11 screen specs, 9 API designs and 7 technical designs keep their template `##` headings exactly. `COLDCHAIN_DB.md` adds one extra section, §5 "Ghi chú thiết kế dữ liệu", which is acceptable. The 28 frontmatter ids are unique, and every `related:` id resolves. No `{{…}}` placeholder or template comment is left.

## Findings

| Sev | File | Finding | Action |
|---|---|---|---|
| High | `outbound/technical-design/DISPATCH_ORDER_TECH.md` §4.2 | Lock order was `delivery_orders → lots → advisory`. §3 and `COLDCHAIN_DB.md` §5.4 require `delivery_orders → advisory customer×SKU → lots by lot_id`. Fixed in the steps and in the sequence diagram. | fixed |
| High | `DISPATCH_ORDER_TECH.md` §4.2 #4 | Advisory lock key was `customer‖':'‖sku`, while ALLOCATE_ORDER uses `'date-reversal:'‖customer‖':'‖sku`. Different keys mean allocation and dispatch never serialise. Aligned to the ALLOCATE key, locked in `sku_id` order. | fixed |
| High | `DISPATCH_ORDER_TECH.md` §4.2 #6 | 日付逆転 baseline was `max(expiry_date)` over all rows, "including reversal rows". §3 says: max over **non-reversed `SHIPPED`/`OPENING_BALANCE`** rows. Replaced with the same query ALLOCATE uses. | fixed |
| High | `inventory/technical-design/CHANGE_LOT_STATUS_TECH.md` (+ `LOT_DETAIL_SPEC.md`) | Scrapping a lot `DELETE`d `order_line_allocations`. The DB model is soft release (`released_at/by/reason`). Changed to `UPDATE … SET released_at`. Q2 resolved. | fixed |
| High | `ALLOCATE_ORDER_TECH.md` 4.2 #4, `DISPATCH_ORDER_TECH.md` 4.2 #3, `CHANGE_LOT_STATUS_TECH.md` 4.2 #2 | Allocation reads did not filter `released_at IS NULL`. Released allocations would count as remaining qty or be scanned at dispatch. Filter added. | fixed |
| Med | `ALLOCATE_ORDER_TECH.md` (seq. diagram + 4.2 #2) | Idempotency lookup used `order_line_allocations.order_id`, a column that does not exist. Rewritten as a JOIN with `order_lines`. | fixed |
| Med | `inbound/technical-design/RECEIVE_INBOUND_TECH.md` | `inbound_checks.check_id` → `id AS check_id`; `photo_urls` → `photo_s3_keys`; `audit_events.created_at` → `occurred_at`. | fixed |
| Med | `delivery-scheduling/technical-design/OPTIMIZE_ROUTES_TECH.md`, `ROUTE_PLANNING_SPEC.md` | A failed optimiser job went back to `draft`. The DB now has `failed` + `error_message`. Switched to `failed`. Q2 resolved. | fixed |
| Med | `DISPATCH_ORDER_TECH.md` §4.4 | INSERT now carries `attempt_id` (DB §4.24). The `shipment_history` insert now carries `event_type='SHIPPED'`, `point_id`, `dispatch_check_id`, `recorded_by`. Q1 and Q3 resolved. | fixed |
| Med | OUTBOUND_DISPATCH_SPEC, DISPATCH_ORDER_TECH, OUT_4_API | Quantity mismatch used M_27/M_03. Now `BR_QTY_MISMATCH`/M_39: event row, decision table R2, reason list. | fixed |
| Med | INBOUND_CHECK_SPEC, RECEIVE_INBOUND_TECH, INB_2_API | An invalid, closed or quarantine location used `INVALID`+M_02. Now 409 `BLOCKED` `BR_LOCATION_INVALID`/M_38. New response No 12 in INB_2 (following rows renumbered). G-ERR-1 and G-API-1 closed. | fixed |
| Med | DRIVER_SCHEDULE_SPEC | Wrong event order used `INVALID`+M_02. Now `BR_EVENT_ORDER`/M_52; format errors stay M_02. Acknowledgement now calls `DLV-10`; manual correction goes through `DLV-9`. Q2, Q3, Q5, Q6 resolved. | fixed |
| Med | ROUTE_PLANNING_SPEC | Now uses `DLV-0` (plan by date), `MST-1`/`MST-3` (vehicle/driver lists), `BR_CAPACITY_EXCEEDED`, `BR_POINT_NO_COORDINATES`, and `unassigned_orders.detail`. Q1, Q2, Q4, Q6, Q9 resolved. | fixed |
| Med | OPTIMIZE_ROUTES_TECH, VALIDATE_DRIVER_HOURS_TECH, DLV_1_API | Capacity overflow is now HARD `BR_CAPACITY_EXCEEDED`/M_49, written to `route_violations`; the ad-hoc `capacity_overflows[]` is removed. Missing coordinates use `BR_POINT_NO_COORDINATES`. Cancel goes through `DLV-7`. | fixed |
| Med | VALIDATE_DRIVER_HOURS_TECH | Force majeure now shows **raw + excluded** results per §3; publish checks still use raw. Q7 resolved. | fixed |
| Med | OUTBOUND_DISPATCH_SPEC | Vehicle list now from `MST-1`; band hint from `MST-2`; WS read access on OUT-1/OUT-2 now granted. Q1, Q2, Q3, Q5 resolved; ⚠ rows removed. | fixed |
| Med | ALARM_QUEUE_SPEC, TMP_1_API | The 202 case now reads `TMP-4`. The TMP-2 fields are in api-list. Line codes are in error-codes §4. Q2, Q4 / Q1, Q3 resolved. | fixed |
| Med | IMPORT_LOGGER_FILE_TECH §4.3 | Line codes did not match error-codes §4. Renamed: `COLUMN_COUNT`→`BAD_COLUMN_COUNT`, `FUTURE_TIMESTAMP`→`BAD_TIMESTAMP`, `VALUE_OUT_OF_RANGE`→`BAD_VALUE`, `DUPLICATE_IN_FILE`→`DUPLICATE_READING`. Q3 and Q7 resolved. | fixed (see remaining issue 1) |
| Med | ORDER_ALLOCATION_SPEC Q4, CHANGE_LOT_STATUS_TECH Q1 | Manual release API now exists (`OUT-7`). | fixed (questions) / reported (no button) |
| Med | OUT_2_API | Role line said WM only. api-list says WM; WS reads confirmed allocations; QA and AUD read only. Role line, 403 row and Q1 aligned. | fixed |
| Med | Wireframes `DASHBOARD`, `ORDER_ALLOCATION`, `INVENTORY_LIST`, `LOT_DETAIL` | Details in the sub-list below. All 8 PNGs recaptured at the original sizes: 1440×1250, 1440×2040, 1440×1130, 1440×1300 (`WF_HEIGHT`). | fixed |
| Low | INB_2, INV_3, OUT_2, OUT_3 API designs | Said "`api-conventions.md` does not exist yet". Replaced with a link. INV_3 Q2 (CSRF), INB_2 Q2 and OUT_3 Q2 (idempotency retention) resolved. | fixed |
| Low | INVENTORY_LIST_SPEC | INV-1 now has `supplier`, `expiry_type`, `page`, `sort`, and the near-expiry rule is now 7 days. Q2 resolved; Q1 text updated. The filters themselves are not drawn yet. | fixed / reported |
| Low | `README.md` line 15 | Links `./AI-report.md`, which does not exist. README is out of my edit scope. | reported |

Wireframe menu changes:
- WM menus were missing items the api-list allows them: "Cảnh báo nhiệt" in ORDER_ALLOCATION (TMP-2 allows WM), "Kiểm xuất" in DASHBOARD (OUT-4 allows WM).
- The QA menu in INVENTORY_LIST and LOT_DETAIL showed "Kiểm hàng nhập", "Đơn xuất & phân bổ" and "Kiểm xuất". QA may call none of the APIs behind them (INB-1/2, OUT-1, OUT-4).
- Labels normalised: "Tồn kho & cách ly" → "Tồn kho", "Lịch sử giao hàng" → "Lịch sử giao".
- Canonical order: WM = Tổng quan, Kiểm hàng nhập, Tồn kho, Đơn xuất & phân bổ, Kiểm xuất, Cảnh báo nhiệt, Lịch sử giao. QA = Tổng quan, Tồn kho, Cảnh báo nhiệt, Lịch sử giao (same as ALARM_QUEUE).

These rules were checked and agree everywhere:
- 3 bands with inclusive bounds.
- USE_BY: `expiry ≤ requested_date` blocks.
- Delivery window uses `floor`.
- D2 exclusion order.
- Quantity deducted at allocation only.
- R_* hour thresholds: VALIDATE, ROUTE_PLANNING, DRIVER_SCHEDULE and error-codes match §3.
- `review_due_at = processed_at + 15'`.
- Enum values (lot / order / route_plans / dispatch result / alarm decision / event types) match the DB.

## Remaining substantive issues for the Tech Lead

1. **CSV line rules disagree with error-codes §4.** I did not change thresholds.
   - Measuring range: §4 says -50…60 °C; IMPORT_LOGGER_FILE_TECH says -60…60 °C.
   - `NO_BAND_VERSION` has no §4 code.
   - §4 `DUPLICATE_READING` means "already in the DB". The tech design counts DB duplicates as `rows_duplicate` (not an error), and I mapped in-file duplicates to `DUPLICATE_READING`.
   - Pick one range and decide whether DB duplicates count as rejected lines.
2. **Near-expiry colour.** §3 says highlight yellow; INVENTORY_LIST spec and wireframe use red.
3. **ORDER_ALLOCATION role table** says QA and AUD get 403. api-list gives them read-only OUT-2, but OUT-1 does not list them, so they have no way in. Decide whether QA/AUD get a read-only view of this screen.
4. **New APIs with no UI yet.** Each needs spec items, a wireframe and recaptured PNGs:
   - `OUT-7` release button: ORDER_ALLOCATION.
   - `DLV-7` cancel button: ROUTE_PLANNING.
   - `DLV-8` force-majeure button: DRIVER_SCHEDULE. F8 is outside LAB-4.
   - INV-1 supplier / expiry-type filters: INVENTORY_LIST.
   - The `OUT-6` 日付逆転 exception approval screen. OUT-6 also has no BM-52.
5. **TMP-4 polling interval** is not defined. ALARM_QUEUE now says "chu kỳ do Tech Lead chốt".
6. **"Not enough vehicle/hour capacity within solve time"** (unassigned reason ⑤) still has no reason code.
7. **`R_ANNUAL_BINDING` / `R_OVERTIME_ANNUAL`** have no reason or message codes. This is deliberate in v0.1 but must be confirmed with the customer.
8. **Please review my fixes in the safety-critical area** (concurrency, 日付逆転):
   - DISPATCH lock order, advisory key and baseline.
   - Soft release of allocations.
   - The INV-2 `open_allocations` read must also filter `released_at IS NULL`; INV-2 has no BM-52 to carry this.
9. **Function-list coverage gaps.** No spec covers:
   - **B1**: creating appointments and the duplicate-reference warning. Only reading via INB-1 exists.
   - **D1**: manual order entry, ERP file import, master/duplicate errors. Only listing exists.
   - **E2**: logger device management. Only the DB table exists.
   - **F1**: the ADM screen/API to maintain `driving_rule_versions`. Validator and DB are covered.

   Partially covered:
   - **D3**: reversing shipment history with an approver. DB only.
   - **D4**: exception approval flow.
   - **D6**: delivery slip and product temperature (OUTBOUND_DISPATCH Q4, Q6).
   - **B2**: partial accept/reject by quantity (INBOUND_CHECK Q1).

   Covered as required:
   - A1 (OIDC + MFA + 8 roles + shared-device lock).
   - B3 rice/beef traceability (`BR_TRACE_*`).
   - C1, C3, C4.
   - HACCP alarm review E4.
   - 2024 driver-hour rules in OPTIMIZE/VALIDATE.

**Status:** DONE_WITH_CONCERNS
**Summary:**
- No broken API, message or reason references.
- 37 open questions closed against the new shared items, across 23 files.
- 9 data-model mismatches fixed.
- 3 safety-critical consistency bugs fixed in DISPATCH_ORDER_TECH: lock order, advisory key, 日付逆転 baseline. Allocation soft release fixed as well.
- 4 wireframe menus fixed and 8 PNGs recaptured.
**Concerns/Blockers:**
- CSV range / code conflict and near-expiry colour (business rules, not changed).
- QA/AUD access to ORDER_ALLOCATION.
- UI missing for OUT-7, DLV-7, INV-1 filters and OUT-6.
- Function-list gaps: B1, D1, E2, F1 admin.
- `README.md` links a missing `AI-report.md`.
- Concurrency fixes need Tech Lead sign-off.
