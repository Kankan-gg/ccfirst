"""将爬取的微博数据导出为Excel"""
import json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 加载数据
posts = json.load(open('data/posts.json', encoding='utf-8'))
relations = json.load(open('data/relations.json', encoding='utf-8'))

wb = Workbook()

# ===== 样式定义 =====
header_font = Font(name='微软雅黑', bold=True, size=11, color='FFFFFF')
header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
cell_align = Alignment(vertical='center', wrap_text=True)
center_align = Alignment(horizontal='center', vertical='center')
thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9'),
)

def style_header(ws, headers):
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin_border

def style_cell(ws, row, col, value, align=None):
    cell = ws.cell(row=row, column=col, value=value)
    cell.alignment = align or cell_align
    cell.border = thin_border
    return cell

# ===== Sheet 1: 微博数据 =====
ws1 = wb.active
ws1.title = '微博数据'
headers1 = ['序号', '微博ID', '发布用户', '用户ID', '内容', '发布时间', '发布来源',
            '转发数', '评论数', '点赞数', '搜索关键词']
style_header(ws1, headers1)

for i, p in enumerate(posts, 1):
    row = i + 1
    style_cell(ws1, row, 1, i, center_align)
    style_cell(ws1, row, 2, p.get('weibo_id', ''), center_align)
    style_cell(ws1, row, 3, p.get('user_name', ''))
    style_cell(ws1, row, 4, p.get('user_id', ''), center_align)
    style_cell(ws1, row, 5, p.get('content', ''))
    style_cell(ws1, row, 6, p.get('timestamp', ''), center_align)
    style_cell(ws1, row, 7, p.get('source', ''))
    style_cell(ws1, row, 8, p.get('reposts_count', 0), center_align)
    style_cell(ws1, row, 9, p.get('comments_count', 0), center_align)
    style_cell(ws1, row, 10, p.get('likes_count', 0), center_align)
    style_cell(ws1, row, 11, p.get('keywords', ''))

# 列宽
col_widths_1 = [6, 20, 22, 14, 60, 18, 20, 10, 10, 10, 16]
for i, w in enumerate(col_widths_1, 1):
    ws1.column_dimensions[get_column_letter(i)].width = w

# 冻结首行
ws1.freeze_panes = 'A2'

# ===== Sheet 2: 转发关系 =====
ws2 = wb.create_sheet('转发关系')
headers2 = ['序号', '转发用户', '转发用户ID', '被转发用户', '被转发用户ID',
            '被转发微博ID', '转发时间', '转发内容']
style_header(ws2, headers2)

for i, r in enumerate(relations, 1):
    row = i + 1
    style_cell(ws2, row, 1, i, center_align)
    style_cell(ws2, row, 2, r.get('from_user_name', ''))
    style_cell(ws2, row, 3, r.get('from_user_id', ''), center_align)
    style_cell(ws2, row, 4, r.get('to_user_name', ''))
    style_cell(ws2, row, 5, r.get('to_user_id', ''), center_align)
    style_cell(ws2, row, 6, r.get('to_weibo_id', ''), center_align)
    style_cell(ws2, row, 7, r.get('timestamp', ''), center_align)
    style_cell(ws2, row, 8, r.get('content', ''))

col_widths_2 = [6, 22, 16, 22, 16, 20, 18, 40]
for i, w in enumerate(col_widths_2, 1):
    ws2.column_dimensions[get_column_letter(i)].width = w
ws2.freeze_panes = 'A2'

# ===== Sheet 3: 汇总统计 =====
ws3 = wb.create_sheet('汇总统计')

# 基础统计
summary_data = [
    ('指标', '数值'),
    ('微博总数', len(posts)),
    ('独立用户数', len(set(p['user_name'] for p in posts))),
    ('转发关系总数', len(relations)),
    ('转发网络节点数', len(set(r['from_user_id'] for r in relations) | set(r['to_user_id'] for r in relations))),
    ('数据时间范围', f"{min(p['timestamp'] for p in posts if p['timestamp'])} ~ {max(p['timestamp'] for p in posts if p['timestamp'])}"),
    ('微博总转发数', sum(p['reposts_count'] for p in posts)),
    ('微博总评论数', sum(p['comments_count'] for p in posts)),
    ('微博总点赞数', sum(p['likes_count'] for p in posts)),
    ('平均每条转发数', round(sum(p['reposts_count'] for p in posts) / len(posts), 1)),
    ('平均每条评论数', round(sum(p['comments_count'] for p in posts) / len(posts), 1)),
    ('平均每条点赞数', round(sum(p['likes_count'] for p in posts) / len(posts), 1)),
]

for i, (k, v) in enumerate(summary_data, 1):
    if i == 1:
        style_cell(ws3, 1, 1, k).font = header_font
        style_cell(ws3, 1, 1, k).fill = header_fill
        style_cell(ws3, 1, 2, v).font = header_font
        style_cell(ws3, 1, 2, v).fill = header_fill
    else:
        style_cell(ws3, i, 1, k)
        style_cell(ws3, i, 2, str(v), center_align)

# Top 10 转发微博
ws3.cell(row=len(summary_data)+3, column=1, value='Top 10 高转发微博').font = Font(bold=True, size=12)
top_headers = ['排名', '发布用户', '转发数', '评论数', '点赞数', '内容摘要']
for col, h in enumerate(top_headers, 1):
    cell = ws3.cell(row=len(summary_data)+4, column=col, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = header_align
    cell.border = thin_border

top_posts = sorted(posts, key=lambda p: p['reposts_count'], reverse=True)[:10]
for i, p in enumerate(top_posts, 1):
    row = len(summary_data) + 4 + i
    style_cell(ws3, row, 1, i, center_align)
    style_cell(ws3, row, 2, p['user_name'])
    style_cell(ws3, row, 3, p['reposts_count'], center_align)
    style_cell(ws3, row, 4, p['comments_count'], center_align)
    style_cell(ws3, row, 5, p['likes_count'], center_align)
    style_cell(ws3, row, 6, p['content'][:80])

ws3.column_dimensions['A'].width = 22
ws3.column_dimensions['B'].width = 16
ws3.column_dimensions['C'].width = 14
ws3.column_dimensions['D'].width = 14
ws3.column_dimensions['E'].width = 14
ws3.column_dimensions['F'].width = 60

# 保存
output_path = 'output/微博爬取数据_榕江洪水.xlsx'
wb.save(output_path)
print(f'Excel 已导出: {output_path}')
print(f'  Sheet1 微博数据: {len(posts)} 条')
print(f'  Sheet2 转发关系: {len(relations)} 条')
print(f'  Sheet3 汇总统计')
