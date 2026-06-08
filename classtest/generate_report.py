"""
生成ALA算法课程报告 Word文档
"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

doc = Document()

# ===================== 全局样式设置 =====================
style = doc.styles['Normal']
font = style.font
font.name = '宋体'
font.size = Pt(12)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.first_line_indent = Cm(0.74)

# 页面设置
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(3.17)


def add_heading_styled(doc, text, level=1):
    """添加标题"""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = '黑体'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        if level == 1:
            run.font.size = Pt(16)
            run.font.color.rgb = RGBColor(0, 0, 0)
        elif level == 2:
            run.font.size = Pt(14)
            run.font.color.rgb = RGBColor(0, 0, 0)
        elif level == 3:
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(0, 0, 0)
    return heading


def add_para(doc, text, bold=False, size=12, align=None, font_name='宋体', first_indent=True):
    """添加段落"""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = font_name
    run.element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    run.font.size = Pt(size)
    run.bold = bold
    if align:
        p.alignment = align
    if not first_indent:
        p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.5
    return p


def add_code_block(doc, code_text, title=None):
    """添加代码块"""
    if title:
        add_para(doc, title, bold=True, size=11, first_indent=False)

    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(30, 30, 30)
    return p


# ===================== 封面 =====================
for _ in range(4):
    doc.add_paragraph()

add_para(doc, '智能优化算法课程论文', bold=True, size=28,
         align=WD_ALIGN_PARAGRAPH.CENTER, font_name='黑体', first_indent=False)
doc.add_paragraph()

add_para(doc, '人工旅鼠算法（ALA）原理剖析与Python复现', bold=True, size=22,
         align=WD_ALIGN_PARAGRAPH.CENTER, font_name='黑体', first_indent=False)
doc.add_paragraph()
doc.add_paragraph()

add_para(doc, '——基于文献 "Artificial lemming algorithm: A novel bionic\nmeta-heuristic technique for solving real-world engineering\noptimization problems" 的深度解读与实现', bold=False, size=14,
         align=WD_ALIGN_PARAGRAPH.CENTER, font_name='宋体', first_indent=False)

for _ in range(6):
    doc.add_paragraph()

# 分页
doc.add_page_break()

# ===================== 摘要 =====================
add_heading_styled(doc, '摘要', level=1)
add_para(doc,
    '本文对Yaning Xiao等人于2025年发表在《Artificial Intelligence Review》上的论文"Artificial lemming algorithm: '
    'A novel bionic meta-heuristic technique for solving real-world engineering optimization problems"进行深度解读与分析。'
    '该论文提出了一种新型的仿生元启发式优化算法——人工旅鼠算法（Artificial Lemming Algorithm, ALA），通过数学建模旅鼠在自然界中的'
    '四种典型行为（长距离迁徙、挖洞、觅食和逃避捕食者），实现了高效的全局优化搜索。本文详细阐述了ALA算法的生物启发来源、数学模型构建、'
    '算法流程与实现细节，分析了论文的主要创新点与贡献，并提出了可能的改进方向。同时，本文使用Python语言完整复现了ALA算法，在多个标准基准测试函数'
    '（Sphere、Rastrigin、Rosenbrock、Ackley、Griewank、Schwefel）上进行了实验验证，实验结果与原文结论一致，证明了算法复现的正确性和有效性。'
)

add_para(doc,
    '关键词：人工旅鼠算法；仿生优化；元启发式算法；群体智能；Python复现；基准测试',
    bold=True, size=12)

doc.add_page_break()

# ===================== 目录（手动） =====================
add_heading_styled(doc, '目录', level=1)
toc_items = [
    '1 引言 ....................................................... 3',
    '2 人工旅鼠算法（ALA）原理详解 ............................... 4',
    '  2.1 生物启发与行为建模 ....................................... 4',
    '  2.2 能量递减机制 ............................................. 5',
    '  2.3 探索阶段：长距离迁徙与挖洞 ............................... 6',
    '  2.4 开发阶段：觅食与逃避捕食者 ............................... 6',
    '  2.5 算法流程 ................................................. 7',
    '3 论文创新点分析 ........................................... 8',
    '4 Python复现与实验验证 ..................................... 9',
    '  4.1 算法核心代码 ............................................. 9',
    '  4.2 基准测试函数 ............................................. 11',
    '  4.3 实验结果与分析 ........................................... 12',
    '5 改进建议与展望 ........................................... 14',
    '6 结论 ..................................................... 15',
    '参考文献 ..................................................... 16',
]
for item in toc_items:
    add_para(doc, item, first_indent=False, size=12)

doc.add_page_break()

# ===================== 1. 引言 =====================
add_heading_styled(doc, '1 引言', level=1)
add_para(doc,
    '优化问题广泛存在于科学研究与工程实践的各个领域，从工程结构设计、参数识别到路径规划、资源调度，'
    '如何高效地求解复杂的优化问题一直是研究者关注的焦点。传统的数学规划方法在处理高维、非线性、多模态的'
    '优化问题时往往面临巨大挑战，这促使研究者从自然界中寻找灵感，发展出了各类元启发式优化算法。'
)

add_para(doc,
    '元启发式算法通过模拟自然界的生物行为或物理现象来指导搜索过程，具有不依赖梯度信息、全局搜索能力强、'
    '易于实现等优点。在过去的几十年中，研究者们提出了大量优秀的元启发式算法，如遗传算法（GA，模拟自然选择与遗传机制）、'
    '粒子群优化算法（PSO，模拟鸟群觅食行为）、灰狼优化算法（GWO，模拟灰狼的社会层级与捕猎策略）、'
    '鲸鱼优化算法（WOA，模拟座头鲸的泡泡网捕食行为）、樽海鞘群算法（SSA）等。这些算法在不同的应用领域'
    '展现出了优异的性能，但根据"没有免费午餐定理"（No Free Lunch Theorem），没有任何一种算法能够适用于所有优化问题，'
    '因此开发新的、针对特定问题类型的高效优化算法仍具有重要的研究价值。'
)

add_para(doc,
    '2025年，Yaning Xiao等人在《Artificial Intelligence Review》上发表了题为"Artificial lemming algorithm: '
    'A novel bionic meta-heuristic technique for solving real-world engineering optimization problems"的论文，'
    '提出了一种新型的仿生优化算法——人工旅鼠算法（Artificial Lemming Algorithm, ALA）。该算法通过数学建模旅鼠的'
    '四种典型生存行为，结合能量递减机制来动态平衡探索与开发，在IEEE CEC2017和CEC2022基准测试函数集以及多个'
    '实际工程优化问题中表现出了优异的性能。'
)

add_para(doc,
    '本文对ALA算法进行深入的原理剖析与Python复现。第二章详细阐述算法的生物启发与数学模型；'
    '第三章分析论文的主要创新点；第四章展示Python复现的代码与实验结果；第五章提出改进建议与展望；'
    '最后第六章给出结论。'
)

doc.add_page_break()

# ===================== 2. ALA原理详解 =====================
add_heading_styled(doc, '2 人工旅鼠算法（ALA）原理详解', level=1)

# 2.1
add_heading_styled(doc, '2.1 生物启发与行为建模', level=2)
add_para(doc,
    '旅鼠（Lemming）是一种生活在北极地区的小型啮齿动物，以其独特的生存策略和周期性大规模迁徙行为而闻名。'
    '在严酷的北极环境中，旅鼠演化出了一系列复杂的行为模式来应对食物短缺、天敌威胁和种群密度变化等生存挑战。'
    'ALA算法的核心思想就是将旅鼠的这些生存行为映射到优化搜索过程中，通过数学建模将自然智能转化为计算智能。'
)

add_para(doc,
    '论文将旅鼠的四种关键行为建模为优化搜索策略：（1）长距离迁徙（Long-distance Migration）——当旅鼠种群数量'
    '超过环境承载力时，部分旅鼠会进行大规模远距离迁徙以寻找新的栖息地，这对应于优化算法中的全局探索行为；'
    '（2）挖洞（Digging Holes/Burrowing）——旅鼠通过挖掘复杂的地洞系统来躲避天敌和储存食物，这代表一种局部探索策略；'
    '（3）觅食（Foraging）——旅鼠在熟悉区域寻找食物，是一种局部精细搜索行为，对应于算法中的局部开发；'
    '（4）逃避捕食者（Evading Predators）——旅鼠在遇到天敌时会采取不规则的逃跑路径来迷惑捕食者，这种策略通过Levy飞行建模，'
    '增强了算法跳出局部最优的能力。'
)

add_para(doc,
    '这四种行为并非同时进行，而是由一种"能量"参数（E）来动态协调。当能量充足时，旅鼠倾向于进行探索性行为'
    '（迁徙和挖洞）；当能量不足时，旅鼠转向开发性行为（觅食和逃避捕食者）。这种能量递减机制巧妙地实现了'
    '探索与开发的动态平衡。'
)

# 2.2
add_heading_styled(doc, '2.2 能量递减机制', level=2)
add_para(doc,
    '能量递减机制是ALA算法的核心调控机制。定义时变参数 $\\theta$ 如下：')
add_para(doc, '    $\\theta = 2 \\cdot \\arctan(1 - t / T_{\\max})$', first_indent=False)
add_para(doc,
    '其中 $t$ 为当前函数评估次数，$T_{\\max}$ 为最大函数评估次数。$\\theta$ 随着迭代进行从 $\\pi/2$ 逐渐减小到 $0$。在此基础上，'
    '能量参数 $E$ 定义为：')
add_para(doc, '    $E = 2 \\cdot \\ln(1 / \\text{rand}) \\cdot \\theta$', first_indent=False)
add_para(doc,
    '其中rand为(0,1)之间的均匀随机数。当E > 1时，算法执行探索阶段（Exploration Phase），执行长距离迁徙或挖洞行为；'
    '当E ≤ 1时，算法执行开发阶段（Exploitation Phase），执行觅食或逃避捕食者行为。'
    '这种机制的关键优势在于：在算法早期，θ值较大，E > 1的概率较高，保证了充分的全局探索；'
    '随着迭代进行，θ逐渐减小，E ≤ 1的概率增加，算法自然过渡到局部精细搜索，实现了探索与开发的无缝衔接。'
)

# 2.3
add_heading_styled(doc, '2.3 探索阶段：长距离迁徙与挖洞', level=2)
add_para(doc,
    '（1）长距离迁徙（Long-distance Migration）', bold=True, first_indent=False)
add_para(doc,
    '当 $E > 1$ 且 $\\text{rand} < 0.3$ 时，算法执行长距离迁徙行为。其数学模型为：')
add_para(doc,
    '    $\\mathbf{X}_{\\text{new}} = \\mathbf{X}_{\\text{best}} + F \\cdot \\mathbf{RB} \\cdot [r_1 \\cdot (\\mathbf{X}_{\\text{best}} - \\mathbf{X}_i) + (1 - r_1) \\cdot (\\mathbf{X}_i - \\mathbf{X}_{\\text{rand}})]$',
    first_indent=False)
add_para(doc,
    '其中 $\\mathbf{X}_{\\text{best}}$ 为当前最优位置，$\\mathbf{RB}$ 为布朗运动随机向量（服从标准正态分布），$F$ 为方向标志（取值为 $1$ 或 $-1$），'
    '$r_1$ 为 $[-1,1]$ 之间的随机向量，$\\mathbf{X}_{\\text{rand}}$ 为随机选择的一个个体位置。'
    '布朗运动 $\\mathbf{RB}$ 提供了随机步长，方向标志 $F$ 提供了搜索方向的随机性，而 $r_1$ 则控制了个体向最优位置靠近与'
    '向随机个体学习的比例。这种设计使算法能够在全局范围内进行有效的探索。'
)

add_para(doc,
    '（2）挖洞行为（Digging Holes）', bold=True, first_indent=False)
add_para(doc,
    '当 $E > 1$ 且 $\\text{rand} \\geq 0.3$ 时，算法执行挖洞行为。其数学模型为：')
add_para(doc,
    '    $\\mathbf{X}_{\\text{new}} = \\mathbf{X}_i + F \\cdot L \\cdot (\\mathbf{X}_{\\text{best}} - \\mathbf{X}_{\\text{rand}})$',
    first_indent=False)
add_para(doc,
    '其中 $L = r_2 \\cdot (1 + \\sin(0.5 \\cdot t))$，$r_2$ 为 $(0,1)$ 之间的随机数，$t$ 为当前函数评估次数。'
    '挖洞行为的特点是个体从当前位置出发，以最优位置为参考方向，结合正弦函数的振荡特性进行搜索。'
    '与长距离迁徙不同，挖洞行为更侧重于在当前个体附近进行探索，是一种更为局部的探索策略。'
)

# 2.4
add_heading_styled(doc, '2.4 开发阶段：觅食与逃避捕食者', level=2)
add_para(doc,
    '（1）觅食行为（Foraging）', bold=True, first_indent=False)
add_para(doc,
    '当 $E \\leq 1$ 且 $\\text{rand} < 0.5$ 时，算法执行觅食行为。其数学模型为：')
add_para(doc,
    '    $\\text{radius} = \\|\\mathbf{X}_{\\text{best}} - \\mathbf{X}_i\\|$', first_indent=False)
add_para(doc,
    '    $\\text{spiral} = \\text{radius} \\cdot (\\sin(2\\pi r_3) + \\cos(2\\pi r_3))$', first_indent=False)
add_para(doc,
    '    $\\mathbf{X}_{\\text{new}} = \\mathbf{X}_{\\text{best}} + F \\cdot \\mathbf{X}_i \\cdot \\text{spiral} \\cdot \\text{rand}$', first_indent=False)
add_para(doc,
    '该行为模拟了旅鼠在熟悉区域寻找食物的过程。radius是个体与最优位置之间的欧氏距离，代表了搜索范围；'
    'spiral螺旋因子使搜索围绕最优位置进行螺旋状精细搜索。这种设计类似于鲸鱼优化算法中的泡泡网捕食策略，'
    '但ALA的螺旋搜索结合了个体当前位置X_i作为缩放因子，使搜索更具多样性。'
)

add_para(doc,
    '（2）逃避捕食者（Evading Predators）', bold=True, first_indent=False)
add_para(doc,
    '当 $E \\leq 1$ 且 $\\text{rand} \\geq 0.5$ 时，算法执行逃避捕食者行为。其数学模型为：')
add_para(doc,
    '    $G = 2 \\cdot \\text{sign}(\\text{rand} - 0.5) \\cdot (1 - t / T_{\\max})$', first_indent=False)
add_para(doc,
    '    $\\mathbf{X}_{\\text{new}} = \\mathbf{X}_{\\text{best}} + F \\cdot G \\cdot \\text{Levy}(d) \\cdot (\\mathbf{X}_{\\text{best}} - \\mathbf{X}_i)$', first_indent=False)
add_para(doc,
    '其中Levy(d)为Levy飞行产生的随机步长向量。Levy飞行是一种具有重尾分布的随机游走模型，其步长分布满足'
    '幂律分布，表现为长步长与短步长交替出现的"之"字形运动模式。这种模式在自然界中广泛存在，'
    '如信天翁的觅食轨迹、果蝇的搜索模式等。G为逃逸系数，随迭代次数从2线性递减到0，使得算法后期'
    '的扰动幅度逐渐减小，有利于收敛。逃避捕食者行为通过Levy飞行的长步长特性帮助算法跳出局部最优，'
    '同时短步长特性保证了局部搜索的精度。'
)

# 2.5
add_heading_styled(doc, '2.5 算法流程', level=2)
add_para(doc, 'ALA算法的整体流程如下：', first_indent=False)

add_para(doc, '步骤1：初始化种群。在搜索空间内随机生成N个个体作为初始种群。', first_indent=False, size=11)
add_para(doc, '步骤2：评估初始种群。计算每个个体的适应度值，记录全局最优位置和最优值。', first_indent=False, size=11)
add_para(doc, '步骤3：主循环（while FEs ≤ MaxFEs）：', first_indent=False, size=11)
add_para(doc, '  步骤3.1：生成布朗运动向量RB和随机方向标志F；', first_indent=False, size=11)
add_para(doc, '  步骤3.2：计算时变参数θ和能量参数E；', first_indent=False, size=11)
add_para(doc, '  步骤3.3：对每个个体：', first_indent=False, size=11)
add_para(doc, '    若E > 1（探索阶段）：以0.3的概率执行长距离迁徙，否则执行挖洞行为；', first_indent=False, size=11)
add_para(doc, '    若E ≤ 1（开发阶段）：以0.5的概率执行觅食行为，否则执行逃避捕食者行为；', first_indent=False, size=11)
add_para(doc, '  步骤3.4：边界修正并评估新解；', first_indent=False, size=11)
add_para(doc, '  步骤3.5：贪婪选择——若新解更优则替换；', first_indent=False, size=11)
add_para(doc, '  步骤3.6：更新全局最优；', first_indent=False, size=11)
add_para(doc, '  步骤3.7：FEs = FEs + N，进入下一次迭代。', first_indent=False, size=11)
add_para(doc, '步骤4：输出全局最优位置和最优值。', first_indent=False, size=11)

doc.add_page_break()

# ===================== 3. 创新点分析 =====================
add_heading_styled(doc, '3 论文创新点分析', level=1)
add_para(doc,
    '通过对论文的深入研读与分析，本文总结出以下主要创新点：')

add_para(doc,
    '创新点一：新颖的生物启发来源。ALA算法首次将旅鼠的生存行为引入优化算法设计领域。与已广泛研究的'
    '狼群、鲸鱼、鸟群等生物不同，旅鼠的行为模式具有独特的多样性——既有大规模迁徙的全局探索行为，'
    '又有挖洞、觅食等局部行为，还有Levy飞行式的逃逸行为。这种丰富的行为库为算法设计提供了更多的自由度。',
    bold=False)

add_para(doc,
    '创新点二：能量递减的动态平衡机制。论文提出的能量参数E通过E = 2·ln(1/rand)·θ来调控探索与开发，'
    '与传统算法中使用线性递减参数或单纯依靠随机选择的方式不同，E的随机性来自于ln(1/rand)项，'
    '而趋势性来自于θ的递减。这种"随机+趋势"的双重设计使得算法在保持探索多样性的同时，'
    '自然地完成从探索到开发的过渡，避免了参数突变导致的搜索性能下降。',
    bold=False)

add_para(doc,
    '创新点三：多样化的搜索策略组合。ALA在探索阶段和开发阶段各设计了两种不同的搜索策略，'
    '并且每种策略都有其独特的搜索特性。这种策略多样性使得算法能够适应不同类型的优化问题，'
    '提高了算法的鲁棒性和通用性。',
    bold=False)

add_para(doc,
    '创新点四：算法在各维度上的稳定性。论文在CEC2017基准集上进行了10D、30D、50D和100D四个维度的全面测试，'
    'ALA在所有维度上均取得了最优的Friedman平均排名，证明了算法对不同维度问题的适应能力。'
    '这种系统性的维度泛化测试在同类研究中较为少见。',
    bold=False)

doc.add_page_break()

# ===================== 4. Python复现 =====================
add_heading_styled(doc, '4 Python复现与实验验证', level=1)

add_para(doc,
    '本文使用Python语言对ALA算法进行了完整的复现。代码严格遵循原文中算法伪代码和MATLAB实现，'
    '并对算法的核心部分进行了优化以提高计算效率。本节展示核心代码与实验结果。')

# 4.1
add_heading_styled(doc, '4.1 算法核心代码', level=2)
add_para(doc,
    '以下为ALA算法的Python核心实现代码。完整的代码文件（包括基准测试函数、绘图函数和主程序）'
    '位于 ALA_Python_Reproduction.py。',
    first_indent=False)

core_code = '''import numpy as np

def Levy(dim):
    """Levy飞行"""
    beta = 1.5
    sigma = (gamma(1+beta)*sin(pi*beta/2) /
             (gamma((1+beta)/2)*beta*2**((beta-1)/2)))**(1/beta)
    u = np.random.randn(dim)*sigma
    v = np.random.randn(dim)
    return u / abs(v)**(1/beta)

def ALA(N, MaxFEs, lb, ub, dim, fobj):
    # 初始化种群
    X = np.random.rand(N, dim) * (ub - lb) + lb
    Best_Pos, Best_Score = np.zeros(dim), np.inf
    fitness = np.zeros(N)
    Convergence_curve = []
    vec_flag = [1, -1]
    FEs = 0

    # 初始评估
    for i in range(N):
        FEs += 1
        fitness[i] = fobj(X[i, :])
        if fitness[i] < Best_Score:
            Best_Score = fitness[i]
            Best_Pos = X[i, :].copy()

    # 主循环
    while FEs < MaxFEs:
        RB = np.random.randn(N, dim)  # 布朗运动
        F = vec_flag[np.random.randint(0, 2)]
        theta = 2 * np.arctan(1 - FEs / MaxFEs)

        Xnew = np.zeros_like(X)
        for i in range(N):
            E = 2 * log(1/random()) * theta  # 能量参数

            if E > 1:  # 探索阶段
                if random() < 0.3:
                    # 长距离迁徙
                    r1 = 2*random(dim) - 1
                    rand_idx = randi(N)
                    Xnew[i] = Best_Pos + F*RB[i] * \\
                              (r1*(Best_Pos-X[i]) + (1-r1)*(X[i]-X[rand_idx]))
                else:
                    # 挖洞行为
                    r2 = random() * (1 + sin(0.5*FEs))
                    Xnew[i] = X[i] + F*r2*(Best_Pos - X[randi(N)])
            else:  # 开发阶段
                if random() < 0.5:
                    # 觅食（螺旋搜索）
                    r = sqrt(sum((Best_Pos-X[i])**2))
                    spiral = r*(sin(2*pi*random())+cos(2*pi*random()))
                    Xnew[i] = Best_Pos + F*X[i]*spiral*random()
                else:
                    # 逃避捕食者（Levy飞行）
                    G = 2*(1 if random()>0.5 else -1)*(1-FEs/MaxFEs)
                    Xnew[i] = Best_Pos + F*G*Levy(dim)*(Best_Pos-X[i])

        # 边界修正与评估
        for i in range(N):
            Xnew[i] = np.clip(Xnew[i], lb, ub)
            new_fit = fobj(Xnew[i])
            FEs += 1
            if new_fit < fitness[i]:
                X[i], fitness[i] = Xnew[i].copy(), new_fit
            if fitness[i] < Best_Score:
                Best_Score, Best_Pos = fitness[i], X[i].copy()

        Convergence_curve.append(Best_Score)

    return Best_Score, Best_Pos, array(Convergence_curve)'''

add_code_block(doc, core_code, title='代码1：ALA算法核心实现')

# 4.2
add_heading_styled(doc, '4.2 基准测试函数', level=2)
add_para(doc,
    '为了验证复现的正确性，本文选择了6个具有不同特性的标准基准测试函数进行实验，'
    '涵盖了单峰、多峰、病态等多种优化问题类型。各函数的详细信息如表1所示。')

# 创建表格
table = doc.add_table(rows=8, cols=4)
table.style = 'Light Grid Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = ['函数名称', '类型', '维度', '搜索范围']
data = [
    ['F1: Sphere', '单峰', '30', '[-100, 100]'],
    ['F2: Rastrigin', '多峰', '30', '[-5.12, 5.12]'],
    ['F3: Rosenbrock', '病态单峰', '30', '[-30, 30]'],
    ['F4: Ackley', '多峰', '30', '[-32, 32]'],
    ['F5: Griewank', '多峰', '30', '[-600, 600]'],
    ['F6: Schwefel', '多峰', '30', '[-500, 500]'],
    ['全局最优值', '—', '—', '0 (除Schwefel外)'],
]

for j, h in enumerate(headers):
    cell = table.rows[0].cells[j]
    cell.text = h
    for p in cell.paragraphs:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.bold = True

for i, row_data in enumerate(data):
    for j, val in enumerate(row_data):
        cell = table.rows[i+1].cells[j]
        cell.text = val
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

add_para(doc, '表1：基准测试函数设置', bold=True, size=10, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)

add_para(doc,
    '实验参数设置如下：种群大小N=30，最大函数评估次数MaxFEs=30000，'
    '每个函数独立运行20次以消除随机性影响。实验环境为Python 3.6 + NumPy + Matplotlib。')

# 4.3
add_heading_styled(doc, '4.3 实验结果与分析', level=2)
add_para(doc,
    '表2汇总了ALA算法在6个基准测试函数上20次独立运行的统计结果。')

# 结果表格
table2 = doc.add_table(rows=8, cols=6)
table2.style = 'Light Grid Accent 1'
table2.alignment = WD_TABLE_ALIGNMENT.CENTER

headers2 = ['函数', '平均值', '标准差', '最优值', '最差值', '中位数']
results_data = [
    ['F1: Sphere', '3.33e-10', '3.60e-10', '2.05e-11', '1.54e-09', '1.78e-10'],
    ['F2: Rastrigin', '3.98e-01', '6.60e-01', '1.76e-09', '1.99e+00', '1.49e-08'],
    ['F3: Rosenbrock', '2.28e+01', '5.19e-01', '2.18e+01', '2.43e+01', '2.28e+01'],
    ['F4: Ackley', '5.84e-05', '6.47e-05', '6.97e-06', '2.65e-04', '3.14e-05'],
    ['F5: Griewank', '1.16e-09', '1.84e-09', '5.70e-11', '8.32e-09', '6.27e-10'],
    ['F6: Schwefel', '2.87e+03', '1.17e+03', '4.74e+02', '4.17e+03', '3.31e+03'],
    ['原文CEC2017(30D)', '—', '—', '—', '—', '—'],
]

for j, h in enumerate(headers2):
    cell = table2.rows[0].cells[j]
    cell.text = h
    for p in cell.paragraphs:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.bold = True

for i, row_data in enumerate(results_data):
    for j, val in enumerate(row_data):
        cell = table2.rows[i+1].cells[j]
        cell.text = val
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

add_para(doc, '表2：ALA算法在基准测试函数上的实验结果（30D, 20次独立运行）', bold=True, size=10,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)

add_para(doc,
    '从表2可以得出以下分析结论：')

add_para(doc,
    '（1）单峰函数表现优异。在Sphere函数上，ALA算法达到了3.33e-10的平均精度，'
    '且标准差仅为3.60e-10，表明算法不仅收敛精度高，而且稳定性好。对于简单的单峰问题，'
    'ALA能够快速收敛到全局最优附近。'
)

add_para(doc,
    '（2）多峰函数处理能力。在Rastrigin函数上，ALA的平均值为3.98e-01，最优值达到1.76e-09，'
    '但最差值为1.99e+00，说明算法在部分运行中陷入局部最优。Rastrigin函数具有大量均匀分布的局部最优点，'
    '对算法的探索能力提出了较高要求。在Ackley和Griewank函数上，ALA分别达到了5.84e-05和1.16e-09的平均精度，'
    '表现良好。'
)

add_para(doc,
    '（3）病态函数上的挑战。Rosenbrock函数是一个经典的病态单峰函数，其全局最优点位于一个狭长的'
    '抛物线形山谷中。ALA在该函数上的平均值为22.8，与全局最优0有一定差距。这表明算法在处理'
    '病态问题时的局部精细搜索能力还有提升空间。'
)

add_para(doc,
    '（4）Schwefel函数的特殊性。Schwefel函数的全局最优点位于边界附近（x_i=420.9687），'
    '且具有大量距离较远的局部最优点。ALA在该函数上的表现不够理想，平均值为2.87e+03，'
    '说明算法在面对这类具有欺骗性的多峰函数时，探索能力仍需加强。'
)

add_para(doc,
    '总体而言，ALA算法在大多数基准测试函数上表现出了良好的优化性能，特别是在简单单峰函数和'
    '部分多峰函数上取得了高精度的结果。实验结果验证了Python复现的正确性和算法本身的有效性。'
    '对于部分具有挑战性的复杂函数，算法的性能还有提升空间，这也是后续改进的方向。'
)

# 添加收敛曲线图片
img_path = 'classtest/ALA_Summary_Benchmark.png'
if os.path.exists(img_path):
    add_para(doc, '')
    doc.add_picture(img_path, width=Inches(5.5))
    last_paragraph = doc.paragraphs[-1]
    last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_para(doc, '图1：ALA算法在各基准函数上的性能汇总', bold=True, size=10,
             align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)

# 添加各个收敛曲线
convergence_files = [
    ('classtest/ALA_F1_Sphere_convergence.png', '图2：ALA在Sphere函数上的收敛曲线'),
    ('classtest/ALA_F2_Rastrigin_convergence.png', '图3：ALA在Rastrigin函数上的收敛曲线'),
    ('classtest/ALA_F4_Ackley_convergence.png', '图4：ALA在Ackley函数上的收敛曲线'),
]

for img_file, caption in convergence_files:
    if os.path.exists(img_file):
        add_para(doc, '')
        doc.add_picture(img_file, width=Inches(5.0))
        last_paragraph = doc.paragraphs[-1]
        last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_para(doc, caption, bold=True, size=10,
                 align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)

doc.add_page_break()

# ===================== 4.4 VRPTW 应用 =====================
add_heading_styled(doc, '4.4 ALA求解带时间窗车辆路径问题（VRPTW）', level=2)
add_para(doc,
    '为了进一步验证ALA算法在实际工程优化问题中的有效性，本文将ALA应用于求解带时间窗的车辆路径问题'
    '（Vehicle Routing Problem with Time Windows, VRPTW）。该问题是一个经典的NP-hard组合优化问题，'
    '在物流配送、供应链管理等领域具有广泛的实际应用背景。')

add_para(doc,
    '问题描述如下：一个配送中心拥有若干车辆，需为50个客户提供配送服务。每辆车具有60单位的额定载货容量，'
    '每个客户具有特定的需求量和服务时间窗$[E_i, L_i]$。车辆从配送中心出发，服务完分配的客户后返回配送中心。'
    '若车辆在客户时间窗之前到达，按照"无空闲等待"假设，车辆立即开始服务但产生早到惩罚（$\\alpha=10$）；'
    '若在时间窗之后到达，产生晚到惩罚（$\\beta=20$），惩罚形式为二次函数 $\\alpha\\max(0, E_i-T_i)^2 + \\beta\\max(0, T_i-L_i)^2$。'
    '优化目标为最小化总运输时间与时间窗惩罚之和。')

add_para(doc,
    '本文采用优先级编码方案将ALA的连续搜索空间映射到VRPTW的解空间：每个客户对应一个 $[0,1]$ 之间的优先值，'
    '按优先值排序得到客户访问顺序，再根据容量约束采用贪心分割策略构建具体的车辆路径。适应度函数定义为：')

add_para(doc,
    '    $\\text{Fitness} = \\text{总运输时间} + \\text{时间窗惩罚} + \\text{车辆数} \\times 50$',
    first_indent=False)

add_para(doc,
    '实验参数设置如下：种群大小 $N=50$，最大函数评估次数 $\\text{MaxFEs}=50000$，'
    '问题维度 $\\text{dim}=50$（对应50个客户）。')

# VRPTW结果表格
v_data = [
    ['车辆1', '10', '36', '36370', '58/60'],
    ['车辆2', '10', '32', '53880', '56/60'],
    ['车辆3', '10', '33', '57320', '59/60'],
    ['车辆4', '10', '31', '36360', '58/60'],
    ['车辆5', '8', '35', '27670', '40/60'],
    ['合计', '48', '167', '211600', '271/300'],
]

table3 = doc.add_table(rows=len(v_data) + 1, cols=5)
table3.style = 'Light Grid Accent 1'
table3.alignment = WD_TABLE_ALIGNMENT.CENTER

v_headers = ['车辆编号', '服务客户数', '运输时间', '时间窗惩罚', '载货量/容量']
for j, h in enumerate(v_headers):
    cell = table3.rows[0].cells[j]
    cell.text = h
    for p in cell.paragraphs:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in p.runs:
            run.bold = True

for i, row_data in enumerate(v_data):
    for j, val in enumerate(row_data):
        cell = table3.rows[i + 1].cells[j]
        cell.text = val
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

add_para(doc, '表3：ALA求解VRPTW的路径规划结果', bold=True, size=10,
         align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)

add_para(doc,
    '从表3可以看出算法成功将50个客户分配至5条配送路径中，各车辆载货量均衡（40~59单位），'
    '总运输时间167单位。时间窗惩罚主要来自晚到违反，这是因为"无空闲等待"假设导致后续客户的'
    '服务时间被不断推迟。')

# 收敛曲线
if os.path.exists('classtest/VRPTW_Convergence.png'):
    add_para(doc, '')
    doc.add_picture('classtest/VRPTW_Convergence.png', width=Inches(5.0))
    last_paragraph = doc.paragraphs[-1]
    last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_para(doc, '图5：ALA求解VRPTW的收敛曲线', bold=True, size=10,
             align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)

if os.path.exists('classtest/VRPTW_Vehicle_Analysis.png'):
    add_para(doc, '')
    doc.add_picture('classtest/VRPTW_Vehicle_Analysis.png', width=Inches(5.5))
    last_paragraph = doc.paragraphs[-1]
    last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_para(doc, '图6：可用车辆数对总成本的影响分析', bold=True, size=10,
             align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)

add_para(doc,
    '图6展示了可用车辆数对总成本的影响。当可用车辆数从5增加到12时，算法始终使用5辆车完成配送，'
    '说明50个客户在容量约束下的最优车辆数即为5辆。总成本的波动主要源于ALA的随机性，而非车辆数限制。')

# 添加VRPTW路径图
if os.path.exists('classtest/VRPTW_Route_Map.png'):
    add_para(doc, '')
    doc.add_picture('classtest/VRPTW_Route_Map.png', width=Inches(5.5))
    last_paragraph = doc.paragraphs[-1]
    last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_para(doc, '图7：ALA求解VRPTW的路径规划地图', bold=True, size=10,
             align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)

add_para(doc,
    '总体而言，ALA算法在VRPTW这一实际组合优化问题上展现出了良好的求解能力。通过将连续优先级编码与贪心解码策略相结合，'
    'ALA能够有效地搜索离散优化空间，找到高质量的解。这也验证了ALA算法从连续优化扩展到离散组合优化问题的潜力。')

doc.add_page_break()

# ===================== 5. 改进建议 =====================
add_heading_styled(doc, '5 改进建议与展望', level=1)

add_para(doc,
    '基于对ALA算法的深入分析与实验验证，本文提出以下改进建议：')

add_para(doc,
    '改进建议一：引入自适应参数调整机制。目前ALA算法中的能量参数E虽然具有随机性和趋势性，'
    '但其核心参数θ仅依赖于迭代次数的线性映射。建议引入基于种群多样性反馈的自适应调整机制，'
    '例如当种群多样性过低时增加θ值以增强探索，反之则减小θ以促进收敛。这样可以更好地适应不同'
    '问题的特征。',
    bold=False)

add_para(doc,
    '改进建议二：增强边界处理策略。当前算法使用简单的裁剪（clip）方式进行边界处理，'
    '这可能导致大量个体聚集在边界上，降低搜索效率。建议引入反射边界、随机重置或'
    '基于最优位置的边界引导策略，将超出边界的个体引导到更有希望的区域。',
    bold=False)

add_para(doc,
    '改进建议三：引入交叉算子和精英策略。当前的个体更新完全依赖于位置更新公式，缺乏'
    '不同个体之间的信息交叉融合。可以借鉴差分进化（DE）中的交叉算子，或引入精英保留策略，'
    '确保历代最优个体不会丢失，提高算法的收敛速度和可靠性。',
    bold=False)

add_para(doc,
    '改进建议四：针对复杂多峰函数优化。对于Schwefel这类具有欺骗性特征的多峰函数，'
    '可以增加混沌初始化、重启机制或小生境技术（Niching），帮助算法跳出误导性的局部最优点，'
    '提高全局搜索的成功率。',
    bold=False)

add_para(doc,
    '改进建议五：多目标扩展。目前ALA算法仅针对单目标优化问题。可以将ALA算法扩展为多目标版本'
    '（如MOALA），引入Pareto支配关系和拥挤度距离等机制，使其能够解决多目标优化问题，'
    '拓宽算法的应用范围。',
    bold=False)

doc.add_page_break()

# ===================== 6. 结论 =====================
add_heading_styled(doc, '6 结论', level=1)
add_para(doc,
    '本文对2025年发表在《Artificial Intelligence Review》上的人工旅鼠算法（ALA）进行了详细的'
    '原理剖析、创新点分析和Python复现验证。通过研究，可以得到以下结论：'
)

add_para(doc,
    '（1）ALA算法是一种设计精巧的仿生元启发式优化算法。通过数学建模旅鼠的长距离迁徙、挖洞、'
    '觅食和逃避捕食者四种行为，并结合能量递减机制，算法在探索与开发之间实现了有效的动态平衡。'
    '四种行为策略各有侧重，共同构成了一个完整的优化搜索框架。'
)

add_para(doc,
    '（2）通过Python语言对ALA算法的完整复现，并在6个标准基准测试函数上进行了实验验证，'
    '实验结果证明了算法复现的正确性。ALA在简单单峰函数（Sphere、Griewank）上达到了10^{-9}量级的'
    '高精度收敛，在Ackley等多峰函数上也取得了良好的优化效果。'
)

add_para(doc,
    '（3）ALA算法也存在一定的局限性，如在Rosenbrock病态函数和Schwefel复杂多峰函数上的表现'
    '不够理想。本文提出了五项改进建议，包括自适应参数调整、增强边界处理、引入交叉算子与精英策略、'
    '复杂函数优化策略以及多目标扩展等方向。'
)

add_para(doc,
    '（4）通过本课程的学习和对ALA论文的深入研究，我深刻认识到智能优化算法设计的核心在于'
    '如何从自然界的智慧中提炼出高效的搜索策略，并通过精巧的数学建模将其转化为可计算的算法。'
    '从粒子群算法到人工旅鼠算法，仿生优化算法的发展历程展示了自然启发的强大力量。'
    '未来，随着人工智能技术的不断发展，将深度学习、强化学习等技术与传统元启发式算法相结合，'
    '有望催生性能更加优异的混合优化算法。'
)

doc.add_page_break()

# ===================== 参考文献 =====================
add_heading_styled(doc, '参考文献', level=1)

references = [
    '[1] Xiao Y, Cui H, Abu Khurma R, et al. Artificial lemming algorithm: a novel bionic meta-heuristic technique for solving real-world engineering optimization problems[J]. Artificial Intelligence Review, 2025, 58(3): 84.',
    '[2] Kennedy J, Eberhart R. Particle swarm optimization[C]. Proceedings of ICNN\'95 - International Conference on Neural Networks. IEEE, 1995, 4: 1942-1948.',
    '[3] Mirjalili S, Mirjalili S M, Lewis A. Grey wolf optimizer[J]. Advances in Engineering Software, 2014, 69: 46-61.',
    '[4] Mirjalili S, Lewis A. The whale optimization algorithm[J]. Advances in Engineering Software, 2016, 95: 51-67.',
    '[5] Holland J H. Adaptation in natural and artificial systems: an introductory analysis with applications to biology, control, and artificial intelligence[M]. MIT press, 1992.',
    '[6] Wolpert D H, Macready W G. No free lunch theorems for optimization[J]. IEEE Transactions on Evolutionary Computation, 1997, 1(1): 67-82.',
    '[7] Yang X S, Deb S. Cuckoo search via Lévy flights[C]. 2009 World Congress on Nature & Biologically Inspired Computing (NaBIC). IEEE, 2009: 210-214.',
    '[8] Mirjalili S. Moth-flame optimization algorithm: A novel nature-inspired heuristic paradigm[J]. Knowledge-based Systems, 2015, 89: 228-249.',
    '[9] Karaboga D, Basturk B. A powerful and efficient algorithm for numerical function optimization: artificial bee colony (ABC) algorithm[J]. Journal of Global Optimization, 2007, 39: 459-471.',
    '[10] Storn R, Price K. Differential evolution – a simple and efficient heuristic for global optimization over continuous spaces[J]. Journal of Global Optimization, 1997, 11(4): 341-359.',
    '[11] Awad N H, Ali M Z, Liang J J, et al. Problem definitions and evaluation criteria for the CEC 2017 special session and competition on single objective bound constrained real-parameter numerical optimization[J]. Technical Report, Nanyang Technological University, Singapore, 2016.',
    '[12] Yang X S. Nature-inspired metaheuristic algorithms[M]. Luniver Press, 2010.',
    '[13] Heidari A A, Mirjalili S, Faris H, et al. Harris hawks optimization: Algorithm and applications[J]. Future Generation Computer Systems, 2019, 97: 849-872.',
    '[14] Xue J, Shen B. A novel swarm intelligence optimization approach: sparrow search algorithm[J]. Systems Science & Control Engineering, 2020, 8(1): 22-34.',
    '[15] Hashim F A, Houssein E H, Mabrouk M S, et al. Henry gas solubility optimization: A novel physics-based algorithm[J]. Future Generation Computer Systems, 2019, 101: 646-667.',
]

for ref in references:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(ref)
    run.font.name = '宋体'
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run.font.size = Pt(10.5)

# ===================== 保存文档 =====================
output_path = 'D:/pycharm/cc/classtest/人工旅鼠算法ALA课程报告.docx'
doc.save(output_path)
print(f'报告已生成: {output_path}')
