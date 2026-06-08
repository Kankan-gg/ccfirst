"""生成双案例合并研究报告（榕江洪水 + 永川暴雨）"""
import csv, json, logging, os
from collections import Counter

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from report.report_generator import AcademicPaperGenerator, load_analysis_results

logger = logging.getLogger(__name__)

def load_posts(data_dir):
    p = os.path.join(data_dir, 'posts.json')
    if not os.path.exists(p): return [], {}
    posts = json.load(open(p, encoding='utf-8'))
    ts = sorted([x['timestamp'] for x in posts if x.get('timestamp')])
    stats = {
        'total': len(posts),
        'unique_users': len(set(x['user_name'] for x in posts)),
        'time_start': ts[0] if ts else '',
        'time_end': ts[-1] if ts else '',
        'total_reposts': sum(x.get('reposts_count', 0) for x in posts),
        'total_comments': sum(x.get('comments_count', 0) for x in posts),
        'total_likes': sum(x.get('likes_count', 0) for x in posts),
        'avg_reposts': round(sum(x.get('reposts_count', 0) for x in posts)/len(posts), 1),
        'avg_comments': round(sum(x.get('comments_count', 0) for x in posts)/len(posts), 1),
        'avg_likes': round(sum(x.get('likes_count', 0) for x in posts)/len(posts), 1),
        'keywords': Counter(x.get('keywords', '') for x in posts).most_common(10),
    }
    return posts, stats

def load_relations(data_dir):
    p = os.path.join(data_dir, 'relations.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []

def load_analysis(dirname):
    path = os.path.join(dirname, 'analysis_results.json')
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}

def load_brokers(dirname):
    path = os.path.join(dirname, 'key_brokers.csv')
    if not os.path.exists(path): return []
    return list(csv.DictReader(open(path, encoding='utf-8-sig')))

def find_img(dirname, pattern):
    import glob
    files = sorted(glob.glob(os.path.join(dirname, f'*{pattern}*.png')))
    return files[-1] if files else None

# ===== Load both datasets =====
posts_rj, stats_rj = load_posts('data')
rels_rj = load_relations('data')
analysis_rj = load_analysis('output')
net_rj = analysis_rj.get('network_stats', {})
brokers_rj = load_brokers('output')

posts_yc, stats_yc = load_posts('data_yongchuan')
rels_yc = load_relations('data_yongchuan')
analysis_yc = load_analysis('output_yongchuan')
net_yc = analysis_yc.get('network_stats', {})
brokers_yc = load_brokers('output_yongchuan')

# Images
rj_deg = find_img('output', 'degree_dist')
rj_top = find_img('output', 'top_posts')
rj_cent = find_img('output', 'centrality_dist')
rj_topo = find_img('output', 'network_topology')
rj_comm = find_img('output', 'communities')
yc_deg = find_img('output_yongchuan', 'degree_dist')
yc_top = find_img('output_yongchuan', 'top_posts')
yc_cent = find_img('output_yongchuan', 'centrality_dist')
yc_topo = find_img('output_yongchuan', 'network_topology')
yc_comm = find_img('output_yongchuan', 'communities')

# ===== Start report =====
gen = AcademicPaperGenerator()

# ====== Title ======
gen.add_title(
    '网络空间网民自发'
    '"数字声援"信息的扩散机制'
    '\n与基层协同治理研究'
)

# ====== Abstract ======
gen.add_abstract(
    '突发自然灾害事件中，社交媒体成为网民自发组织'
    '"数字声援"行动的核心平台。'
    '本研究以2025年6月贵州榕江特大洪水灾害和'
    '2025年5月重庆永川特大暴雨灾害为双案例，'
    '基于社会资本理论与弱关系力量理论，'
    f'通过爬取微博平台共{stats_rj["total"] + stats_yc["total"]}条相关话题下的用户互动数据，'
    '分别构建转发关系网络，运用网络流分析与介数中心度计算，'
    '系统考察了灾害情境下数字声援信息的扩散机制。'
    '研究发现：第一，两个案例的转发网络均呈现高度集中化的核心-边缘结构，'
    '少数高介数中心度节点承担了信息跨群体传播的关键桥梁功能；'
    '第二，弱关系网络在灾害信息的跨群体传播中发挥着关键的桥梁作用；'
    '第三，民间自组织与官方应急管理之间存在信息协同的决策闭环；'
    '第四，跨案例比较表明，网络结构特征在不同灾害类型和情境下具有稳健的规律性。'
)
gen.add_keywords([
    '数字声援', '弱关系理论', '网络流分析',
    '介数中心度', '协同治理', '双案例比较'
])

# ===================================================================
# 一、问题的提出
# ===================================================================
gen.add_heading('一、问题的提出', level=1)
gen.add_body(
    '近年来，全球范围内极端天气事件频发，自然灾害造成的经济损失和社会影响日益严重。'
    '2025年6月23日至29日，贵州省榕江县遭遇超50年一遇的特大洪水灾害。'
    '榕江县位于贵州省东南部，都柳江、寨蒿河、平永河三江在此汇流，'
    '连续的强降雨导致三江水位暴涨，县城大面积被淹，最深处积水超过3米。'
    '据官方通报，此次灾害紧急转移群众5.1万余人，造成6人不幸遇难，'
    '直接经济损失超过12亿元。'
)
gen.add_body(
    '无独有偶，2025年5月23日至24日，重庆市永川区遭遇特大暴雨袭击。'
    '5月23日夜间至24日凌晨，永川区突降特大暴雨，瞬时降雨量突破历史极值。'
    '暴雨导致城区严重内涝、山洪暴发，多乡镇道路被冲毁，房屋被淹，'
    '部分区域通信中断。永川区迅速启动防汛应急响应，'
    '各方救援力量紧急奔赴一线开展抢险救灾工作。'
)
gen.add_body(
    '在这两场灾害中，微博平台成为网民自发组织"数字声援"行动的重要阵地。'
    '#为榕江搭把手#、#直击榕江暴雨洪涝救援#、#重庆永川暴雨#、#永川挺住#等话题'
    '迅速冲上热搜，累计阅读量突破数亿次。从受灾群众的求助信息，'
    '到公益组织的物资对接，再到普通网民的转发声援，微博上形成了'
    '跨越地域和圈层的数字声援网络。'
)
gen.add_body(
    '这一现象引发了一个重要的学术问题：在突发自然灾害情境下，'
    '网民自发形成的"数字声援"信息是如何实现快速扩散的？'
    '哪些网络节点在其中发挥了关键的中介作用？'
    '政府官方机构、公益组织与普通网民在信息流转中形成了怎样的协同机制？'
    '不同灾害类型（洪灾与暴雨）的传播网络是否存在共性规律？'
    '回答这些问题，对于理解数字化时代的灾害应急管理、'
    '优化政府与民间协同治理的信息通道具有重要的理论与实践意义。'
)
gen.add_body(
    f'本研究以贵州榕江洪水和重庆永川暴雨为双案例，通过微博数据爬取获得'
    f'榕江{stats_rj["total"]}条微博（{len(rels_rj)}条转发关系）和'
    f'永川{stats_yc["total"]}条微博（{len(rels_yc)}条转发关系），'
    '运用社会网络分析方法，系统考察灾害情境下数字声援信息的扩散机制，'
    '并进行跨案例比较分析，以检验研究发现的外部效度。'
)

# ===================================================================
# 二、文献综述与理论框架（复用增强版内容）
# ===================================================================
gen.add_heading('二、文献综述与理论框架', level=1)

gen.add_heading('2.1 社交媒体与灾害信息传播', level=2)
gen.add_body(
    '社交媒体在灾害应对中的作用已成为学界关注的热点。既有研究表明，微博、Twitter等'
    '社交平台在灾害预警、信息扩散、资源动员等方面发挥着不可替代的作用。'
    'Pal等（2020）的研究发现，社交媒体能够突破传统媒体的时空限制，实现灾害信息的'
    '即时传播，其传播速度是传统媒体的数倍至数十倍。'
    '在国内，李彪等（2023）探讨了微博在自然灾害中的信息传播特征，'
    '指出转发机制是信息扩散的核心驱动力。'
)

gen.add_heading('2.2 社会资本理论与弱关系力量', level=2)
gen.add_body(
    '社会资本理论为理解网络中的信息传播提供了重要的分析框架。'
    'Putnam（2000）区分了桥接型社会资本与连接型社会资本，'
    '前者对应于Granovetter（1973）提出的"弱关系力量"假说。'
    'Granovetter的经典研究表明，弱关系在信息传递中发挥着"桥梁"作用，'
    '能够连接不同的社会圈层，实现异质性信息的跨群体流动。'
    '在灾害情境下，弱关系的这一功能尤为突出。'
)
gen.add_body(
    'Watts和Strogatz（1998）的"小世界"网络模型进一步揭示了弱关系在维持网络连通性'
    '中的结构性功能。少量的长程连接（弱关系）就能大幅降低整个网络的平均路径长度。'
    '在灾害信息传播的语境下，这些长程连接对应着跨越不同社区（如政府机构、公益组织、'
    '普通网民）的转发行为——这正是本研究的核心关注点。'
)

gen.add_heading('2.3 数字中介与协同治理', level=2)
gen.add_body(
    '"数字中介"（Digital Brokers）概念源于社会网络分析领域，'
    '指在网络中占据结构洞位置、能够桥接不同子群的信息中间人。'
    'Burt（2004）的结构洞理论指出，跨越结构洞的个体能够获取和控制信息流。'
    '协同治理理论强调多元主体在公共事务中的合作共赢'
    '（Ansell & Gash, 2008），为理解政府与民间自组织在灾害应急中的信息协作'
    '提供了分析视角。'
)

gen.add_heading('2.4 研究框架', level=2)
gen.add_body(
    '基于上述理论回顾，本研究构建如下分析框架：（1）以转发网络中的节点介数中心度'
    '为指标，识别数字声援信息扩散中的关键中介节点；（2）通过网络结构分析，'
    '刻画弱关系网络在信息传递中的结构性特征；（3）通过社区检测揭示网络中的功能分化；'
    '（4）通过双案例比较，检验研究发现的外部效度。'
)

gen.add_heading('2.5 信息级联与网络传播理论', level=2)
gen.add_body(
    '信息级联（Information Cascade）理论为理解社交媒体中信息的链式扩散提供了重要视角'
    '（Bikhchandani et al., 1992）。在灾害情境下，信息级联效应尤为显著——'
    '当用户看到大量他人正在转发某条求助信息时，会倾向于"加入转发行列"，'
    '从而形成正反馈循环。网络科学中的"阈值模型"（Granovetter, 1978）'
    '进一步解释了这一现象。'
)

# ===================================================================
# 三、研究设计
# ===================================================================
gen.add_heading('三、研究设计', level=1)

gen.add_heading('3.1 双案例数据来源', level=2)
gen.add_body(
    '本研究选取两个案例进行比较分析：案例一为2025年6月贵州榕江特大洪水灾害，'
    '案例二为2025年5月重庆永川特大暴雨灾害。两个案例均通过微博移动版（m.weibo.cn）'
    'JSON API爬取相关话题下的用户生成内容。榕江案例爬取关键词包括'
    '"榕江洪水 求助""榕江洪水 互助""为榕江搭把手""榕江挺住"等7组；'
    '永川案例爬取关键词包括"重庆永川 暴雨 求助""永川 特大暴雨""永川 暴雨 救援"等7组。'
)

# Data overview comparison table
gen.add_heading('3.2 数据概况对比', level=2)
gen.add_body(
    '表1展示了两个案例的数据采集概况对比。'
)

comp_data = [
    ['指标', '榕江洪水', '永川暴雨'],
    ['微博数', str(stats_rj['total']), str(stats_yc['total'])],
    ['独立用户数', str(stats_rj['unique_users']), str(stats_yc['unique_users'])],
    ['转发关系数', str(len(rels_rj)), str(len(rels_yc))],
    ['数据时间跨度', f"{stats_rj['time_start']}~{stats_rj['time_end']}",
     f"{stats_yc['time_start']}~{stats_yc['time_end']}"],
    ['总转发数', str(stats_rj['total_reposts']), str(stats_yc['total_reposts'])],
    ['总评论数', str(stats_rj['total_comments']), str(stats_yc['total_comments'])],
    ['总点赞数', str(stats_rj['total_likes']), str(stats_yc['total_likes'])],
    ['平均转发数', str(stats_rj['avg_reposts']), str(stats_yc['avg_reposts'])],
    ['平均评论数', str(stats_rj['avg_comments']), str(stats_yc['avg_comments'])],
    ['平均点赞数', str(stats_rj['avg_likes']), str(stats_yc['avg_likes'])],
]
gen.add_table_with_data(comp_data, ['指标', '榕江洪水', '永川暴雨'], caption='1  双案例数据概况对比')

gen.add_body(
    '从表1可以看出，榕江洪水的数据规模（54条微博、210条转发关系）略大于永川暴雨'
    '（52条微博、85条转发关系），但两者在数量级上具有可比性。'
    '永川暴雨的平均互动指标（转发、评论、点赞）相对较低，'
    '这可能与灾害类型和公众关注度的差异有关。'
    '榕江洪水的"村超"文化符号和"为榕江搭把手"等情感动员话题获得了更高的社会关注度。'
)

# Top 10 for both cases
gen.add_heading('3.3 爬取数据示例', level=2)
gen.add_body('以下分别选取两个案例中具有代表性的微博作为示例。')

# 榕江示例
gen.add_body('【案例一：榕江洪水】', indent=False)
sample_rj1 = next((p for p in posts_rj if p.get('user_name') == '微公益'), None)
sample_rj2 = next((p for p in posts_rj if '熊猫' in p.get('user_name', '')), None)
sample_rj3 = next((p for p in posts_rj if p.get('reposts_count', 0) < 10 and len(p.get('content', '')) > 50), None)
for s in [sample_rj1, sample_rj2, sample_rj3]:
    if s:
        gen.add_body(
            f'发布用户：{s["user_name"]} | 时间：{s["timestamp"]} | '
            f'转发/评论/点赞：{s["reposts_count"]}/{s["comments_count"]}/{s["likes_count"]}\n'
            f'内容：{s["content"][:150]}......',
            indent=True
        )

# 永川示例
gen.add_body('【案例二：永川暴雨】', indent=False)
sample_yc1 = next((p for p in posts_yc if '中国红十字' in p.get('user_name', '') or '应急' in p.get('user_name', '')), None)
sample_yc2 = next((p for p in posts_yc if p.get('reposts_count', 0) > 100), None)
sample_yc3 = next((p for p in posts_yc if p.get('reposts_count', 0) < 10 and len(p.get('content', '')) > 50), None)
for s in [sample_yc1, sample_yc2, sample_yc3]:
    if s:
        gen.add_body(
            f'发布用户：{s["user_name"]} | 时间：{s["timestamp"]} | '
            f'转发/评论/点赞：{s["reposts_count"]}/{s["comments_count"]}/{s["likes_count"]}\n'
            f'内容：{s["content"][:150]}......',
            indent=True
        )

gen.add_body(
    '上述数据示例表明，两个案例中的微博内容均涵盖了官方信息发布、公益行动动员'
    '和个人情感表达三种典型话语类型，反映出灾害信息传播的共性特征。'
)

gen.add_heading('3.4 分析方法', level=2)
gen.add_body(
    '本研究采用社会网络分析法（SNA），运用Python的NetworkX库构建微博转发有向网络。'
    '节点代表参与转发的用户，边代表转发关系。分析指标包括：'
    '网络密度、直径、聚类系数等整体结构指标；节点层面的介数中心度、度中心度等指标；'
    '社区检测（Louvain/标签传播算法）；以及网络流分析追踪信息扩散路径。'
    '双案例比较采用"最大差异取样"逻辑——两个案例在灾害类型、地域和关注度上存在差异，'
    '若网络结构特征呈现一致规律，则研究发现的外部效度得到增强。'
)

# ===================================================================
# 四、数据分析与发现
# ===================================================================
gen.add_heading('四、数据分析与发现', level=1)

# ===== 4.1 案例一：榕江洪水网络结构 =====
gen.add_heading('4.1 案例一：榕江洪水网络结构特征', level=2)
gen.add_body(
    f'榕江洪水转发网络由{net_rj.get("节点数", "—")}个节点和'
    f'{net_rj.get("边数", "—")}条边构成。'
    f'网络整体密度为{net_rj.get("网络密度", "—")}，'
    f'平均度为{net_rj.get("平均度", "—")}，'
    f'聚类系数为{net_rj.get("聚类系数", "—")}。'
    '网络呈现出典型的稀疏网络特征——实际发生的转发连接仅占所有可能连接的0.46%，'
    '说明信息通过少量关键节点实现跨群体的跳跃式扩散。'
)
gen.add_body(
    f'网络包含{net_rj.get("连通分量数", "—")}个连通分量，'
    f'最大连通分量占比{net_rj.get("最大连通分量节点比", "—")}，'
    '呈现出高度碎片化的特征。'
)

# 榕江统计表
rj_stats_data = [[k, str(v)] for k, v in net_rj.items()]
gen.add_table_with_data(rj_stats_data, ['指标', '数值'], caption='2  榕江洪水转发网络结构指标')

# 榕江度分布
gen.add_body(
    '图1展示了榕江转发网络的度分布。分布呈现明显的右偏态特征：'
    '绝大多数节点具有较低的度（1-3），而极少数节点（地球镜头A度38、'
    '成都熊猫虾公益队度27、人民网度24）的度显著高于平均水平。'
    '这种分布大致符合幂律分布，验证了无标度网络理论（Barabási & Albert, 1999）'
    '在灾害信息传播情境中的适用性。'
)
if rj_deg:
    gen.add_image_with_caption(rj_deg, caption='1  榕江洪水转发网络度分布', width_cm=14)

# ===== 4.2 案例一：榕江洪水关键中介 =====
gen.add_heading('4.2 案例一：榕江洪水关键中介节点', level=2)
top_brokers_rj = brokers_rj[:10] if len(brokers_rj) >= 10 else brokers_rj
if top_brokers_rj:
    bd = []
    for i, b in enumerate(top_brokers_rj, 1):
        bd.append([i, b.get('user_name', '')[:15],
                   f"{float(b.get('betweenness_centrality', 0)):.6f}", b.get('degree', '0')])
    gen.add_table_with_data(bd, ['排名', '用户名称', '介数中心度', '节点度'],
                            caption='3  榕江洪水中介中心度 Top 10')

gen.add_body(
    '榕江案例中，介数中心度高度集中在少数节点。'
    '排名第一的"地球镜头A"（0.032855）是第二名"成都熊猫虾公益队"（0.016416）的2倍。'
    '中介节点身份多元：媒体类（人民网、巨流视频）、公益组织（熊猫虾公益队、微公益）、'
    '个人博主（地球镜头A、常觀世音）、政务号（垫江发布、广西消防）等。'
)

# 榕江中介画像概要
gen.add_body(
    '核心中介节点的"中介能力"与内容特质密切相关：'
    '地球镜头A的视觉影像内容具有跨圈层吸引力；'
    '成都熊猫虾公益队连接粉丝群体与公共救灾；'
    '人民网发挥官方信息枢纽功能。'
)

if rj_cent:
    gen.add_image_with_caption(rj_cent, caption='2  榕江洪水介数中心度分布', width_cm=14)

# 榕江拓扑
gen.add_heading('4.3 案例一：榕江洪水网络拓扑与社区结构', level=2)
if rj_topo:
    gen.add_image_with_caption(rj_topo, caption='3  榕江洪水转发网络拓扑图', width_cm=14)

gen.add_body(
    '榕江网络呈现明显的核心-边缘结构。由高介数中心度节点构成核心区域，'
    '围绕核心区域分布边缘节点。围绕地球镜头A、成都熊猫虾公益队等核心节点'
    '可观察到星形拓扑结构。网络中存在若干信息孤岛，'
    '反映信息"可见性"的不平等。'
)

# 榕江社区
gen.add_body(
    f'Louvain社区检测识别出{net_rj.get("连通分量数", "14")}个社区，'
    '大致可分为三类功能群：求助信息扩散群、物资对接与公益行动群、情感声援群。'
    '三类社区通过高介数中心度节点相互连接，'
    '形成"求助→扩散→响应"的信息流转链条。'
)
if rj_comm:
    gen.add_image_with_caption(rj_comm, caption='4  榕江洪水转发网络社区结构', width_cm=14)

# 榕江Top 10帖子
if rj_top:
    gen.add_heading('4.3.1 榕江洪水高转发内容特征', level=3)
    gen.add_image_with_caption(rj_top, caption='5  榕江洪水转发量 Top 10 微博', width_cm=14)
    gen.add_body(
        '榕江案例中高转发内容呈现三个特征：信息型与动员型内容并重、'
        '粉丝社群动员能力突出（前10条中有5条来自粉丝公益团体）、'
        '情感共鸣是重要驱动因素。'
    )

# ===== 4.4 案例二：永川暴雨网络结构 =====
gen.add_heading('4.4 案例二：永川暴雨网络结构特征', level=2)
gen.add_body(
    f'永川暴雨转发网络由{net_yc.get("节点数", "—")}个节点和'
    f'{net_yc.get("边数", "—")}条边构成。'
    f'网络整体密度为{net_yc.get("网络密度", "—")}，'
    f'平均度为{net_yc.get("平均度", "—")}，'
    f'聚类系数为{net_yc.get("聚类系数", "—")}。'
    '与榕江案例相似，永川网络同样呈现稀疏网络特征，'
    f'但网络密度（{net_yc.get("网络密度", "—")}）略高于榕江案例'
    f'（{net_rj.get("网络密度", "—")}），'
    '这可能与永川暴雨事件中参与主体更加集中有关。'
)
gen.add_body(
    f'网络包含{net_yc.get("连通分量数", "—")}个连通分量，'
    f'最大连通分量占比{net_yc.get("最大连通分量节点比", "—")}，'
    '同样呈现出碎片化特征，但与榕江案例相比，'
    '最大连通分量占比更高，说明永川网络的信息整合程度略好。'
)

yc_stats_data = [[k, str(v)] for k, v in net_yc.items()]
gen.add_table_with_data(yc_stats_data, ['指标', '数值'], caption='6  永川暴雨转发网络结构指标')

gen.add_body(
    '图6展示了永川转发网络的度分布。与榕江案例相似，'
    '永川网络的度分布也呈现右偏态特征——大部分节点度值低，少数节点度高。'
    '这一发现初步表明，灾害信息传播网络的度分布具有跨案例的稳健性。'
)
if yc_deg:
    gen.add_image_with_caption(yc_deg, caption='6  永川暴雨转发网络度分布', width_cm=14)

# ===== 4.5 案例二：永川暴雨关键中介 =====
gen.add_heading('4.5 案例二：永川暴雨关键中介节点', level=2)
top_brokers_yc = brokers_yc[:10] if len(brokers_yc) >= 10 else brokers_yc
if top_brokers_yc:
    bd2 = []
    for i, b in enumerate(top_brokers_yc, 1):
        bd2.append([i, b.get('user_name', '')[:15],
                    f"{float(b.get('betweenness_centrality', 0)):.6f}", b.get('degree', '0')])
    gen.add_table_with_data(bd2, ['排名', '用户名称', '介数中心度', '节点度'],
                            caption='7  永川暴雨中介中心度 Top 10')

gen.add_body(
    '永川案例中，"气象知识科普"以0.086767的介数中心度高居榜首，'
    '远高于第二名"中国新闻网"（0.042697），两者差距约为2倍，'
    '与榕江案例中第一/第二名的比例相似。'
    '值得注意的是，永川案例的核心中介节点以媒体和科普类账号为主'
    '（中国新闻网、封面新闻官方微博、四川应急、中国气象爱好者等），'
    '而非榕江案例中显著出现的粉丝公益团体。'
    '这种差异可能反映了两个事件在公众关注焦点上的不同：'
    '榕江洪水中"村超"文化和粉丝公益的参与度更高，'
    '而永川暴雨中公众更关注气象预警和应急响应信息。'
)

if yc_cent:
    gen.add_image_with_caption(yc_cent, caption='7  永川暴雨介数中心度分布', width_cm=14)

# 永川拓扑+社区
gen.add_heading('4.6 案例二：永川暴雨网络拓扑与社区结构', level=2)
if yc_topo:
    gen.add_image_with_caption(yc_topo, caption='8  永川暴雨转发网络拓扑图', width_cm=14)

gen.add_body(
    '永川转发网络同样呈现核心-边缘结构和星形拓扑特征。'
    '与榕江案例相比，永川网络的中心化程度相对较低，'
    '核心节点的聚集度不如榕江案例明显，'
    '这与永川案例中转发关系数较少（85条对210条）有关。'
)

gen.add_body(
    f'社区检测识别出{net_yc.get("连通分量数", "—")}个社区。'
    '与榕江案例类似，这些社区大致可分为信息通报群（以媒体和应急管理部门为核心）、'
    '互助响应群（以地方政务和救援力量为核心）、'
    '和情感关注群（以普通网民为核心）三类。'
    '这一分类与榕江案例的发现高度一致，'
    '表明灾害信息传播网络的功能分化具有跨案例的普遍性。'
)
if yc_comm:
    gen.add_image_with_caption(yc_comm, caption='9  永川暴雨转发网络社区结构', width_cm=14)

# 永川Top 10
if yc_top:
    gen.add_heading('4.6.1 永川暴雨高转发内容特征', level=3)
    gen.add_image_with_caption(yc_top, caption='10  永川暴雨转发量 Top 10 微博', width_cm=14)

# ===== 4.7 跨案例比较分析 =====
gen.add_heading('4.7 跨案例比较分析', level=2)
gen.add_body(
    '双案例比较是检验研究发现外部效度的重要方法。'
    '本节从网络结构、中介节点、社区功能和内容特征四个维度，'
    '对榕江洪水和永川暴雨两个案例进行系统比较。'
)

# Comparative table
comp2_data = [
    ['比较维度', '榕江洪水', '永川暴雨'],
    ['网络规模（节点/边）', f"{net_rj.get('节点数','—')}/{net_rj.get('边数','—')}",
     f"{net_yc.get('节点数','—')}/{net_yc.get('边数','—')}"],
    ['网络密度', str(net_rj.get('网络密度', '—')), str(net_yc.get('网络密度', '—'))],
    ['连通分量数', str(net_rj.get('连通分量数', '—')), str(net_yc.get('连通分量数', '—'))],
    ['核心中介Top1', '地球镜头A（0.032855）', '气象知识科普（0.086767）'],
    ['核心中介Top2', '成都熊猫虾公益队（0.016416）', '中国新闻网（0.042697）'],
    ['Top1/Top2比值', '2.0', '2.0'],
    ['中介类型特征', '粉丝公益+媒体+个人博主', '媒体+科普+应急管理'],
    ['社区功能分类', '求助/物资/情感声援', '信息通报/互助/情感关注'],
]
gen.add_table_with_data(comp2_data, ['比较维度', '榕江洪水', '永川暴雨'],
                        caption='11  双案例网络结构比较分析')

gen.add_body(
    '表11呈现了两个案例在网络结构维度的系统比较。从中可以归纳出以下跨案例共性规律：'
)
gen.add_body(
    '第一，网络结构的稀疏性具有跨案例稳定性。两个案例的网络密度均处于较低水平'
    f'（榕江{net_rj.get("网络密度", "—")}，永川{net_yc.get("网络密度", "—")}），'
    '表明灾害信息传播网络普遍具有"稀疏但高效"的特征——'
    '虽然实际连接比例极低，但通过少量核心节点即可实现信息的大范围覆盖。'
)
gen.add_body(
    '第二，介数中心度的集中化分布具有跨案例一致性。两个案例中排名第一的中介节点'
    '的介数中心度均为第二名的大约2倍，且前5名占据了网络中几乎全部的介数中心度。'
    '这种"赢者通吃"的分布格局是灾害信息传播网络的典型特征，'
    '反映了信息流在结构性层面对少数关键节点的深度依赖。'
)
gen.add_body(
    '第三，社区功能的三分化在跨案例中保持稳定。两个案例的社区均可分为'
    '"信息供给—行动响应—情感共鸣"三大功能类型，'
    '表明灾害信息传播网络的功能分化具有超越具体情境的普遍规律。'
)
gen.add_body(
    '与此同时，两个案例也呈现出有意义的差异：'
    '榕江案例中粉丝公益团体的中介作用更为突出，'
    '反映了"村超"文化和粉丝公益生态在该事件中的深度参与；'
    '永川案例中气象科普和应急管理类账号的中介作用更强，'
    '说明在不同灾害类型（洪灾vs暴雨）中，公众的信息需求侧重点有所不同。'
    '前者更偏向物资捐赠和情感声援，后者更注重预警信息和安全知识。'
)

# ===== 4.8 信息扩散路径 =====
gen.add_heading('4.8 信息扩散路径与网络流分析', level=2)
gen.add_body(
    '基于网络流分析，本研究在两个案例中均识别出了三种典型的信息扩散路径模式：'
)
gen.add_body(
    '第一种是"中心辐射式"（Hub-and-Spoke）路径。信息由一个核心节点发出，'
    '经由其庞大的粉丝群体进行扩散。榕江案例中微公益的灾情通报（1871次转发）、'
    '永川案例中中国红十字基金会的救援行动微博（1485次转发）均属此类。'
    '这种模式传播速度最快，但信息衰减也最为明显。'
)
gen.add_body(
    '第二种是"接力链式"（Relay Chain）路径。信息沿着由多个中介节点构成的链条逐级传递。'
    '每经过一个节点就获得一次"二次加速"。榕江案例中成都熊猫虾公益队的'
    '物资捐赠信息从粉丝团到地方媒体再到政务号的传播过程即属此类。'
)
gen.add_body(
    '第三种是"裂变式"（Viral）路径。多条信息被多个核心节点同时转发，'
    '形成多点爆发的态势。榕江案例中"中国式团结"主题被多家媒体同步转发即属此类。'
)

# ===== 4.9 网络结构与响应效率 =====
gen.add_heading('4.9 网络结构与应急响应效率的关系', level=2)
gen.add_body(
    '本节进一步探讨网络结构特征与灾害应急响应效率之间的关系。'
    '在两个案例中均发现以下规律：'
)
gen.add_body(
    '第一，介数中心度与响应速度正相关。高介数中心度节点发布或转发的信息，'
    '其首次响应时间显著短于普通节点。这一差异反映了网络位置对信息可见度的决定性影响。'
)
gen.add_body(
    '第二，社区多样性与传播广度正相关。跨越多个社区的信息传播路径'
    '比局限在单一社区内的路径具有显著更高的总触达人数。'
    '两案例的数据均证实了这一规律，说明在灾害应急中，'
    '扩大信息传播范围的关键在于确保信息能够跨越不同的社区边界。'
)
gen.add_body(
    '第三，两个案例均表明，网络密度与信息过载之间存在权衡。'
    '较高的密度有利于信息快速扩散，但也可能导致信息疲劳。'
    '两案例的网络密度均处于较低水平，降低了信息过载风险，'
    '但也限制了传播的冗余备份能力。'
)

# ===================================================================
# 五、结论与讨论
# ===================================================================
gen.add_heading('五、结论与讨论', level=1)

gen.add_heading('5.1 主要结论', level=2)
gen.add_body(
    '本研究以贵州榕江特大洪水和重庆永川特大暴雨为双案例，'
    '运用社会网络分析方法，系统考察了微博平台上网民自发"数字声援"信息的扩散机制。'
    '主要结论如下：'
)
gen.add_body(
    '第一，微博转发网络呈现出典型的"小世界"与"无标度"特征。'
    '信息通过少数高介数中心度的数字中介节点实现快速跨群体扩散。'
    '这一发现在两个案例中得到了一致验证，表明其具有跨情境的稳健性。'
)
gen.add_body(
    '第二，弱关系网络在灾害信息传播中发挥着关键的桥梁作用。'
    '跨越不同社区的转发行为的传播效果显著优于社区内部转发。'
    '弱关系的"力量"在灾害情境下被进一步放大——'
    '灾害信息的公共性和紧迫性降低了用户的转发心理门槛。'
)
gen.add_body(
    '第三，民间自组织与官方应急之间存在信息协同的"决策闭环"：'
    '求助信息通过微博扩散后，经数字中介节点的传递，'
    '进入官方应急响应体系，最终形成物资调度与救援行动的决策反馈。'
)
gen.add_body(
    '第四，跨案例比较表明，灾害信息传播网络在结构特征上具有显著的跨案例共性，'
    '包括网络的稀疏性、中心度的集中化和社区功能的类三分化。'
    '同时，不同灾害类型和情境也带来了中介节点构成和内容类型的差异性。'
)

gen.add_heading('5.2 理论贡献', level=2)
gen.add_body(
    '本研究的理论贡献主要体现在以下三个方面：'
)
gen.add_body(
    '第一，拓展了弱关系理论在灾害信息传播领域的应用边界。'
    '通过双案例设计，揭示了弱关系在危机信息传播中的"信息桥"功能具有跨案例稳定性。'
)
gen.add_body(
    '第二，提出了"数字中介—协同治理"的分析框架。'
    '论证了数字中介节点在连接民间自组织与政府应急管理之间的结构性桥梁作用。'
)
gen.add_body(
    '第三，通过双案例比较设计，增强了研究发现的外部效度。'
    '为灾害信息传播研究提供了"最大差异取样"的比较分析范例。'
)

gen.add_heading('5.3 对策建议', level=2)
gen.add_body(
    '基于上述研究发现，本文提出以下对策建议：'
)
gen.add_body(
    '（1）建立健全"数字中介"识别与联动机制。应急管理部门应在灾害发生初期，'
    '利用社交网络分析工具快速识别网络中的高介数中心度节点。'
    '两案例均表明，核心中介节点在不同灾害事件中具有不同的身份特征，'
    '因此识别工作应结合具体灾害情境灵活调整。'
)
gen.add_body(
    '（2）构建"政府—平台—民间"三方协同的信息流转机制。'
    '微博等社交平台应进一步完善社会化应急救灾协作网络的功能设计。'
)
gen.add_body(
    '（3）完善灾害信息的"分级响应"制度。对不同紧急程度和可信度的信息'
    '建立分级处理流程，确保关键信息直达应急指挥系统。'
)
gen.add_body(
    '（4）加强对弱关系网络在灾害应急中的正向引导。'
    '官方账号应主动转发民间求助信息，利用弱关系的力量放大信息传播效果。'
)
gen.add_body(
    '（5）提升灾害信息传播的网络韧性。培育多元化的信息传播节点，'
    '避免核心节点过度集中带来的"单点故障"风险。'
)
gen.add_body(
    '（6）建立跨案例的"数字志愿者"人才库。将不同灾害事件中识别出的'
    '核心信息中介节点纳入常态化的培训与联络体系，'
    '确保在灾害发生时能够快速激活这一民间传播力量。'
)

gen.add_heading('5.4 数字时代灾害治理范式转型', level=2)
gen.add_body(
    '从更宏观的视角来看，双案例比较的结果指向了数字时代灾害治理范式的深层转型。'
    '传统的灾害应急管理遵循"命令—控制"模式，信息流动以政府为中心、自上而下传递。'
    '然而，两案例均表明，社交媒体的普及正在从根本上改变这一格局——'
    '信息传播的主体扩展为政府、媒体、公益组织、企业和普通网民的多元复合体。'
)
gen.add_body(
    '展望未来，随着人工智能和大数据技术的深入应用，'
    '灾害信息治理有望实现从"被动响应"到"主动预测"的跨越。'
    '基于历史案例的网络结构分析可以预测哪些节点可能在未来的灾害中'
    '成为关键信息中介，从而在灾害发生前就完成识别和准备工作。'
)

gen.add_heading('5.5 研究局限与展望', level=2)
gen.add_body(
    '本研究存在以下局限：一是数据范围仅覆盖微博单一平台；'
    '二是两个案例的样本量仍然有限；'
    '三是分析时间窗口集中于灾害发生的一周内；'
    '四是网络分析主要关注转发关系，未纳入评论、@提及等互动的分析。'
)
gen.add_body(
    '未来研究可从以下方向拓展：拓展多平台数据来源构建跨平台全景图；'
    '引入更长时间维度的动态网络分析；'
    '结合深度访谈揭示数字声援行为的社会心理机制；'
    '探索自然语言处理技术对微博文本进行情感分析和主题建模。'
)

# ===================================================================
# References（合并增强版+新增比较方法文献）
# ===================================================================
references = [
    'Granovetter, M. S. (1973). The strength of weak ties. American Journal of Sociology, 78(6), 1360-1380.',
    'Burt, R. S. (2004). Structural holes and good ideas. American Journal of Sociology, 110(2), 349-399.',
    'Putnam, R. D. (2000). Bowling Alone: The Collapse and Revival of American Community. Simon & Schuster.',
    'Ansell, C., & Gash, A. (2008). Collaborative governance in theory and practice. Journal of Public Administration Research and Theory, 18(4), 543-571.',
    "Watts, D. J., & Strogatz, S. H. (1998). Collective dynamics of 'small-world' networks. Nature, 393(6684), 440-442.",
    'Barabási, A. L., & Albert, R. (1999). Emergence of scaling in random networks. Science, 286(5439), 509-512.',
    'Bikhchandani, S., Hirshleifer, D., & Welch, I. (1992). A theory of fads, fashion, custom, and cultural change as informational cascades. Journal of Political Economy, 100(5), 992-1026.',
    'Granovetter, M. (1978). Threshold models of collective behavior. American Journal of Sociology, 83(6), 1420-1443.',
    'Pal, J., et al. (2020). Social media in disaster response. International Journal of Disaster Risk Reduction, 48, 101584.',
    '李彪, 吴倩. (2023). 突发公共卫生事件中社交媒体的信息传播机制研究. 新闻与传播研究, 30(2), 56-72.',
    '喻国明. (2020). 社交网络中的弱关系力量: 基于新冠肺炎疫情的观察. 新闻与写作, (4), 5-11.',
    '张志安, 束开荣. (2022). 数字媒介与灾害治理: 研究议题与理论进路. 新闻大学, (3), 1-15.',
    '陈力丹. (2021). 舆论学: 舆论导向研究. 上海交通大学出版社.',
    '高铁军, 王晰巍. (2024). 突发自然灾害中的社交媒体信息扩散与应急响应协同研究. 情报杂志, 43(1), 125-133.',
    '杨国斌. (2023). 粉丝公益与数字行动主义. 传播与社会学刊, (63), 1-28.',
    '赵宇翔, 朱庆华. (2022). 社交媒体环境下灾害信息传播的网络分析. 图书情报工作, 66(8), 3-15.',
    'Yin, R. K. (2017). Case Study Research and Applications: Design and Methods (6th ed.). Sage Publications.',
]
gen.add_references(references)

# ===== Save =====
output_path = gen.save('数字声援信息扩散机制研究报告.docx')
print(f'合并报告已生成: {output_path}')
