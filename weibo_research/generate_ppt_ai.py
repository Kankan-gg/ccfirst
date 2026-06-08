"""生成课堂汇报PPT - 如何让AI协助撰写全文：以数字声援研究为例"""
import json, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ===== 颜色方案（蓝色主题） =====
BLUE_DARK = RGBColor(0x1F, 0x4E, 0x79)
BLUE_MAIN = RGBColor(0x2E, 0x75, 0xB6)
BLUE_LIGHT = RGBColor(0x5B, 0x9B, 0xD5)
BLUE_PALE = RGBColor(0xD6, 0xE4, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x33, 0x33, 0x33)
GRAY = RGBColor(0x66, 0x66, 0x66)
GREEN = RGBColor(0x27, 0xAE, 0x60)
ORANGE = RGBColor(0xE6, 0x7E, 0x22)

# 加载数据（用于案例展示）
posts = json.load(open('data/posts.json', encoding='utf-8'))
relations = json.load(open('data/relations.json', encoding='utf-8'))
try:
    analysis = json.load(open('output/analysis_results.json', encoding='utf-8'))
    net_stats = analysis.get('network_stats', {})
    brokers = analysis.get('key_brokers', [])
except:
    net_stats = {}
    brokers = []

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ===== 辅助函数 =====
def add_bg_rect(slide, color=BLUE_DARK):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def add_bottom_bar(slide, color=BLUE_MAIN):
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
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.08)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE_MAIN
    bar.line.fill.background()
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.4), Inches(0.06), Inches(0.5)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = BLUE_MAIN
    line.line.fill.background()
    add_text_box(slide, Inches(0.75), Inches(0.35), Inches(10), Inches(0.7),
                 title_text, 28, BLUE_DARK, True)
    if subtitle_text:
        add_text_box(slide, Inches(0.75), Inches(0.9), Inches(10), Inches(0.5),
                     subtitle_text, 14, GRAY)

def add_page_number(slide, num, total=15):
    add_text_box(slide, Inches(12.2), Inches(7.05), Inches(1), Inches(0.4),
                 f'{num}/{total}', 10, WHITE, alignment=PP_ALIGN.RIGHT)

def add_card(slide, x, y, w, h, title, body, title_color=BLUE_DARK, body_color=BLACK, bg_color=WHITE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = BLUE_LIGHT
    card.line.width = Pt(1.5)
    add_text_box(slide, x + Inches(0.2), y + Inches(0.1), w - Inches(0.4), Inches(0.4),
                 title, 16, title_color, True)
    add_text_box(slide, x + Inches(0.2), y + Inches(0.5), w - Inches(0.4), h - Inches(0.6),
                 body, 12, body_color)

# ===================================================================
# Slide 1: 封面
# ===================================================================
slide1 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg_rect(slide1, BLUE_DARK)

line1 = slide1.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(1), Inches(2.0), Inches(2), Inches(0.06)
)
line1.fill.solid(); line1.fill.fore_color.rgb = BLUE_LIGHT; line1.line.fill.background()

add_text_box(slide1, Inches(1), Inches(2.3), Inches(11), Inches(1.5),
             '如何让AI协助撰写学术论文', 40, WHITE, True, PP_ALIGN.LEFT)

add_text_box(slide1, Inches(1), Inches(3.8), Inches(11), Inches(0.8),
             '——以"数字声援"研究为实战案例', 24, BLUE_LIGHT, False, PP_ALIGN.LEFT)

# 三模块标识
modules_cover = ['模块一：关键部分AI写作', '模块二：逻辑自洽整体构建', '模块三：AI检查与标杆对标']
for i, m in enumerate(modules_cover):
    x = Inches(1) + Inches(3.8) * i
    tag = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(5.0), Inches(3.5), Inches(0.45))
    tag.fill.solid()
    tag.fill.fore_color.rgb = BLUE_LIGHT
    tag.line.fill.background()
    tf = tag.text_frame
    tf.paragraphs[0].text = f'  {m}'
    tf.paragraphs[0].font.size = Pt(14)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.name = '微软雅黑'

add_text_box(slide1, Inches(1), Inches(5.8), Inches(5), Inches(0.4),
             '课堂汇报', 16, BLUE_PALE, False, PP_ALIGN.LEFT)
add_text_box(slide1, Inches(1), Inches(6.2), Inches(5), Inches(0.4),
             '2025年6月', 14, BLUE_PALE, False, PP_ALIGN.LEFT)

# ===================================================================
# Slide 2: 目录
# ===================================================================
slide2 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide2, '汇报提纲')

sections = [
    ('01', '研究背景与问题', '为什么需要AI辅助学术写作'),
    ('02', '文献综述AI写作', 'Prompt设计、文献整合、理论框架构建'),
    ('03', '数据分析AI写作', '数据概况、网络分析、可视化解读'),
    ('04', '研究发现与对策AI写作', '结论提炼、理论贡献、对策建议'),
    ('05', '逻辑自洽整体构建', '从问题到结论的逻辑闭环'),
    ('06', 'AI检查与标杆对标', '全文检查、质量评估、论文对标'),
]
for i, (num, title, sub) in enumerate(sections):
    y = Inches(1.6) + Inches(0.85) * i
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
    add_text_box(slide2, Inches(2.0), y + Inches(0.35), Inches(8), Inches(0.3),
                 sub, 12, GRAY)

# ===================================================================
# Slide 3: 为什么需要AI辅助学术写作
# ===================================================================
slide3 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide3, '一、研究背景', '为什么需要AI辅助学术写作？')
add_bottom_bar(slide3)
add_page_number(slide3, 3)

items = [
    '▎学术写作的核心挑战',
    '• 文献综述：大量文献需要系统梳理，理论基础庞杂',
    '• 数据分析：数据量大、分析维度多，文字表达需精准',
    '• 研究发现：需要从数据中提炼洞见，与理论对话',
    '• 逻辑自洽：各部分之间需要形成完整的论证链条',
    '',
    '▎AI能做什么？',
    '• 辅助框架搭建：快速生成论文结构草案',
    '• 辅助文字润色：优化表达、提升学术规范性',
    '• 辅助逻辑检查：识别论证漏洞、补全逻辑断层',
    '• 辅助对标分析：与标杆论文进行结构化比较',
    '',
    '▎关键前提：AI是"助手"而非"作者"',
    '• 研究者需要提供研究设计、数据分析和核心判断',
    '• AI负责将研究者的思想转化为规范的学术表达',
]
add_bullet_text(slide3, Inches(0.8), Inches(1.5), Inches(11), Inches(5.0), items, 14, BLACK)

# ===================================================================
# Slide 4: 三大模块总览
# ===================================================================
slide4 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide4, '三大核心模块总览')
add_bottom_bar(slide4)
add_page_number(slide4, 4)

modules = [
    ('模块一', '关键部分AI写作', BLUE_MAIN,
     '文献综述怎么写\n- 理论框架建构\n- 文献批判性对话\n\n数据分析怎么写\n- 数据概况描述\n- 可视化图表解读\n\n研究发现怎么写\n- 结论提炼原则\n- 对策建议撰写'),
    ('模块二', '逻辑自洽整体构建', BLUE_DARK,
     '各部分逻辑关系\n- 问题→文献→方法→\n  分析→结论的闭环\n\n逻辑链条检查\n- 首尾呼应检验\n- 论证充分性检查\n\n结构优化\n- 段落过渡衔接\n- 层次递进设计'),
    ('模块三', 'AI检查与标杆对标', BLUE_LIGHT,
     'AI全文检查清单\n- 学术规范检查\n- 逻辑一致性检查\n- 格式引用检查\n\n标杆论文对标\n- 对标维度设计\n- 差距分析与改进\n- 创新点定位'),
]

for i, (mod_num, mod_title, color, content) in enumerate(modules):
    x = Inches(0.5) + Inches(4.2) * i
    # 模块标题
    title_bar = slide4.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, x, Inches(1.4), Inches(3.8), Inches(0.5)
    )
    title_bar.fill.solid()
    title_bar.fill.fore_color.rgb = color
    title_bar.line.fill.background()
    tf = title_bar.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].text = f'  {mod_num}：{mod_title}'
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.name = '微软雅黑'

    # 内容区域
    content_box = slide4.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.0), Inches(3.8), Inches(4.5)
    )
    content_box.fill.solid()
    content_box.fill.fore_color.rgb = WHITE
    content_box.line.color.rgb = BLUE_PALE
    content_box.line.width = Pt(1)

    add_text_box(slide4, x + Inches(0.2), Inches(2.1), Inches(3.4), Inches(4.3),
                 content, 12, BLACK)

# ===================================================================
# Slide 5: 文献综述AI写作 - Prompt设计
# ===================================================================
slide5 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide5, '模块一：文献综述怎么写', 'Prompt设计与理论框架构建')
add_bottom_bar(slide5)
add_page_number(slide5, 5)

# 左侧：设计思路
add_text_box(slide5, Inches(0.5), Inches(1.5), Inches(6), Inches(0.4),
             '▎文献综述写作的AI Prompt设计', 18, BLUE_MAIN, True)

items_left = [
    '步骤1：明确理论定位',
    '  例Prompt："我研究灾害情境下的社交媒体信息扩散，',
    '  请梳理社会网络分析、弱关系理论、协同治理理论',
    '  在灾害研究中的应用现状，重点列出2000年后的',
    '  关键文献及其理论贡献。"',
    '',
    '步骤2：要求批判性对话',
    '  例Prompt："请在文献综述中比较Granovetter的',
    '  弱关系理论与Burt的结构洞理论在解释灾害信息',
    '  传播时的异同，指出既有研究的空白点。"',
    '',
    '步骤3：构建理论框架',
    '  例Prompt："基于上述文献，请帮我设计一个',
    '  整合弱关系理论、结构洞理论和协同治理理论的',
    '  分析框架，用文字描述理论之间的逻辑关系。"',
]
add_bullet_text(slide5, Inches(0.5), Inches(2.0), Inches(6.2), Inches(5.0), items_left, 12, BLACK)

# 右侧：实战案例
add_text_box(slide5, Inches(7.0), Inches(1.5), Inches(6), Inches(0.4),
             '▎实战案例：数字声援研究的理论框架', 18, BLUE_DARK, True)

add_card(slide5, Inches(7.0), Inches(2.1), Inches(5.8), Inches(1.5),
         '📖 文献综述示例',
         '本研究以Granovetter（1973）的弱关系理论为核心框架，'
         '结合Burt（2004）的结构洞理论和Ansell & Gash（2008）'
         '的协同治理理论，构建"结构-中介-治理"三维分析框架。'
         '这一框架的构建过程由AI协助完成：研究者提供理论基础，'
         'AI负责梳理文献脉络、生成综述初稿并标注文献来源。',
         BLACK, BLACK, WHITE)

add_card(slide5, Inches(7.0), Inches(3.9), Inches(5.8), Inches(1.5),
         '⚠️ 注意事项',
         '• AI生成的文献综述必须核实原始出处\n'
         '• 禁止AI虚构参考文献（幻觉问题）\n'
         '• 理论框架的创新点需研究者自主提出\n'
         '• AI适合"铺路"而非"指路"',
         ORANGE, BLACK, WHITE)

add_card(slide5, Inches(7.0), Inches(5.6), Inches(5.8), Inches(1.0),
         '💡 经验技巧',
         '先给AI一个"小样本"（2-3篇核心文献），'
         '让AI理解你的研究方向后再扩写，'
         '比一次性要求AI生成完整文献综述效果更好。',
         BLUE_MAIN, BLACK, WHITE)

# ===================================================================
# Slide 6: 数据分析AI写作
# ===================================================================
slide6 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide6, '模块一：数据分析怎么写', '数据概况描述与可视化解读')
add_bottom_bar(slide6)
add_page_number(slide6, 6)

add_text_box(slide6, Inches(0.5), Inches(1.5), Inches(6), Inches(0.4),
             '▎数据分析部分AI写作策略', 18, BLUE_MAIN, True)

items_left = [
    '策略1：结构化数据描述',
    '  例Prompt："我有54条微博数据，网络分析结果如下：',
    '  节点208个，边200条，密度0.0046。请帮我写一段',
    '  自洽的数据概况描述，解释这些指标的含义。"',
    '',
    '策略2：图表解读',
    '  例Prompt："度分布图显示右偏态——多数节点度值低',
    '  （1-3），少数节点度高（最高38）。请帮我分析',
    '  这一分布特征的学术意义，联系无标度网络理论。"',
    '',
    '策略3：数据与理论对话',
    '  例Prompt："我的研究发现Top1中介节点介数中心度',
    '  是Top2的2倍。请结合结构洞理论，分析这种',
    '  高度集中化的信息中介格局的理论含义。"',
]
add_bullet_text(slide6, Inches(0.5), Inches(2.0), Inches(6.2), Inches(5.0), items_left, 12, BLACK)

# 右侧：关键原则
add_text_box(slide6, Inches(7.0), Inches(1.5), Inches(6), Inches(0.4),
             '▎数据分析写作的三大原则', 18, BLUE_DARK, True)

principles = [
    ('原则一：先有数据，后有文字',
     'AI不能凭空生成数据。数据分析部分的写作必须'
     '建立在真实分析结果的基础上。正确流程：\n'
     '跑数据 → 整理关键指标 → 喂给AI → 润色成文。'),
    ('原则二：每张图/表配2-3段解读',
     'AI能帮你扩写，但核心发现需由研究者判断。'
     '建议结构：\n'
     '① 图表展示什么（描述）\n'
     '② 数据说明了什么（解读）\n'
     '③ 这与理论有什么关系（升华）'),
    ('原则三：保持数字准确',
     'AI可能"美化"数据。务必在Prompt中明确：\n'
     '"请严格使用我提供的数据，不要修改数值，'
     '不要编造统计结果。"'),
]

for i, (title, body) in enumerate(principles):
    y = Inches(2.1) + Inches(1.65) * i
    # 序号标签
    tag = slide6.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.0), y, Inches(1.5), Inches(0.35)
    )
    tag.fill.solid()
    tag.fill.fore_color.rgb = BLUE_MAIN
    tag.line.fill.background()
    tf = tag.text_frame
    tf.paragraphs[0].text = title
    tf.paragraphs[0].font.size = Pt(10)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.name = '微软雅黑'

    add_text_box(slide6, Inches(7.0), y + Inches(0.4), Inches(5.8), Inches(1.2),
                 body, 11, BLACK)

# ===================================================================
# Slide 7: 数据分析实战案例
# ===================================================================
slide7 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide7, '模块一：数据分析写作实战案例', '从数据到文字的全流程')
add_bottom_bar(slide7)
add_page_number(slide7, 7)

# 流程: 数据 → Prompt → AI输出 → 人工润色
flow_steps = [
    ('原始数据', '节点208，边200\n密度0.0046\n聚类系数0.074\n连通分量14个'),
    ('AI Prompt', '"网络密度仅为0.0046，\n请分析稀疏网络的\n信息传播含义，\n联系小世界理论"'),
    ('AI初稿', '网络呈现出典型的\n稀疏网络特征…\n信息通过少量关键\n节点实现跳跃扩散'),
    ('人工润色', '最终定稿：\n"转发网络呈现稀疏\n但高效的特征…\n度分布右偏态验证了\n无标度网络理论"'),
]

for i, (step, content) in enumerate(flow_steps):
    x = Inches(0.3) + Inches(3.25) * i

    # 步骤标题
    title_shape = slide7.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.5), Inches(3.0), Inches(0.5)
    )
    colors = [BLUE_DARK, BLUE_MAIN, BLUE_LIGHT, GREEN]
    title_shape.fill.solid()
    title_shape.fill.fore_color.rgb = colors[i]
    title_shape.line.fill.background()
    tf = title_shape.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].text = f'  Step {i+1}：{step}'
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.name = '微软雅黑'

    # 内容卡片
    card = slide7.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.2), Inches(3.0), Inches(2.5)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BLUE_PALE
    card.line.width = Pt(1)

    add_text_box(slide7, x + Inches(0.15), Inches(2.3), Inches(2.7), Inches(2.3),
                 content, 11, BLACK)

    # 箭头
    if i < 3:
        arrow = slide7.shapes.add_shape(
            MSO_SHAPE.RIGHT_ARROW, x + Inches(3.05), Inches(2.6), Inches(0.25), Inches(0.3)
        )
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = BLUE_LIGHT
        arrow.line.fill.background()

# 输出结果预览
add_text_box(slide7, Inches(0.5), Inches(5.0), Inches(12), Inches(0.3),
             '▎AI辅助数据分析写作的最终效果示例', 16, BLUE_DARK, True)

add_card(slide7, Inches(0.5), Inches(5.4), Inches(12.3), Inches(1.3),
         '📝 最终定稿段落（节选）',
         '"经过数据清洗和网络构建，本研究最终获得由208个节点和200条边构成的转发网络。'
         '网络整体密度为0.0046，这一组指标表明转发网络呈现出典型的稀疏网络特征——'
         '实际发生的转发连接仅占所有可能连接的0.46%，说明信息并非通过稠密的人际关系网络传播，'
         '而是通过少量关键节点实现跨群体的跳跃式扩散。"',
         BLACK, BLACK, WHITE)

# ===================================================================
# Slide 8: 研究发现与对策AI写作
# ===================================================================
slide8 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide8, '模块一：研究发现和对策怎么写', '结论提炼与对策建议')
add_bottom_bar(slide8)
add_page_number(slide8, 8)

# 左：结论撰写
add_text_box(slide8, Inches(0.5), Inches(1.5), Inches(6), Inches(0.4),
             '▎研究发现（结论）的AI写作方法', 18, BLUE_MAIN, True)

findings_items = [
    '要点1：先归纳后提炼',
    '  例Prompt："请根据以下4个分析结果，帮我归纳出',
    '  3条核心结论。要求：每条结论包含（1）具体发现',
    '  （2）理论对应（3）一句话概括。"',
    '',
    '要点2：与开头的研究问题首尾呼应',
    '  例Prompt："我的研究问题是数字声援如何扩散。',
    '  请在结论中明确回应这一核心问题，形成闭环。"',
    '',
    '要点3：突出理论贡献',
    '  例Prompt："请从拓展理论边界、提出分析框架、',
    '  提供量化证据三个角度，总结本研究的理论贡献。"',
]
add_bullet_text(slide8, Inches(0.5), Inches(2.0), Inches(6.2), Inches(4.5), findings_items, 12, BLACK)

# 右：对策建议
add_text_box(slide8, Inches(7.0), Inches(1.5), Inches(6), Inches(0.4),
             '▎对策建议的AI写作方法', 18, BLUE_DARK, True)

suggest_items = [
    '要点1：研究发现→对策建议的逻辑映射',
    '  例Prompt："研究发现网络高度依赖少数核心节点。',
    '  请基于这一发现，提出提升网络韧性的对策建议，',
    '  每条建议需明确说明对应的研究发现基础。"',
    '',
    '要点2：区分层次',
    '  建议AI按以下层次组织：\n'
    '  ① 微观（操作层面）→ 谁来做什么\n'
    '  ② 中观（制度层面）→ 建立什么机制\n'
    '  ③ 宏观（理念层面）→ 转变什么范式',
    '',
    '要点3：要求可操作性',
    '  例Prompt："请确保建议具体到可执行的程度，',
    '  包含实施主体、实施路径和预期效果，',
    '  避免空泛的政策口号。"',
]
add_bullet_text(slide8, Inches(7.0), Inches(2.0), Inches(6.2), Inches(4.5), suggest_items, 12, BLACK)

# ===================================================================
# Slide 9: 逻辑自洽整体构建 - 总览
# ===================================================================
slide9 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide9, '模块二：逻辑自洽整体构建', '各部分的逻辑链条与闭环设计')
add_bottom_bar(slide9)
add_page_number(slide9, 9)

# 论文结构流程图
flow_data = [
    ('问题的提出', '为何研究？\n研究什么问题？', BLUE_DARK),
    ('文献综述', '已有研究在哪？\n空白点在哪？', BLUE_MAIN),
    ('研究设计', '用什么方法？\n用什么数据？', BLUE_LIGHT),
    ('数据分析', '发现了什么？\n数据怎么说？', GREEN),
    ('结论讨论', '发现意味着什么？\n理论与实践意义？', ORANGE),
]

for i, (title, desc, color) in enumerate(flow_data):
    x = Inches(0.3) + Inches(2.6) * i
    # 圆角矩形节点
    node = slide9.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(2.3), Inches(1.6)
    )
    node.fill.solid()
    node.fill.fore_color.rgb = color
    node.line.fill.background()

    add_text_box(slide9, x + Inches(0.1), Inches(1.9), Inches(2.1), Inches(0.4),
                 title, 15, WHITE, True, PP_ALIGN.CENTER)
    add_text_box(slide9, x + Inches(0.1), Inches(2.3), Inches(2.1), Inches(0.9),
                 desc, 11, WHITE, False, PP_ALIGN.CENTER)

    # 箭头连接
    if i < 4:
        arrow = slide9.shapes.add_shape(
            MSO_SHAPE.RIGHT_ARROW, x + Inches(2.3), Inches(2.3), Inches(0.3), Inches(0.3)
        )
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = BLUE_PALE
        arrow.line.fill.background()

# 逻辑自洽检查清单
add_text_box(slide9, Inches(0.5), Inches(3.8), Inches(12), Inches(0.4),
             '▎逻辑自洽检查清单（可让AI逐项检查）', 18, BLUE_MAIN, True)

check_items = [
    '□ 研究问题→结论回应：结论是否直接回答了开头提出的每一个研究问题？',
    '□ 文献空白→理论贡献：理论贡献是否与文献综述中识别的空白点对应？',
    '□ 研究设计→数据分析：分析方法是否与数据特征匹配？分析结果是否回答了研究问题？',
    '□ 研究发现→对策建议：每条建议是否有对应的研究发现作为依据？',
    '□ 摘要→全文：摘要是否准确反映了全文各部分的要点？关键词是否涵盖核心概念？',
]
add_bullet_text(slide9, Inches(0.5), Inches(4.3), Inches(12), Inches(2.5), check_items, 13, BLACK)

# ===================================================================
# Slide 10: 逻辑自洽 - AI检查方法
# ===================================================================
slide10 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide10, '模块二：逻辑自洽的AI检查方法', '让AI帮你发现逻辑断层')
add_bottom_bar(slide10)
add_page_number(slide10, 10)

methods = [
    ('方法一：全文一致性检查',
     'Prompt示例：\n'
     '"请逐段检查以下论文各部分之间是否存在逻辑断层：\n'
     '（1）研究问题是否在数据分析中得到回应\n'
     '（2）文献综述的理论框架是否在分析中被使用\n'
     '（3）结论是否超出数据支持的范围\n'
     '（4）各章节标题与内容是否一致"',
     BLUE_DARK),
    ('方法二：论证链条追溯',
     'Prompt示例：\n'
     '"请对论文进行逆向论证链分析：从结论倒推，\n'
     '检查每条结论的前置依据是否在数据分析部分\n'
     '出现，每个分析结果是否有数据支撑，\n'
     '数据采集是否与研究设计一致。"',
     BLUE_MAIN),
    ('方法三：读者立场测试',
     'Prompt示例：\n'
     '"假设你是一个对该领域不熟悉的研究生，\n'
     '请逐节阅读以下论文并指出：哪些地方让你觉得\n'
     '跳跃（逻辑缺环）、哪些概念未定义、\n'
     '哪些论证需要更多证据支持。"',
     BLUE_LIGHT),
]

for i, (title, prompt, color) in enumerate(methods):
    x = Inches(0.4) + Inches(4.2) * i
    # 标题
    title_bar = slide10.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, x, Inches(1.5), Inches(3.9), Inches(0.5)
    )
    title_bar.fill.solid()
    title_bar.fill.fore_color.rgb = color
    title_bar.line.fill.background()
    tf = title_bar.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].text = f'  {title}'
    tf.paragraphs[0].font.size = Pt(14)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.name = '微软雅黑'

    # Prompt框
    prompt_box = slide10.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.2), Inches(3.9), Inches(3.8)
    )
    prompt_box.fill.solid()
    prompt_box.fill.fore_color.rgb = WHITE
    prompt_box.line.color.rgb = BLUE_PALE
    prompt_box.line.width = Pt(1)

    add_text_box(slide10, x + Inches(0.2), Inches(2.3), Inches(3.5), Inches(3.6),
                 prompt, 12, BLACK)

# 底部提示
add_text_box(slide10, Inches(0.5), Inches(6.2), Inches(12), Inches(0.6),
             '💡 提示：建议将三种方法组合使用。先用方法三整体诊断，再用方法一逐节验证，最后用方法二深度追溯。'
             '每次AI检查后，根据反馈修正论文，然后再次检查，形成"写→查→改"循环。',
             13, BLUE_MAIN, True)

# ===================================================================
# Slide 11: AI全文检查清单
# ===================================================================
slide11 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide11, '模块三：AI全文检查清单', '系统性地让AI进行质量检查')
add_bottom_bar(slide11)
add_page_number(slide11, 11)

# 四类检查
checks = [
    ('学术规范检查', [
        '□ 摘要是否包含背景-目的-方法-结果-结论完整要素',
        '□ 关键词是否覆盖核心概念（3-5个）',
        '□ 参考文献格式是否统一且规范',
        '□ 图表编号和标题是否规范',
        '□ 各级标题格式是否一致',
    ]),
    ('逻辑一致性检查', [
        '□ 研究问题与结论是否首尾呼应',
        '□ 文献综述的理论在分析中是否被使用',
        '□ 数据分析的结果是否支撑研究发现',
        '□ 对策建议是否有研究发现作为依据',
        '□ 各章节之间的过渡是否自然',
    ]),
    ('数据准确性检查', [
        '□ 文中所有数据是否与原始分析结果一致',
        '□ 图表中的数据与正文描述是否匹配',
        '□ 统计指标的名称和单位是否正确',
        '□ 百分比/比例计算是否准确',
        '□ 数据的时间范围和样本量是否一致',
    ]),
    ('语言表达检查', [
        '□ 是否存在口语化表达需要改为学术用语',
        '□ 长句是否需要拆分提高可读性',
        '□ 是否存在歧义或模糊表述',
        '□ 专业术语使用是否准确一致',
        '□ 是否存在不必要的重复表述',
    ]),
]

for check_idx, (check_title, items) in enumerate(checks):
    col = check_idx % 2
    row = check_idx // 2
    x = Inches(0.4) + Inches(6.3) * col
    y = Inches(1.5) + Inches(2.8) * row

    # 标题
    title_bar = slide11.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, x, y, Inches(5.9), Inches(0.4)
    )
    title_bar.fill.solid()
    title_bar.fill.fore_color.rgb = BLUE_MAIN
    title_bar.line.fill.background()
    tf = title_bar.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].text = f'  {check_title}'
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.name = '微软雅黑'

    # 内容
    for i, item in enumerate(items):
        add_text_box(slide11, x + Inches(0.2), y + Inches(0.45) + Inches(0.32) * i,
                     Inches(5.7), Inches(0.3), item, 11, BLACK)

# ===================================================================
# Slide 12: 与标杆论文的对标
# ===================================================================
slide12 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide12, '模块三：与标杆论文的对标方法', '让AI帮你进行结构化比较')
add_bottom_bar(slide12)
add_page_number(slide12, 12)

add_text_box(slide12, Inches(0.5), Inches(1.5), Inches(6), Inches(0.4),
             '▎AI辅助对标分析的操作流程', 18, BLUE_MAIN, True)

steps = [
    'Step 1：选择标杆论文',
    '  选取2-3篇本研究领域的高水平论文（如权威期刊）。',
    '  提取其标题、摘要、结构、关键发现。',
    '',
    'Step 2：设计对标维度',
    '  例Prompt："请从以下维度逐项对比两篇论文：\n'
    '  ① 研究问题的表述方式\n'
    '  ② 理论框架的构建方法\n'
    '  ③ 数据分析的深度和呈现方式\n'
    '  ④ 结论的提炼和升华高度"',
    '',
    'Step 3：生成对标报告',
    '  例Prompt："根据以上对标结果，请指出本研究在\n'
    '  哪些方面达到了标杆水平，哪些方面仍有差距，\n'
    '  并给出具体的改进建议。"',
]
add_bullet_text(slide12, Inches(0.5), Inches(2.0), Inches(6.2), Inches(5.0), steps, 12, BLACK)

# 右侧：对标维度表
add_text_box(slide12, Inches(7.0), Inches(1.5), Inches(6), Inches(0.4),
             '▎对标维度示例', 18, BLUE_DARK, True)

table_data = [
    ['对标维度', '标杆论文', '本文现状', '改进空间'],
    ['问题提出', '从具体现象上升到\n理论问题', '描述了现象但\n理论升华不足', '增加理论问题\n的提炼深度'],
    ['文献综述', '与后续分析形成\n对话关系', '文献罗列较多\n与分析关联弱', '每节结尾点明与\n本研究的关系'],
    ['数据分析', '每张图配2-3段\n深度解读', '有图表和基本\n描述', '增加理论联系\n和深层解读'],
    ['理论贡献', '明确提出3个\n理论贡献点', '有贡献总结但\n不够鲜明', '从"拓展/提出/\n丰富"三个角度写'],
    ['对策建议', '每条建议都基于\n具体研究发现', '建议与发现的\n对应关系不够清', '建立"发现→建议"\n的一一映射'],
]

rows, cols = len(table_data), len(table_data[0])
table = slide12.shapes.add_table(rows, cols, Inches(6.8), Inches(2.1),
                                  Inches(6.2), Inches(4.0)).table
col_widths = [1.2, 1.6, 1.6, 1.8]
for i, w in enumerate(col_widths):
    table.columns[i].width = Inches(w)

for r in range(rows):
    for c in range(cols):
        cell = table.cell(r, c)
        cell.text = table_data[r][c]
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.size = Pt(9)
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

# ===================================================================
# Slide 13: AI写作Prompt模板汇总
# ===================================================================
slide13 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide13, 'Prompt模板汇总', 'AI辅助学术写作的关键Prompt')
add_bottom_bar(slide13)
add_page_number(slide13, 13)

prompts = [
    ('文献综述类', [
        '"请梳理[理论/领域]在[研究情境]中的研究现状，列出关键文献并比较其理论贡献"',
        '"请找出既有研究的空白点和不足之处，为本研究提供切入点"',
        '"请帮我设计一个整合[X理论]和[Y理论]的分析框架，说明各部分之间的逻辑关系"',
    ]),
    ('数据分析类', [
        '"请根据以下网络分析数据，写一段数据概况描述，解释各指标含义：[插入数据]"',
        '"图[X]显示了[描述图表内容]，请分析这一发现的学术意义，联系[相关理论]"',
        '"请比较以下两组数据的差异，并从[理论视角]解释差异的原因"',
    ]),
    ('结论建议类', [
        '"请根据以上[X]个分析发现，归纳出[Y]条核心结论，每条结论需包含发现+理论+概括"',
        '"请确保每条结论都回应了开头提出的研究问题，形成首尾呼应"',
        '"请基于研究发现[X]，提出可操作的对策建议，包含实施主体和实施路径"',
    ]),
    ('检查对标类', [
        '"请逐段检查论文各部分之间的逻辑一致性，找出论证断层"',
        '"请从[维度1][维度2][维度3]对比本论文与标杆论文的差异"',
        '"请检查文中所有数据是否与原始结果一致，是否存在不一致或夸大表述"',
    ]),
]

for cat_idx, (cat_name, prompt_list) in enumerate(prompts):
    col = cat_idx % 2
    row = cat_idx // 2
    x = Inches(0.4) + Inches(6.3) * col
    y = Inches(1.4) + Inches(2.9) * row

    # 分类标题
    cat_bar = slide13.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, x, y, Inches(5.9), Inches(0.4)
    )
    cat_bar.fill.solid()
    cat_bar.fill.fore_color.rgb = BLUE_DARK
    cat_bar.line.fill.background()
    tf = cat_bar.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].text = f'  {cat_name}'
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.name = '微软雅黑'

    for i, prompt in enumerate(prompt_list):
        box = slide13.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.1), y + Inches(0.5) + Inches(0.7) * i,
            Inches(5.7), Inches(0.6)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = BLUE_PALE
        box.line.width = Pt(0.5)
        add_text_box(slide13, x + Inches(0.2), y + Inches(0.5) + Inches(0.7) * i,
                     Inches(5.4), Inches(0.6),
                     f'Prompt {i+1}: {prompt}', 10, BLACK)

# ===================================================================
# Slide 14: AI写作的最佳实践与注意事项
# ===================================================================
slide14 = prs.slides.add_slide(prs.slide_layouts[6])
add_decorated_title(slide14, 'AI辅助学术写作的最佳实践', '注意事项与常见陷阱')
add_bottom_bar(slide14)
add_page_number(slide14, 14)

# 左侧：DOs
add_text_box(slide14, Inches(0.5), Inches(1.5), Inches(3), Inches(0.4),
             '✅ 应该做', 20, GREEN, True)

dos = [
    '将AI作为"扩写助手"',
    '  先写要点和逻辑，让AI润色扩写',
    '',
    '提供结构化Prompt',
    '  明确角色、任务、格式、约束条件',
    '',
    '分步迭代而非一步到位',
    '  先框架→再段落→最后润色',
    '',
    '每次只让AI做一件事',
    '  写文献综述时不要求同时做分析',
    '',
    '人工核实所有数据和引用',
    '  AI会"幻觉"不存在的研究和数字',
]
add_bullet_text(slide14, Inches(0.5), Inches(2.0), Inches(5.5), Inches(4.5), dos, 12, BLACK)

# 右侧：DONTs
add_text_box(slide14, Inches(7.0), Inches(1.5), Inches(3), Inches(0.4),
             '❌ 不要做', 20, ORANGE, True)

donts = [
    '不要直接使用AI的初稿',
    '  AI的文字需要人工审核和修改',
    '',
    '不要跳过数据验证',
    '  AI可能"美化"数据，必须核实原始数据',
    '',
    '不要问模糊的问题',
    '  "帮我写好论文"→效果极差',
    '  "帮我写文献综述的2.1节，\n  重点分析XXX理论"→效果好',
    '',
    '不要忽视学术伦理',
    '  AI是辅助工具，不是代写工具',
    '  需在论文中声明AI使用情况',
    '',
    '不要一次性塞太多内容',
    '  超出上下文窗口→质量下降',
    '  分段输入、分段处理',
]
add_bullet_text(slide14, Inches(7.0), Inches(2.0), Inches(5.5), Inches(4.5), donts, 12, BLACK)

# ===================================================================
# Slide 15: 致谢
# ===================================================================
slide15 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg_rect(slide15, BLUE_DARK)

line15 = slide15.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(3), Inches(2.0), Inches(7), Inches(0.04)
)
line15.fill.solid(); line15.fill.fore_color.rgb = BLUE_LIGHT; line15.line.fill.background()

add_text_box(slide15, Inches(1), Inches(2.3), Inches(11), Inches(1.2),
             '感谢聆听', 48, WHITE, True, PP_ALIGN.CENTER)
add_text_box(slide15, Inches(1), Inches(3.7), Inches(11), Inches(0.6),
             '欢迎实践AI辅助学术写作', 24, BLUE_LIGHT, False, PP_ALIGN.CENTER)

# 三个核心要点回顾
key_points = [
    '✦ 模块一：文献综述→数据分析→发现与对策，各环节AI写作方法',
    '✦ 模块二：研究问题→结论→对策的逻辑闭环与一致性检查',
    '✦ 模块三：AI全文检查清单 + 标杆论文结构化对标',
]
for i, kp in enumerate(key_points):
    y = Inches(4.8) + Inches(0.5) * i
    add_text_box(slide15, Inches(1.5), y, Inches(10), Inches(0.4),
                 kp, 14, BLUE_PALE, False, PP_ALIGN.CENTER)

add_text_box(slide15, Inches(1), Inches(6.5), Inches(11), Inches(0.4),
             'AI辅助学术写作实战研究  |  以"数字声援"研究为例  |  2025年6月', 12, BLUE_PALE, False, PP_ALIGN.CENTER)

add_page_number(slide15, 15)

# ===== 保存 =====
output_path = 'output/课堂汇报_数字声援信息扩散机制.pptx'
prs.save(output_path)
print(f'PPT 已生成: {output_path}')
print(f'  共 {len(prs.slides)} 页')
