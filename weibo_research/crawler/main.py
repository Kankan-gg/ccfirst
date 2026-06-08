"""
微博数据爬虫入口 - 2025年贵州榕江特大洪水
运行: /c/Users/ROG1/PyCharmMiscProject/.venv/Scripts/python.exe crawler/main.py
"""

import json
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.weibo_crawler import run_crawler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("data/crawler.log", encoding="utf-8")],
)
logger = logging.getLogger(__name__)

KEYWORDS = [
    "榕江洪水 求助",
    "榕江洪水 互助",
    "为榕江搭把手",
    "榕江挺住",
    "榕江 救援",
    "贵州榕江 洪水 转发",
    "榕江 村超 洪水",
    "榕江 灾情",
]


def save_results(data):
    os.makedirs("data", exist_ok=True)

    with open("data/posts.json", "w", encoding="utf-8") as f:
        json.dump(data["posts"], f, ensure_ascii=False, indent=2)
    print(f"已保存 {len(data['posts'])} 条微博")

    with open("data/relations.json", "w", encoding="utf-8") as f:
        json.dump(data["relations"], f, ensure_ascii=False, indent=2)
    print(f"已保存 {len(data['relations'])} 条转发关系")

    summary = {
        "total_posts": len(data["posts"]),
        "total_relations": len(data["relations"]),
        "keywords": KEYWORDS,
        "crawl_time": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open("data/summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*50}")
    print(f"爬取完成!")
    print(f"  微博数: {len(data['posts'])}")
    print(f"  转发关系数: {len(data['relations'])}")
    print(f"{'='*50}")


if __name__ == "__main__":
    print("=" * 50)
    print("微博数据爬虫 - 2025年贵州榕江特大洪水")
    print("=" * 50)

    cookie_file = "data/cookies.txt"
    if not os.path.exists(cookie_file):
        print(f"\n错误: Cookie 文件 {cookie_file} 不存在!")
        print("步骤:")
        print("1. 打开 Chrome 访问 https://weibo.cn")
        print("2. 登录微博账号")
        print("3. F12 → Network → 刷新 → 复制 Cookie 字符串")
        print("4. 保存到 data/cookies.txt")
        sys.exit(1)

    data = run_crawler(
        keywords=KEYWORDS,
        max_pages=5,
        max_forwards_per_post=100,
        max_forward_depth=3,
        cookie_file=cookie_file,
    )

    save_results(data)
