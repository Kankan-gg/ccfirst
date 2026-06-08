"""
微博数据爬虫 - 重庆永川特大暴雨
"""
import json, logging, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.weibo_crawler import run_crawler

logger = logging.getLogger(__name__)

KEYWORDS = [
    "重庆永川 暴雨 求助",
    "永川 特大暴雨",
    "重庆永川 洪水",
    "永川 暴雨 救援",
    "重庆永川 灾情",
    "永川 挺住",
    "重庆永川 暴雨 转发",
]

OUTPUT_DIR = "data_yongchuan"

def save_results(data):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(f"{OUTPUT_DIR}/posts.json", "w", encoding="utf-8") as f:
        json.dump(data["posts"], f, ensure_ascii=False, indent=2)
    print(f"已保存 {len(data['posts'])} 条微博")
    with open(f"{OUTPUT_DIR}/relations.json", "w", encoding="utf-8") as f:
        json.dump(data["relations"], f, ensure_ascii=False, indent=2)
    print(f"已保存 {len(data['relations'])} 条转发关系")
    summary = {
        "total_posts": len(data["posts"]),
        "total_relations": len(data["relations"]),
        "keywords": KEYWORDS,
        "crawl_time": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(f"{OUTPUT_DIR}/summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\n爬取完成! 微博数:{len(data['posts'])} 转发关系数:{len(data['relations'])}")

if __name__ == "__main__":
    os.makedirs("data_yongchuan", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler("data_yongchuan/crawler.log", encoding="utf-8")],
    )

    cookie_file = "data/cookies.txt"
    if not os.path.exists(cookie_file):
        print("错误: Cookie 文件不存在!"); sys.exit(1)

    data = run_crawler(
        keywords=KEYWORDS,
        max_pages=5,
        max_forwards_per_post=100,
        max_forward_depth=3,
        cookie_file=cookie_file,
    )
    save_results(data)
