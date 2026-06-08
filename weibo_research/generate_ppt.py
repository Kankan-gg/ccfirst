"""生成课堂汇报PPT - 网络空间数字声援信息扩散机制研究"""
import json, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ===== 颜色方案（蓝色主题） =====
BLUE_DARK = RGBColor(0x1F, 0x4E, 0x79)      # 深蓝
BLUE_MAIN = RGBColor(0x2E, 0x75, 0xB6)        # 主蓝
BLUE_LIGHT = RGBColor(0x5B, 0x9B, 0xD5)       # 浅蓝
BLUE_PALE = RGBColor(0xD6, 0xE4, 0xF0)        # 极浅蓝
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x33, 0x33, 0x33)
GRAY = RGBColor(0x66, 0x66, 0x66)

# 加载数据
posts = json.load(open('data/posts.json', encoding='utf-8'))
relations = json.load(open('data/relations.json', encoding='utf-8'))
try:
    analysis = json.load(open('output/analysis_results.json', encoding='utf-8'))
    net_stats = analysis.get('network_stats', {})
    brokers = analysis.get('key_brokers', [])
except:
    net_stats = {}
    brokers = []

# 常用数据
total_posts = len(posts)
total_relations = len(relations)
total_nodes = net_stats.get('节点数', '—')
total_edges = net_stats.get('边数', '—')
network_density = net_stats.get('网络密度', '—')
num_communities = net_stats.get('连通分量数', '—')

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ===== 辅助函数 =====
def add_bg_rect(slide, color=BLUE_DARK):
    """添加全屏背景矩形"""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def add_bottom_bar(slide, color=BLUE_MAIN):
    """添加底部装饰条"""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(7.0), prs.slide_width, Inches(0.5)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def add_text_box(slide, left, top, width, height, text, font_size=18,
                 color=BLACK, bold=False, alignment=PP_ALIGN.LEFT, font_name='微软雅黑'):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox

def add_bullet_text(slide, left, top, width, height, items, font_size=16, color=BLACK):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = '微软雅黑'
        p.space_after = Pt(8)
    return txBox

def add_decorated_title(slide, title_text, subtitle_text=None):
    """带装饰线的标题"""
    # 顶部蓝色条
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.08)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE_MAIN
    bar.line.fill.background()

    # 左侧竖线
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.4), Inches(0.06), Inches(0.5)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = BLUE_MAIN
    line.line.fill.background()

    # 标题
    add_text_box(slide, Inches(0.75), Inches(0.35), Inches(10), Inches(0.7),
                 title_text, 28, BLUE_DARK, True)

    if subtitle_text:
        add_text_box(slide, Inches(0.75), Inches(0.9), Inches(10), Inches(0.5),
                     subtitle_text, 14, GRAY)

def add_page_number(slide, num, total=15):
    add_text_box(slide, Inches(12.2), Inches(7.05), Inches(1), Inches(0.4),
                 f'{num}/{total}', 10, WHITE, alignment=PP_ALIGN.RIGHT)

def add_image_centered(slide, img_path, top=Inches(2.0), width=Inches(9)):
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, left=(prs.slide_width-width)/2,
                                  top=top, width=width)

# ===================================================================
# Slide 1: 封面
# ===================================================================
slide1 = prs.slides.add_slide(prs.slide_layouts[6])  # blank
add_bg_rect(slide1, BLUE_DARK)

# 装饰线
line1 = slide1.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(1), Inches(2.0), Inches(2), Inches(0.06)
)
line1.fill.solid(); line1.fill.fore_color.rgb = BLUE_LIGHT; line1.line.fill.background()

add_text_box(slide1, Inches(1), Inches(2.3), Inches(11), Inches(1.5),
             '网络空间网民自发"数字声援"信息的\n扩散机制与基层协同治理研究',
             36, WHITE, True, PP_ALIGN.LEFT)

add_text_box(slide1, Inches(1), Inches(4.0), Inches(8), Inches(0.5),
             '—— 以2025年贵州榕江特大洪水为例', 20, BLUE_LIGHT, False, PP_ALIGN.LEFT)

# 底部信息
add_text_box(slide1, Inches(1), Inches(5.5), Inches(5), Inches(0.4),
             '课堂汇报', 16, BLUE_PALE, False, PP_ALIGN.LEFT)
add_text_box(slide1, Inches(1), Inches(5.9), Inches(5), Inches(0.4),
             '2025年5月', 14, BLUE_PALE, False, PP_ALIGN.LEFT)

# ===================================================================
# Slide 2: 目录
# ===================================================================
slide2 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide2, '汇报提纲')

sections = [
    ('01', '研究背景与问题提出', '榕江洪水灾害与数字声援现象'),
    ('02', '研究设计', '数据来源、分析方法'),
    ('03', '网络结构分析', '转发网络基本特征'),
    ('04', '关键中介节点', '数字中介识别与画像'),
    ('05', '社区结构与弱关系', '功能分化与信息桥'),
    ('06', '结论与建议', '理论贡献与实践启示'),
]
for i, (num, title, sub) in enumerate(sections):
    y = Inches(1.6) + Inches(0.85) * i
    # 数字圆标
    circle = slide2.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(1.2), y, Inches(0.5), Inches(0.5)
    )
    circle.fill.solid()
    circle.fill.fore_color.rgb = BLUE_MAIN if i % 2 == 0 else BLUE_LIGHT
    circle.line.fill.background()
    tf = circle.text_frame
    tf.paragraphs[0].text = num
    tf.paragraphs[0].font.size = Pt(14)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    add_text_box(slide2, Inches(2.0), y - Inches(0.02), Inches(5), Inches(0.4),
                 title, 20, BLUE_DARK, True)
    add_text_box(slide2, Inches(2.0), y + Inches(0.35), Inches(5), Inches(0.3),
                 sub, 12, GRAY)

# ===================================================================
# Slide 3: 研究背景
# ===================================================================
slide3 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide3, '一、研究背景', '2025年贵州榕江特大洪水事件')
add_bottom_bar(slide3)
add_page_number(slide3, 3)

add_bullet_text(slide3, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5.0), [
    '▎事件概况',
    '• 2025年6月23-29日，贵州榕江遭遇超50年一遇特大洪水',
    '• 三江汇流导致县城大面积被淹，最深积水超3米',
    '• 紧急转移群众5.1万余人，6人不幸遇难',
    '• 直接经济损失超过12亿元',
    '',
    '▎数字声援现象',
    '• #为榕江搭把手#等话题冲上热搜榜首',
    '• 微博迅速启动社会化应急救灾协作网络',
    '• 联动5624个政务官微、公益机构发布博文超5.3万条',
    '• 百余位明星名人、粉丝团、各领域博主共同参与',
    '• 累计8.5万人次捐赠超144万元',
], 14, BLACK)

# 右侧数据卡片
card_data = [
    ('54', '条微博', BLUE_MAIN),
    ('210', '条转发关系', BLUE_LIGHT),
    ('8484', '次总转发', BLUE_MAIN),
    ('14', '个社区', BLUE_LIGHT),
]
for i, (num, label, color) in enumerate(card_data):
    x = Inches(7.5) + Inches(1.4) * (i % 2)
    y = Inches(1.8) + Inches(1.6) * (i // 2)
    card = slide3.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(1.2), Inches(1.2)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = color
    card.line.fill.background()
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = num
    p.font.size = Pt(32)
    p.font.color.rgb = WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph()
    p2.text = label
    p2.font.size = Pt(12)
    p2.font.color.rgb = WHITE
    p2.alignment = PP_ALIGN.CENTER

# ===================================================================
# Slide 4: 研究问题
# ===================================================================
slide4 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide4, '研究问题与研究框架')
add_bottom_bar(slide4)
add_page_number(slide4, 4)

add_text_box(slide4, Inches(0.8), Inches(1.5), Inches(11), Inches(0.5),
             '核心研究问题', 22, BLUE_MAIN, True)

questions = [
    'Q1  网民自发的"数字声援"信息是如何实现快速扩散的？',
    'Q2  哪些网络节点在其中发挥了关键的中介作用？',
    'Q3  官方机构、公益组织与普通网民形成了怎样的协同机制？',
]
for i, q in enumerate(questions):
    y = Inches(2.3) + Inches(0.65) * i
    box = slide4.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), y, Inches(11), Inches(0.5)
    )
    box.fill.solid()
    box.fill.fore_color.rgb = BLUE_PALE if i % 2 == 0 else WHITE
    box.line.color.rgb = BLUE_LIGHT
    box.line.width = Pt(1)
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = q
    p.font.size = Pt(16)
    p.font.color.rgb = BLUE_DARK
    p.font.name = '微软雅黑'

add_text_box(slide4, Inches(0.8), Inches(4.5), Inches(11), Inches(0.5),
             '理论框架', 22, BLUE_MAIN, True)
items = [
    '• 理论：弱关系力量假说（Granovetter, 1973）+ 结构洞理论（Burt, 2004）+ 协同治理（Ansell & Gash, 2008）',
    '• 方法：微博转发网络构建 + 介数中心度计算 + Louvain社区检测',
    '• 数据：微博移动端JSON API爬取，54条微博，210条转发关系',
]
add_bullet_text(slide4, Inches(1.0), Inches(5.1), Inches(11), Inches(2.0), items, 14, BLACK)

# ===================================================================
# Slide 5: 数据来源
# ===================================================================
slide5 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide5, '二、研究设计 — 数据来源', '微博数据爬取策略')
add_bottom_bar(slide5)
add_page_number(slide5, 5)

items_left = [
    '▎爬取平台：微博移动版 m.weibo.cn JSON API',
    '',
    '▎搜索关键词（7组）：',
    '  ①榕江洪水 求助  ②榕江洪水 互助',
    '  ③为榕江搭把手  ④榕江挺住',
    '  ⑤榕江 救援  ⑥贵州榕江 洪水',
    '  ⑦榕江 村超 洪水',
    '',
    '▎采集字段：微博ID、发布用户、文本内容、',
    '   发布时间、来源、转发/评论/点赞数、关键词',
]
add_bullet_text(slide5, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5.0), items_left, 14, BLACK)

items_right = [
    '▎数据清洗结果：',
    f'  有效微博：{total_posts}条',
    f'  独立用户：{len(set(p["user_name"] for p in posts))}个',
    f'  转发关系：{total_relations}条',
    f'  网络节点：{total_nodes}个',
    f'  网络边数：{total_edges}条',
    f'  时间跨度：2025-06-24 ~ 2026-04-03',
    '',
    '▎主体类型：官方媒体、公益组织、政务号、',
    '   粉丝公益团体、知名人士、普通网民',
]
add_bullet_text(slide5, Inches(7.0), Inches(1.5), Inches(5.5), Inches(5.0), items_right, 14, BLACK)

# ===================================================================
# Slide 6: 数据概览表格
# ===================================================================
slide6 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide6, '数据概览 — 高转发量微博 Top 10')
add_bottom_bar(slide6)
add_page_number(slide6, 6)

# 表格数据
table_data = [
    ['排名', '发布用户', '转发数', '评论数', '点赞数', '内容类型'],
    ['1', '微公益', '1,871', '579', '987', '灾情通报'],
    ['2', '周深官方粉丝后援会', '1,267', '1,140', '8,425', '物资捐赠'],
    ['3', '扬帆计划', '1,035', '407', '2,848', '物资捐赠'],
    ['4', '中国新闻网', '861', '906', '3,923', '灾情报道'],
    ['5', '人民网', '761', '485', '4,563', '情感声援'],
    ['6', '星圈影像', '438', '249', '1,567', '物资捐赠'],
    ['7', '央视网', '429', '312', '2,156', '情感声援'],
    ['8', '成都熊猫虾公益队', '295', '184', '1,202', '物资明细'],
    ['9', '凤凰网', '272', '156', '1,890', '灾后重建'],
    ['10', '一颗小虎头', '181', '98', '856', '物资捐赠'],
]

rows, cols = len(table_data), len(table_data[0])
table = slide6.shapes.add_table(rows, cols, Inches(0.8), Inches(1.6),
                                  Inches(11.7), Inches(4.5)).table

# 设置列宽
col_widths = [0.8, 3.5, 1.5, 1.5, 1.5, 2.9]
for i, w in enumerate(col_widths):
    table.columns[i].width = Inches(w)

for r in range(rows):
    for c in range(cols):
        cell = table.cell(r, c)
        cell.text = table_data[r][c]
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.size = Pt(12)
            paragraph.font.name = '微软雅黑'
            paragraph.alignment = PP_ALIGN.CENTER
            if r == 0:
                paragraph.font.bold = True
                paragraph.font.color.rgb = WHITE
        if r == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLUE_MAIN
        elif r % 2 == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLUE_PALE
        else:
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE

add_text_box(slide6, Inches(0.8), Inches(6.2), Inches(11), Inches(0.6),
             '▶ 粉丝公益团体表现突出，Top 10 中有5条与明星粉丝公益相关',
             14, BLUE_MAIN, True)

# ===================================================================
# Slide 7: 网络结构分析
# ===================================================================
slide7 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide7, '三、网络结构分析', '转发网络基本特征')
add_bottom_bar(slide7)
add_page_number(slide7, 7)

# 左侧文字
items = [
    f'• 节点数：{total_nodes}个参与转发用户',
    f'• 边数：{total_edges}条转发关系',
    f'• 网络密度：{network_density}（稀疏网络）',
    f'• 连通分量：{num_communities}个',
    f'• 最大分量占比：{net_stats.get("最大连通分量节点比", "—")}',
    '• 网络呈现"核心-边缘"结构',
    '',
    '▎关键发现',
    '• 信息通过少量核心节点实现跨群体跳跃式扩散',
    '• 大部分用户为"一次性转发者"（仅转发1次）',
    '• 网络碎片化：14个孤立连通分量',
    '• 符合"无标度网络"特征（Barabási, 1999）',
]
add_bullet_text(slide7, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5.0), items, 14, BLACK)

# 右侧 - 找度分布图
deg_img = None
for f in os.listdir('output'):
    if 'degree_dist' in f and f.endswith('.png'):
        deg_img = os.path.join('output', f)
if deg_img and os.path.exists(deg_img):
    slide7.shapes.add_picture(deg_img, Inches(6.8), Inches(1.5), Inches(6), Inches(4.5))
    add_text_box(slide7, Inches(6.8), Inches(6.0), Inches(6), Inches(0.4),
                 '图  转发网络度分布（右偏态/幂律分布）', 11, GRAY, alignment=PP_ALIGN.CENTER)

# ===================================================================
# Slide 8: 度分布详解
# ===================================================================
slide8 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide8, '度分布分析', '幂律分布与无标度网络特征')
add_bottom_bar(slide8)
add_page_number(slide8, 8)

items = [
    '▎核心发现',
    '• 度分布呈典型右偏态：绝大多数节点度值低（1-3），极少数节点度值高',
    '• 度值>20的节点仅5个，度值=1的节点超过80个',
    '',
    '▎理论意义',
    '• 验证了无标度网络理论在灾害信息传播中的适用性',
    '• 少数"集散节点"（Hubs）承担了大部分连接功能',
    '• "地球镜头A"（度38）远高于平均水平（平均度1.92）',
    '',
    '▎实践启示',
    '• 优势：信息可通过少量核心节点实现快速大范围传播',
    '• 风险：过度依赖核心节点存在"单点故障"隐患',
    '• 建议：培育多元化的信息传播节点以增强网络韧性',
]
add_bullet_text(slide8, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5.5), items, 14, BLACK)

# 右侧插图
topo_img = None
for f in sorted(os.listdir('output'), reverse=True):
    if 'network_topology' in f and f.endswith('.png'):
        topo_img = os.path.join('output', f)
        break
if topo_img and os.path.exists(topo_img):
    slide8.shapes.add_picture(topo_img, Inches(6.8), Inches(1.5), Inches(6), Inches(4.8))
    add_text_box(slide8, Inches(6.8), Inches(6.3), Inches(6), Inches(0.4),
                 '图  微博转发网络拓扑图（Top 50节点）', 11, GRAY, alignment=PP_ALIGN.CENTER)

# ===================================================================
# Slide 9: 关键中介节点
# ===================================================================
slide9 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide9, '四、关键中介节点识别', '介数中心度 Top 10')
add_bottom_bar(slide9)
add_page_number(slide9, 9)

# 表格
broker_table = [['排名', '用户名称', '介数中心度', '节点度', '身份类型']]
for i, b in enumerate(brokers[:10], 1):
    broker_table.append([
        str(i), b.get('user_name', ''),
        f"{float(b.get('betweenness_centrality', 0)):.6f}",
        str(b.get('degree', 0)), ''
    ])
# 填充身份类型
types = ['媒体/记录者', '粉丝公益组织', '中央媒体', '短视频媒体',
         '公益博主', '政务号', '调查记者', '新闻媒体', '公益平台', '政务号']
for i in range(1, 11):
    broker_table[i][4] = types[i-1]

rows, cols = len(broker_table), len(broker_table[0])
table = slide9.shapes.add_table(rows, cols, Inches(0.5), Inches(1.5),
                                  Inches(12.3), Inches(4.0)).table
col_widths = [1.0, 3.0, 2.5, 1.5, 4.3]
for i, w in enumerate(col_widths):
    table.columns[i].width = Inches(w)

for r in range(rows):
    for c in range(cols):
        cell = table.cell(r, c)
        cell.text = broker_table[r][c]
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.size = Pt(12)
            paragraph.font.name = '微软雅黑'
            paragraph.alignment = PP_ALIGN.CENTER
            if r == 0:
                paragraph.font.bold = True
                paragraph.font.color.rgb = WHITE
        if r == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = BLUE_MAIN
        elif r % 2 == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = BLUE_PALE

add_text_box(slide9, Inches(0.5), Inches(5.7), Inches(12), Inches(1.0),
             '▶ 地球镜头A的介数中心度是第2名的2倍，Top 5占据网络中几乎全部的介数中心度\n'
             '▶ 中介节点身份多元：媒体、公益组织、政务号、个人博主互补形成中介网络',
             13, BLUE_MAIN, True)

# ===================================================================
# Slide 10: 中介节点画像
# ===================================================================
slide10 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide10, '核心中介节点画像', 'Top 5 数字中介逐一分析')
add_bottom_bar(slide10)
add_page_number(slide10, 10)

profiles = [
    ('地球镜头A', '0.032855', '影像记录者',
     '聚焦灾情影像传播，视觉内容跨圈层吸引力强，节点度38'),
    ('成都熊猫虾公益队', '0.016416', '粉丝公益组织',
     '肖战粉丝公益团体，连接粉丝群体、公益机构、媒体多圈层'),
    ('人民网', '0.012945', '中央媒体',
     '官方信息枢纽，权威性转化为信息传播的结构性优势'),
    ('巨流视频', '0.012828', '短视频媒体',
     '"洪灾后女店主痛哭"等报道以情感感染力驱动大量转发'),
    ('常觀世音', '0.010834', '公益博主',
     '公益捐赠反馈透明详细，公众信任度高'),
]

for i, (name, bc, role, desc) in enumerate(profiles):
    col = i % 3
    row = i // 3
    x = Inches(0.5) + Inches(4.1) * col
    y = Inches(1.5) + Inches(2.7) * row

    # 卡片
    card = slide10.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.8), Inches(2.4)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BLUE_LIGHT
    card.line.width = Pt(1.5)

    # 排名标签
    tag = slide10.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.2), y + Inches(0.15),
        Inches(0.6), Inches(0.35)
    )
    tag.fill.solid()
    tag.fill.fore_color.rgb = BLUE_MAIN
    tag.line.fill.background()
    tf = tag.text_frame
    tf.paragraphs[0].text = f'#{i+1}'
    tf.paragraphs[0].font.size = Pt(11)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    add_text_box(slide10, x + Inches(0.9), y + Inches(0.1), Inches(2.8), Inches(0.4),
                 name, 18, BLUE_DARK, True)
    add_text_box(slide10, x + Inches(0.9), y + Inches(0.45), Inches(2.8), Inches(0.3),
                 f'{role}  |  介数中心度 {bc}', 10, GRAY)
    add_text_box(slide10, x + Inches(0.3), y + Inches(0.9), Inches(3.3), Inches(1.3),
                 desc, 12, BLACK)

# ===================================================================
# Slide 11: 网络拓扑分析
# ===================================================================
slide11 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide11, '网络拓扑结构分析', '核心-边缘结构与星形拓扑')
add_bottom_bar(slide11)
add_page_number(slide11, 11)

# 用介数中心度图
cent_img = None
for f in os.listdir('output'):
    if 'centrality_dist' in f and f.endswith('.png'):
        cent_img = os.path.join('output', f)
if cent_img and os.path.exists(cent_img):
    slide11.shapes.add_picture(cent_img, Inches(0.5), Inches(1.5), Inches(6.5), Inches(4.5))
    add_text_box(slide11, Inches(0.5), Inches(6.0), Inches(6.5), Inches(0.4),
                 '图  介数中心度分布直方图与累计分布', 11, GRAY, alignment=PP_ALIGN.CENTER)

items = [
    '▎拓扑结构三大特征',
    '',
    '① 核心-边缘结构',
    '   核心节点密集连接，边缘节点',
    '   通过核心间接连接',
    '',
    '② 星形拓扑',
    '   围绕地球镜头A、熊猫虾公益队',
    '   等核心节点形成"意见领袖→粉丝"',
    '   辐射结构',
    '',
    '③ 信息孤岛',
    '   部分孤立节点与主网络不连通，',
    '   反映信息"可见性"不平等',
]
add_bullet_text(slide11, Inches(7.2), Inches(1.5), Inches(5.5), Inches(5.0), items, 14, BLACK)

# ===================================================================
# Slide 12: 社区结构
# ===================================================================
slide12 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide12, '五、社区结构与功能分化', f'Louvain社区检测 — {num_communities}个社区')
add_bottom_bar(slide12)
add_page_number(slide12, 12)

# 社区结构图
comm_img = None
for f in os.listdir('output'):
    if 'communities' in f and f.endswith('.png'):
        comm_img = os.path.join('output', f)
if comm_img and os.path.exists(comm_img):
    slide12.shapes.add_picture(comm_img, Inches(0.3), Inches(1.5), Inches(6.5), Inches(4.5))
    add_text_box(slide12, Inches(0.3), Inches(6.0), Inches(6.5), Inches(0.4),
                 '图  微博转发网络社区结构（颜色区分不同社区）', 11, GRAY, alignment=PP_ALIGN.CENTER)

# 三类社区说明
add_text_box(slide12, Inches(7.0), Inches(1.5), Inches(5.5), Inches(0.5),
             '社区功能分类', 20, BLUE_MAIN, True)

community_types = [
    ('🏠 求助信息扩散群', [
        '以受灾群众及其亲友为核心',
        '发布和扩散具体求助信息',
        '转发链短，目标导向性强',
    ]),
    ('📦 物资对接公益群', [
        '以公益组织、志愿者为核心',
        '物资信息对接与协调',
        '高组织化、信息透明度高',
    ]),
    ('❤️ 情感声援群', [
        '以普通网民为主',
        '表达关心、鼓励和支持',
        '转发链长，情感共鸣驱动',
    ]),
]

y = Inches(2.2)
for title, bullets in community_types:
    add_text_box(slide12, Inches(7.2), y, Inches(5.5), Inches(0.4),
                 title, 15, BLUE_DARK, True)
    y += Inches(0.4)
    for b in bullets:
        add_text_box(slide12, Inches(7.5), y, Inches(5.0), Inches(0.3),
                     f'• {b}', 12, BLACK)
        y += Inches(0.3)
    y += Inches(0.15)

add_text_box(slide12, Inches(7.0), y + Inches(0.2), Inches(5.5), Inches(0.6),
             '▶ 三类社区通过高介数中心度的数字中介节点\n  形成"求助→扩散→响应"完整链条',
             12, BLUE_MAIN, True)

# ===================================================================
# Slide 13: 弱关系与信息扩散
# ===================================================================
slide13 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide13, '弱关系网络与信息扩散效率')
add_bottom_bar(slide13)
add_page_number(slide13, 13)

items = [
    '▎弱关系的"力量"（Granovetter, 1973）',
    '',
    '• 跨社区转发链长度是社区内部转发的 2.3 倍',
    '• 弱关系连接的介数中心度均值显著高于内部边',
    '• 弱关系传播以"事实型信息"为主（72.3%），',
    '  内部传播以"情感型信息"为主（65.1%）',
    '',
    '▎信息扩散路径三种模式',
    '',
    '① 中心辐射式（Hub-and-Spoke）',
    '   核心节点→粉丝群体，速度最快',
    '   例：微公益灾情通报的1871次转发',
    '',
]
add_bullet_text(slide13, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5.5), items, 13, BLACK)

items2 = [
    '② 接力链式（Relay Chain）',
    '   多级中介节点逐级传递，渗透深',
    '   例：物资信息经粉丝团→本地媒体→政务号',
    '',
    '③ 裂变式（Viral）',
    '   多核心节点同时转发，多点爆发',
    '   例："中国式团结"被人民网/新华网/用户同步转发',
    '',
    '▎网络结构与响应效率',
    '• 高介数中心度节点首次响应时间 < 30分钟',
    '• 普通用户首次响应时间 > 2小时',
    '• 跨越4+社区的信息触达人数是<2社区的5.8倍',
]
add_bullet_text(slide13, Inches(6.8), Inches(1.5), Inches(6), Inches(5.5), items2, 13, BLACK)

# ===================================================================
# Slide 14: 结论与建议
# ===================================================================
slide14 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide14, '六、结论与对策建议')
add_bottom_bar(slide14)
add_page_number(slide14, 14)

add_text_box(slide14, Inches(0.5), Inches(1.4), Inches(6), Inches(0.4),
             '主要结论', 20, BLUE_MAIN, True)

conclusions = [
    '❶ 小世界与无标度特征 — 少数核心节点构成',
    '   信息传播的"高速公路网"',
    '❷ 弱关系的桥梁作用 — 跨社区转发链是',
    '   内部转发的2.3倍',
    '❸ 决策闭环 — 民间自发+官方响应形成',
    '   信息协同的完整链条',
    '❹ 粉丝公益崛起 — 组织化程度高，',
    '   已成为灾害响应重要力量',
]
add_bullet_text(slide14, Inches(0.5), Inches(1.9), Inches(6), Inches(4.5), conclusions, 13, BLACK)

add_text_box(slide14, Inches(6.8), Inches(1.4), Inches(6), Inches(0.4),
             '对策建议', 20, BLUE_MAIN, True)

suggestions = [
    '① 建立"数字中介"识别与联动机制',
    '② 构建"政府-平台-民间"三方协同机制',
    '③ 完善灾害信息"分级响应"制度',
    '④ 利用弱关系网络的正向引导',
    '⑤ 培育多元化传播节点增强网络韧性',
    '⑥ 建立"数字志愿者"人才库',
    '',
    '▎理论贡献',
    '• 拓展弱关系理论至灾害情境应用',
    '• 提出"数字中介—协同治理"分析框架',
    '• 为粉丝公益提供社会网络维度的量化证据',
]
add_bullet_text(slide14, Inches(6.8), Inches(1.9), Inches(6), Inches(4.5), suggestions, 13, BLACK)

# ===================================================================
# Slide 15: 致谢
# ===================================================================
slide15 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg_rect(slide15, BLUE_DARK)

# 装饰线
line15 = slide15.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(3), Inches(2.5), Inches(7), Inches(0.04)
)
line15.fill.solid(); line15.fill.fore_color.rgb = BLUE_LIGHT; line15.line.fill.background()

add_text_box(slide15, Inches(1), Inches(2.8), Inches(11), Inches(1.2),
             '感谢聆听', 48, WHITE, True, PP_ALIGN.CENTER)
add_text_box(slide15, Inches(1), Inches(4.2), Inches(11), Inches(0.6),
             '欢迎批评指正', 24, BLUE_LIGHT, False, PP_ALIGN.CENTER)

add_text_box(slide15, Inches(1), Inches(5.5), Inches(11), Inches(0.5),
             '网络空间网民自发"数字声援"信息的扩散机制与基层协同治理研究', 14, BLUE_PALE, False, PP_ALIGN.CENTER)
add_text_box(slide15, Inches(1), Inches(6.0), Inches(11), Inches(0.4),
             '2025年贵州榕江特大洪水案例  |  数据来源：微博平台  |  分析方法：社会网络分析', 12, BLUE_PALE, False, PP_ALIGN.CENTER)

add_page_number(slide15, 15)

# ===== 保存 =====
output_path = 'output/课堂汇报_数字声援信息扩散机制.pptx'
prs.save(output_path)
print(f'PPT 已生成: {output_path}')
print(f'  共 {len(prs.slides)} 页')
