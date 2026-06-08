"""
数据分析入口
运行: python analysis/run_analysis.py
"""

import json
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis.network_analysis import WeiboNetworkAnalyzer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("data/analysis.log", encoding="utf-8")],
)
logger = logging.getLogger(__name__)


def print_results(results: dict):
    """打印分析结果"""
    print("\n" + "=" * 60)
    print("网络分析结果摘要")
    print("=" * 60)

    stats = results.get("network_stats", {})
    print(f"\n📊 网络基本统计:")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    brokers = results.get("key_brokers", [])
    print(f"\n🔑 Top 10 关键中介节点（数字声援枢纽）:")
    for i, b in enumerate(brokers[:10], 1):
        print(f"  {i}. {b['user_name']} ({b['user_id']})")
        print(f"     介数中心度: {b['betweenness_centrality']}")

    print(f"\n🏘️ 社区数量: {results.get('num_communities', 'N/A')}")
    print(f"\n📁 可视化输出目录: {results.get('output_dir', 'output/')}")
    print("=" * 60)


if __name__ == "__main__":
    print("=" * 50)
    print("榕江洪水微博转发网络分析")
    print("=" * 50)

    analyzer = WeiboNetworkAnalyzer(data_dir="data")

    # 优先加载真实数据，fallback 到示例数据
    has_real_data = analyzer.load_data()
    if not has_real_data:
        logger.info("未找到真实数据，使用示例数据进行演示分析")
        analyzer.load_sample_data()

    results = analyzer.run_full_analysis(output_dir="output")
    print_results(results)
