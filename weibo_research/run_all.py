"""
完整流程：爬虫 -> 分析 -> 报告
运行: /c/Users/ROG1/PyCharmMiscProject/.venv/Scripts/python.exe run_all.py
"""
import json, logging, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler("data/pipeline.log", encoding="utf-8")],
)
logger = logging.getLogger(__name__)

# ======== STEP 1: CRAWL ========
logger.info("=" * 60)
logger.info("STEP 1: 爬取微博数据")
logger.info("=" * 60)

from crawler.weibo_crawler import run_crawler

data = run_crawler(
    keywords=['榕江洪水 求助', '榕江洪水 互助', '为榕江搭把手', '榕江挺住', '榕江 救援', '贵州榕江 洪水', '榕江 村超 洪水'],
    max_pages=5,
    max_forwards_per_post=30,
    max_forward_depth=2,
    cookie_file='data/cookies.txt',
)

logger.info(f"爬取完成: {len(data['posts'])} 条微博, {len(data['forwards'])} 条转发, {len(data['relations'])} 条转发关系")

with open('data/posts.json', 'w', encoding='utf-8') as f:
    json.dump(data['posts'], f, ensure_ascii=False, indent=2)
with open('data/relations.json', 'w', encoding='utf-8') as f:
    json.dump(data['relations'], f, ensure_ascii=False, indent=2)

# ======== STEP 2: ANALYSIS ========
logger.info("=" * 60)
logger.info("STEP 2: 网络分析")
logger.info("=" * 60)

from analysis.network_analysis import WeiboNetworkAnalyzer

analyzer = WeiboNetworkAnalyzer(data_dir="data")
analyzer.load_data()
result = analyzer.run_full_analysis(output_dir="output")
logger.info(f"分析完成: {len(result['key_brokers'])} 个关键中间人, {result['num_communities']} 个社区")

# ======== STEP 3: REPORT ========
logger.info("=" * 60)
logger.info("STEP 3: 生成Word报告")
logger.info("=" * 60)

from report.report_generator import generate_report

output_path = generate_report(data_dir="data", output_dir="output")
logger.info(f"报告已生成: {output_path}")

logger.info("=" * 60)
logger.info("全部完成!")
logger.info(f"  微博数: {len(data['posts'])}")
logger.info(f"  转发关系数: {len(data['relations'])}")
logger.info(f"  报告文件: {output_path}")
logger.info("=" * 60)
