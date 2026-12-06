"""Infra Diagram sheet: AWS architecture drawn as cell blocks (editable directly in Excel)."""
from openpyxl.styles import Font

from .sheet_styles import arrow, box, region, style_row, title, widths

USER, EDGE, APP, DATA, EXT, OPS = "FCE4D6", "BDD7EE", "C6E0B4", "FFE699", "EDEDED", "D9D2E9"

# (top row, left col, height, width, text, colour)
NODES = [
    (4, 2, 2, 2, "Người dùng văn phòng\n(Web – PC)", USER),
    (4, 5, 2, 2, "NV kho / tài xế\n(Mobile web – PWA)", USER),
    (4, 9, 2, 2, "ERP · Datalogger\n(file CSV)", USER),
    (7, 2, 2, 5, "Route 53 → CloudFront + AWS WAF  (HTTPS, ACM)", EDGE),
    (7, 9, 2, 2, "SFTP – Transfer Family\n+ upload CSV logger", EDGE),
    (10, 2, 2, 2, "S3 – FE tĩnh\n(Next.js build)", EDGE),
    (10, 5, 2, 2, "Application\nLoad Balancer", EDGE),
    (10, 9, 2, 2, "S3 – file nhận\n(hash SHA-256)", EDGE),
    (15, 2, 2, 2, "Optimizer\nPython + OR-Tools", APP),
    (15, 5, 2, 2, "API – NestJS\nREST + WebSocket", APP),
    (15, 9, 2, 2, "Worker – BullMQ\nimport CSV, cảnh báo, PDF", APP),
    (19, 2, 2, 2, "ElastiCache Redis\n(queue, cache)", DATA),
    (19, 5, 2, 2, "RDS PostgreSQL 16\nMulti-AZ ở prod", DATA),
    (19, 9, 2, 2, "S3 – file\nphiếu giao, sổ HACCP", DATA),
    (4, 13, 2, 2, "Google Maps\nRoutes API", EXT),
    (7, 13, 2, 2, "IdP công ty (OIDC)\n+ mail relay", EXT),
    (10, 13, 2, 2, "Secrets Manager\n(khóa, mật khẩu DB)", OPS),
    (13, 13, 2, 2, "CloudWatch + Sentry\nlog, metric, alarm", OPS),
    (16, 13, 3, 2, "GitHub Actions\n→ ECR → ECS\n(Terraform IaC)", OPS),
]
# (row, col, symbol, span)
ARROWS = [
    (6, 2, "▼", 5), (6, 9, "▼", 2), (9, 2, "▼", 2), (9, 5, "▼", 2), (9, 9, "▼", 2),
    (14, 5, "▼", 2), (14, 9, "▼", 2), (16, 4, "◀▶", 1), (16, 7, "◀──▶", 2),
    (18, 2, "▼", 2), (18, 5, "▼", 2), (18, 9, "▼", 2), (5, 12, "◀", 1), (8, 12, "◀", 1),
]
ENVIRONMENTS = [
    ("dev", "1 AZ; ECS 1 task / service; RDS db.t4g.small single-AZ", "Phát triển, tự động deploy từ nhánh develop"),
    ("test", "Giống prod thu nhỏ; RDS single-AZ", "QA, load test, rehearsal chuyển đổi"),
    ("uat", "Giống prod thu nhỏ; dữ liệu che (masked)", "UAT 6 tuần, đào tạo"),
    ("prod", "2 AZ; ECS 2 task / service; RDS Multi-AZ; PITR, RTO 4h / RPO 15 phút", "Vận hành thật, deploy khi duyệt release"),
]


def write_infra_diagram(wb):
    ws = wb.create_sheet("Infra Diagram")
    title(ws, "Sơ đồ kiến trúc hạ tầng – AWS ap-northeast-1 (Tokyo)", "Vẽ bằng ô Excel, có thể sửa trực tiếp. Bản Mermaid sẽ làm ở giai đoạn 04-design.")
    region(ws, 13, 2, 21, 10, "VPC – private subnet (2 AZ) · ECS Fargate", "F2F2F2")
    ws.cell(row=3, column=13, value="Dịch vụ ngoài / vận hành").font = Font(bold=True, italic=True)
    for top, left, h, w, text, color in NODES:
        box(ws, top, left, h, w, text, color)
    for row, col, symbol, span in ARROWS:
        arrow(ws, row, col, symbol, span)

    r = 24
    for i, (env, conf, purpose) in enumerate([("Môi trường", "Cấu hình", "Mục đích")] + ENVIRONMENTS, start=r + 1):
        ws.cell(row=i, column=2, value=env)
        ws.cell(row=i, column=3, value=conf)
        ws.cell(row=i, column=7, value=purpose)
        style_row(ws, i, 2, 10)
        ws.merge_cells(start_row=i, start_column=3, end_row=i, end_column=6)
        ws.merge_cells(start_row=i, start_column=7, end_row=i, end_column=10)
        ws.row_dimensions[i].height = 30
    for c in (2, 3, 7):
        ws.cell(row=r + 1, column=c).font = Font(bold=True)
    legend = [(USER, "Người dùng / thiết bị"), (EDGE, "Cửa vào"), (APP, "Ứng dụng (ECS)"), (DATA, "Dữ liệu"),
              (EXT, "Dịch vụ ngoài"), (OPS, "Vận hành")]
    r += 7
    ws.cell(row=r, column=2, value="Chú thích").font = Font(bold=True)
    for i, (color, text) in enumerate(legend):
        box(ws, r + 1, 2 + i * 2, 1, 2, text, color, bold=False)
    widths(ws, {"A": 2, "B": 16, "C": 16, "D": 4, "E": 16, "F": 16, "G": 4, "H": 4, "I": 16, "J": 16, "K": 2,
                "L": 4, "M": 16, "N": 16})
    return ws
