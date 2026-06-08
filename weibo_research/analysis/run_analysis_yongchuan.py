"""
运行网络分析 - 重庆永川特大暴雨
"""
import json, logging, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis.network_analysis import WeiboNetworkAnalyzer

os.makedirs("output_yongchuan", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("output_yongchuan/analysis.log", encoding="utf-8")],
)
logger = logging.getLogger(__name__)

# Check data
posts = json.load(open("data_yongchuan/posts.json", encoding="utf-8"))
relations = json.load(open("data_yongchuan/relations.json", encoding="utf-8"))
print(f"数据加载: {len(posts)} 条微博, {len(relations)} 条转发关系")

# Run analysis
analyzer = WeiboNetworkAnalyzer(data_dir="data_yongchuan", event_name="重庆永川")
analyzer.load_data()
result = analyzer.run_full_analysis(output_dir="output_yongchuan")

# Print results
stats = result.get("network_stats", {})
print(f"\n网络统计:")
for k, v in stats.items():
    print(f"  {k}: {v}")

brokers = result.get("key_brokers", [])
print(f"\nTop 10 关键中介节点:")
for i, b in enumerate(brokers[:10], 1):
    print(f"  {i}. {b['user_name']} (介数中心度: {b['betweenness_centrality']})")

print(f"\n社区数量: {result.get('num_communities', 'N/A')}")
print(f"分析完成! 可视化图片保存在 output_yongchuan/")
