import os, re, glob
root = os.getcwd()
def fm(p):
    s = open(p).read().split('---')[1]
    d = {}
    for line in s.splitlines():
        m = re.match(r'^(\w+):\s*(.*)$', line)
        if m: d[m.group(1)] = m.group(2).strip().strip('"')
    return d
rows = []
for p in sorted(glob.glob('*/*/*.md') + glob.glob('system-design/*/*/*.md') + glob.glob('system-design/*/*.md')):
    if p.startswith(('_templates', '_common')) or p.endswith(('_index.md', 'README.md')): continue
    d = fm(p); parts = p.split('/')
    kind = 'SPEC' if p.endswith('_SPEC.md') else 'TECH' if p.endswith('_TECH.md') else 'API' if p.endswith('_API.md') else 'DB'
    feature = parts[0] if parts[0] != 'system-design' else (parts[2] if len(parts) == 4 else 'Dùng chung')
    rows.append(dict(id=d.get('id'), title=d.get('title'), feature=feature, kind=kind, version=d.get('version'), updated=d.get('updated'), path=p))
def table(rs, base):
    out = ['| ID | Tên tài liệu | Feature | Loại | Version | Updated | Link |', '|---|---|---|---|---|---|---|']
    for r in rs:
        out.append(f"| {r['id']} | {r['title']} | {r['feature']} | {r['kind']} | {r['version']} | {r['updated']} | [{os.path.basename(r['path'])}]({os.path.relpath(r['path'], base)}) |")
    return '\n'.join(out)
hdr = '> Sinh tự động từ frontmatter bằng `python3 _common/build-spec-indexes.py` (chạy từ thư mục `specs/`). Tất cả đang là bản nháp AI, chưa có khách duyệt.\n'
st = [r for r in rows if r['kind'] in ('SPEC', 'TECH')]
open('_index.md', 'w').write(f"# Index — spec theo feature\n\n{hdr}\n{len(st)} tài liệu — {sum(r['kind']=='SPEC' for r in st)} screen specification · {sum(r['kind']=='TECH' for r in st)} technical design\n\n" + table(st, '.') +
  "\n\nThiết kế hệ thống: [database-design/_index.md](./system-design/database-design/_index.md) · [api-design/_index.md](./system-design/api-design/_index.md) · [_common/COLDCHAIN_DESIGN.md](./_common/COLDCHAIN_DESIGN.md)\n")
for t, k in (('database-design', 'DB'), ('api-design', 'API')):
    rs = [r for r in rows if r['kind'] == k]; base = f'system-design/{t}'
    open(f'{base}/_index.md', 'w').write(f"# Index — {t}\n\n{hdr}\n{len(rs)} tài liệu\n\n" + table(rs, base) + '\n')
feats = {'auth': 'Đăng nhập (A1)', 'dashboard': 'Tổng quan (G1 rút gọn)', 'inbound': 'Nhập kho (B1–B3)', 'inventory': 'Tồn kho (C1, C3, C4)', 'outbound': 'Xuất kho (D1–D4, D6)', 'temperature': 'HACCP & nhiệt độ (E1, E2, E4)', 'delivery-scheduling': 'Lập lịch giao, giờ lái 2024 (F1–F7)'}
for f, name in feats.items():
    rs = [r for r in rows if r['feature'] == f]
    out = [f"# Feature `{f}` — {name}\n", "Tài liệu của feature (theo QC-01: một tên feature dùng chung ở cả 3 nơi):\n", '| Loại | Tài liệu | ID |', '|---|---|---|']
    for r in rs:
        out.append(f"| {r['kind']} | [{r['title']}]({os.path.relpath(r['path'], f)}) | {r['id']} |")
    wf = [os.path.basename(x)[:-len('_SPEC.md')] for x in sorted(glob.glob(f'{f}/screen-specification/*_SPEC.md'))]
    if wf:
        out.append('\nWireframe: ' + ' · '.join(f"[{w}](../_common/wireframes/{w}.html)" for w in wf))
    out.append('\nDùng chung: [api-list](../_common/api-list.md) · [error-codes](../_common/error-codes.md) · [COLDCHAIN_DB](../system-design/database-design/COLDCHAIN_DB.md) · [COLDCHAIN_DESIGN](../_common/COLDCHAIN_DESIGN.md)')
    open(f'{f}/README.md', 'w').write('\n'.join(out) + '\n')
print(len(rows), 'docs indexed')
