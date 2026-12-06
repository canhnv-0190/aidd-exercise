-- Mock data based on the RFP fixtures (R-01 layout, R-02 12 SKUs, R-04 agreements, R-06 edge cases).
-- Dates are relative to the day the seed runs, so the demo cases stay valid. Not real business data.
truncate alarms, temperature_readings, logger_uploads, dispatch_checks, shipment_history, order_lines, delivery_orders,
  inbound_checks, lot_events, lots, inbound_lines, inbound_appointments, customer_sku_agreements, skus, customers,
  suppliers, logger_devices, temperature_bands restart identity cascade;

insert into temperature_bands values ('AMBIENT', 'Thường (15–25°C)', 15, 25), ('CHILLED', 'Lạnh (0–5°C)', 0, 5),
  ('FROZEN', 'Đông (≤ -18°C)', null, -18);

insert into skus values
 ('AMB-001', '新潟県産包装精米5kg', 'Gạo Niigata 5kg', 'bag', 'AMBIENT', 'BEST_BEFORE', 'rice'),
 ('AMB-002', '玄米せんべい12枚', 'Bánh gạo lứt 12 cái', 'pack', 'AMBIENT', 'BEST_BEFORE', 'internal'),
 ('AMB-003', 'レトルト野菜カレー200g', 'Cà ri rau đóng túi 200g', 'pouch', 'AMBIENT', 'BEST_BEFORE', 'internal'),
 ('AMB-004', 'ほうじ茶ティーバッグ20包', 'Trà hōji túi lọc 20 gói', 'box', 'AMBIENT', 'BEST_BEFORE', 'internal'),
 ('CHI-001', '国産牛スライス200g', 'Bò Nhật thái lát 200g', 'tray', 'CHILLED', 'USE_BY', 'beef'),
 ('CHI-002', 'プレーンヨーグルト400g', 'Sữa chua không đường 400g', 'cup', 'CHILLED', 'BEST_BEFORE', 'internal'),
 ('CHI-003', '絹ごし豆腐300g', 'Đậu phụ non 300g', 'pack', 'CHILLED', 'USE_BY', 'internal'),
 ('CHI-004', 'カットサラダ150g', 'Salad cắt sẵn 150g', 'bag', 'CHILLED', 'USE_BY', 'internal'),
 ('FRO-001', '冷凍えび餃子12個', 'Há cảo tôm đông lạnh 12 cái', 'bag', 'FROZEN', 'BEST_BEFORE', 'internal'),
 ('FRO-002', 'バニラアイス120ml', 'Kem vani 120ml', 'cup', 'FROZEN', 'BEST_BEFORE', 'internal'),
 ('FRO-003', '冷凍うどん5食', 'Mì udon đông lạnh 5 phần', 'bag', 'FROZEN', 'BEST_BEFORE', 'internal'),
 ('FRO-004', '冷凍枝豆400g', 'Đậu nành Nhật đông lạnh 400g', 'bag', 'FROZEN', 'BEST_BEFORE', 'internal');

insert into customers values ('CUS-001', 'Siêu thị Sakura (mock)'), ('CUS-002', 'Chuỗi Midori Mart (mock)'),
  ('CUS-003', 'Cửa hàng Hikari (mock)'), ('CUS-004', 'Siêu thị Aoba (mock)'), ('CUS-005', 'Minimart Tsubaki (mock)');
insert into suppliers values ('SUP-001', 'Nông sản Niigata (mock)'), ('SUP-002', 'Thịt bò Kyushu (mock)'),
  ('SUP-003', 'Sữa Hokkaido (mock)'), ('SUP-004', 'Thực phẩm đông lạnh Kanto (mock)');

insert into customer_sku_agreements values
 ('AGR-001','CUS-001','AMB-001','AT_DOOR','ONE_THIRD'), ('AGR-002','CUS-001','CHI-001','AT_DOOR','ONE_HALF'),
 ('AGR-003','CUS-001','FRO-001','AT_DOOR','LABEL_DATE_ONLY'), ('AGR-004','CUS-002','AMB-002','ON_TRUCK','ONE_THIRD'),
 ('AGR-005','CUS-002','CHI-003','ON_TRUCK','ONE_HALF'), ('AGR-006','CUS-002','FRO-002','ON_TRUCK','LABEL_DATE_ONLY'),
 ('AGR-007','CUS-003','CHI-002','AT_DOOR','ONE_HALF'), ('AGR-008','CUS-003','CHI-004','AT_DOOR',null),
 ('AGR-009','CUS-003','FRO-003','AT_DOOR','LABEL_DATE_ONLY'), ('AGR-010','CUS-004','AMB-003','ON_TRUCK','ONE_THIRD'),
 ('AGR-011','CUS-004','CHI-001','ON_TRUCK','ONE_HALF'), ('AGR-012','CUS-004','FRO-004','ON_TRUCK','LABEL_DATE_ONLY'),
 ('AGR-013','CUS-005','AMB-004','AT_DOOR','ONE_THIRD'), ('AGR-014','CUS-005','CHI-002','AT_DOOR',null),
 ('AGR-015','CUS-005','FRO-001','AT_DOOR','LABEL_DATE_ONLY');

insert into logger_devices values ('DL-A01','AMBIENT','Khu A'), ('DL-C01','CHILLED','Khu C'), ('DL-F01','FROZEN','Khu F');

-- lots: (id, sku, supplier, supplier lot, production offset, expiry offset, qty, location, status, rice origin, beef id)
insert into lots (lot_id, sku_id, supplier_id, supplier_lot, production_date, expiry_date, received_at, qty_received,
                  qty_available, location, status, rice_origin, beef_individual_id)
select v.lot, v.sku, v.sup, v.slot, current_date + v.p, current_date + v.e, now() - make_interval(days => v.r), v.q, v.q,
       v.loc, v.st, v.rice, v.beef
from (values
 ('LOT-AMB001-A','AMB-001','SUP-001','N-2611',-20,160,18,120,'A-01-01','available','Niigata, Uonuma',null),
 ('LOT-AMB001-B','AMB-001','SUP-001','N-2612',-5,175,4,80,'A-01-02','available','Niigata, Sado',null),
 ('LOT-AMB003-A','AMB-003','SUP-004','K-3301',-60,300,30,200,'A-02-01','available',null,null),
 ('LOT-CHI001-A','CHI-001','SUP-002','B-0412',-2,4,1,40,'C-01-01','available',null,'1234567890'),
 ('LOT-CHI001-B','CHI-001','SUP-002','B-0413',-1,1,1,30,'C-01-02','available',null,'2345678901'),
 ('LOT-CHI002-0','CHI-002','SUP-003','H-7650',-6,15,9,0,'C-02-09','available',null,null),
 ('LOT-CHI002-A','CHI-002','SUP-003','H-7701',-8,13,6,60,'C-02-01','available',null,null),
 ('LOT-CHI002-B','CHI-002','SUP-003','H-7702',-2,20,1,60,'C-02-02','available',null,null),
 ('LOT-CHI003-A','CHI-003','SUP-003','H-8801',-3,2,2,50,'C-03-01','available',null,null),
 ('LOT-CHI003-Q','CHI-003','SUP-003','H-8802',-1,5,1,40,'C-Q-01','quarantine',null,null),
 ('LOT-CHI004-A','CHI-004','SUP-003','H-9901',-1,3,1,50,'C-03-02','available',null,null),
 ('LOT-FRO001-A','FRO-001','SUP-004','K-1101',-90,270,40,300,'F-01-01','available',null,null),
 ('LOT-FRO002-A','FRO-002','SUP-004','K-2201',-30,330,20,250,'F-02-01','available',null,null),
 ('LOT-FRO002-B','FRO-002','SUP-004','K-2202',-120,240,60,100,'F-02-02','available',null,null)
) as v(lot, sku, sup, slot, p, e, r, q, loc, st, rice, beef);

-- Delivery history (R-06): CUS-003 already received CHI-002 expiring +15 (lot CHI002-0, now used up),
-- so LOT-CHI002-A (+13) is blocked for CUS-003. CUS-002 received FRO002-A (+330), so FRO002-B (+240) is blocked for it.
insert into shipment_history (customer_id, sku_id, lot_id, expiry_date, qty, completed_at) values
 ('CUS-003','CHI-002','LOT-CHI002-0', current_date + 15, 24, now() - interval '3 days'),
 ('CUS-002','FRO-002','LOT-FRO002-A', current_date + 330, 50, now() - interval '20 days'),
 ('CUS-001','AMB-001','LOT-AMB001-A', current_date + 160, 30, now() - interval '10 days');

insert into delivery_orders values ('ORD-1001','CUS-003',current_date + 1,'created'), ('ORD-1002','CUS-001',current_date + 1,'created'),
  ('ORD-1003','CUS-002',current_date + 1,'created'), ('ORD-1004','CUS-003',current_date + 1,'created'),
  ('ORD-1005','CUS-004',current_date,'created');
insert into order_lines (line_id, order_id, sku_id, qty) values ('OL-1001-1','ORD-1001','CHI-002',20),
  ('OL-1002-1','ORD-1002','AMB-001',40), ('OL-1003-1','ORD-1003','FRO-002',30), ('OL-1004-1','ORD-1004','CHI-004',10),
  ('OL-1005-1','ORD-1005','CHI-001',12), ('OL-1005-2','ORD-1005','AMB-003',10);

insert into inbound_appointments values ('APT-01','SUP-003', now() + interval '1 hour','CHILLED'),
  ('APT-02','SUP-002', now() + interval '2 hours','CHILLED'), ('APT-03','SUP-001', now() + interval '3 hours','AMBIENT'),
  ('APT-04','SUP-004', now() + interval '4 hours','FROZEN');
insert into inbound_lines (line_id, appointment_id, sku_id, expected_qty) values ('IL-01-1','APT-01','CHI-003',60),
  ('IL-01-2','APT-01','CHI-002',80), ('IL-02-1','APT-02','CHI-001',30), ('IL-03-1','APT-03','AMB-001',100),
  ('IL-04-1','APT-04','FRO-003',120);
