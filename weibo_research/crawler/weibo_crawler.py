"""
微博数据爬虫 - 使用 m.weibo.cn JSON API
支持搜索、转发链爬取、数据导出
"""

import gzip
import json
import logging
import os
import random
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Referer": "https://m.weibo.cn/",
    "X-Requested-With": "XMLHttpRequest",
}


def fetch_url(url, cookie_str, timeout=15):
    """Send HTTP GET request and return decoded content"""
    req = urllib.request.Request(url, headers={**HEADERS, "Cookie": cookie_str})
    resp = urllib.request.urlopen(req, timeout=timeout)
    data = resp.read()
    if resp.headers.get("Content-Encoding") == "gzip":
        data = gzip.decompress(data)
    encoding = resp.headers.get_content_charset() or "utf-8"
    return data.decode(encoding, errors="replace")


def read_cookie_file(path):
    """Read cookies from Netscape-format file"""
    parts = []
    if not os.path.exists(path):
        return ""
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            cols = line.split("\t")
            if len(cols) >= 7:
                parts.append(f"{cols[5]}={cols[6]}")
            elif "=" in line:
                parts.append(line)
    return "; ".join(parts)


class WeiboData:
    def __init__(self, weibo_id="", user_id="", user_name="",
                 content="", timestamp="", source="",
                 reposts_count=0, comments_count=0,
                 likes_count=0, keywords=""):
        self.weibo_id = weibo_id
        self.user_id = user_id
        self.user_name = user_name
        self.content = content
        self.timestamp = timestamp
        self.source = source
        self.reposts_count = reposts_count
        self.comments_count = comments_count
        self.likes_count = likes_count
        self.keywords = keywords

    def to_dict(self):
        return self.__dict__.copy()


class ForwardRelation:
    def __init__(self, from_user_id="", from_user_name="",
                 to_weibo_id="", to_user_id="", to_user_name="",
                 timestamp="", content=""):
        self.from_user_id = from_user_id
        self.from_user_name = from_user_name
        self.to_weibo_id = to_weibo_id
        self.to_user_id = to_user_id
        self.to_user_name = to_user_name
        self.timestamp = timestamp
        self.content = content

    def to_dict(self):
        return self.__dict__.copy()


# ---------------------------------------------------------------------------
# m.weibo.cn Search API
# ---------------------------------------------------------------------------
class WeiboAPICrawler:
    """通过 m.weibo.cn JSON API 搜索微博"""

    API_SEARCH = "https://m.weibo.cn/api/container/getIndex?type=wb&query={q}&containerid=100103type%3D1%26q%3D{q_encoded}&page={page}"
    API_REPOST = "https://m.weibo.cn/api/statuses/repostTimeline?id={weibo_id}&page={page}"

    def __init__(self, cookie_str):
        self.cookie_str = cookie_str

    def search(self, keyword, max_pages=10):
        """搜索微博，返回 WeiboData 列表"""
        results = []
        for page in range(1, max_pages + 1):
            try:
                posts = self._search_page(keyword, page)
                if not posts:
                    logger.info(f"'{keyword}' page {page}: no more results")
                    break
                results.extend(posts)
                logger.info(f"'{keyword}' page {page}: {len(posts)} posts (total {len(results)})")
                time.sleep(random.uniform(1, 2))
            except Exception as e:
                logger.warning(f"'{keyword}' page {page} error: {e}")
                time.sleep(5)
                continue
        return results

    def _search_page(self, keyword, page):
        q_encoded = urllib.parse.quote(keyword)
        url = self.API_SEARCH.format(q=urllib.parse.quote(keyword), q_encoded=q_encoded, page=page)
        html = fetch_url(url, self.cookie_str)
        data = json.loads(html)

        if not data.get("ok"):
            logger.debug(f"API returned not ok: {data}")
            return []

        cards = data.get("data", {}).get("cards", [])
        posts = []
        for card in cards:
            mblog = card.get("mblog")
            if not mblog:
                continue
            post = self._parse_mblog(mblog, keyword)
            if post:
                posts.append(post)
        return posts

    def _parse_mblog(self, mblog, keyword):
        try:
            weibo_id = str(mblog.get("id", ""))
            if not weibo_id:
                return None

            user = mblog.get("user", {})
            user_id = str(user.get("id", ""))
            user_name = user.get("screen_name", "")

            # Text content - try full text first
            content = mblog.get("text", "")
            content = re.sub(r"<[^>]+>", "", content)
            content = content.replace("​", "").strip()

            # Long text needs separate API call
            is_long = mblog.get("isLongText", False)
            if is_long:
                content = self._fetch_long_text(weibo_id) or content

            created = mblog.get("created_at", "")
            # Convert to readable format
            if created:
                try:
                    dt = datetime.strptime(created, "%a %b %d %H:%M:%S %z %Y")
                    created = dt.strftime("%Y-%m-%d %H:%M")
                except ValueError:
                    pass

            source = mblog.get("source", "")
            if source:
                src_match = re.search(r">([^<]+)<", source)
                if src_match:
                    source = src_match.group(1)

            reposts = mblog.get("reposts_count", 0)
            comments = mblog.get("comments_count", 0)
            likes = mblog.get("attitudes_count", 0)

            return WeiboData(
                weibo_id=weibo_id, user_id=user_id, user_name=user_name,
                content=content[:500], timestamp=created, source=source,
                reposts_count=reposts, comments_count=comments,
                likes_count=likes, keywords=keyword,
            )
        except Exception as e:
            logger.debug(f"Parse mblog error: {e}")
            return None

    def _fetch_long_text(self, weibo_id):
        """Get full text for long weibos"""
        try:
            url = f"https://m.weibo.cn/statuses/extend?id={weibo_id}"
            html = fetch_url(url, self.cookie_str)
            data = json.loads(html)
            long_text = data.get("data", {}).get("longTextContent", "")
            return re.sub(r"<[^>]+>", "", long_text).strip()
        except Exception:
            return None


# ---------------------------------------------------------------------------
# Forward Chain Crawler
# ---------------------------------------------------------------------------
class ForwardAPICrawler:
    """通过 API 爬取转发链"""

    API_REPOST = "https://m.weibo.cn/api/statuses/repostTimeline?id={weibo_id}&page={page}"

    def __init__(self, cookie_str):
        self.cookie_str = cookie_str

    def crawl_forward_chain(self, weibo_id, max_depth=3, max_forwards=200,
                            root_user_id="", root_user_name=""):
        """递归爬取转发链"""
        all_forwards = []
        all_relations = []
        visited = set()
        self._crawl_recursive(weibo_id, root_user_id or None, root_user_name or None,
                              0, max_depth, max_forwards, visited,
                              all_forwards, all_relations)
        return all_forwards, all_relations

    def _crawl_recursive(self, weibo_id, parent_uid, parent_uname,
                         depth, max_depth, max_forwards,
                         visited, all_forwards, all_relations):
        if weibo_id in visited or depth > max_depth or len(all_forwards) >= max_forwards:
            return
        visited.add(weibo_id)

        forwards = self._get_forwards(weibo_id)
        if not forwards:
            return

        for fwd in forwards:
            if len(all_forwards) >= max_forwards:
                break
            all_forwards.append(fwd)

            if parent_uid and parent_uname:
                rel = ForwardRelation(
                    from_user_id=fwd["user_id"],
                    from_user_name=fwd["user_name"],
                    to_weibo_id=weibo_id,
                    to_user_id=parent_uid,
                    to_user_name=parent_uname,
                    timestamp=fwd["timestamp"],
                    content=fwd.get("content", ""),
                )
                all_relations.append(rel)

            if depth + 1 < max_depth:
                time.sleep(random.uniform(0.5, 1.5))
                self._crawl_recursive(
                    fwd["weibo_id"], fwd["user_id"], fwd["user_name"],
                    depth + 1, max_depth, max_forwards,
                    visited, all_forwards, all_relations,
                )

    def _get_forwards(self, weibo_id):
        forwards = []
        for page in range(1, 4):
            try:
                url = self.API_REPOST.format(weibo_id=weibo_id, page=page)
                html = fetch_url(url, self.cookie_str)
                data = json.loads(html)

                if not data.get("ok"):
                    break

                reposts = data.get("data", [])
                if isinstance(reposts, dict):
                    # Nested: {"data": {"data": [...], "total_number": N}}
                    reposts = reposts.get("data", [])
                if not reposts:
                    statuses = (data.get("data", {}) or {}).get("statuses", [])
                    if statuses:
                        reposts = statuses

                if not reposts:
                    break

                for r in reposts:
                    user = r.get("user", {})
                    fwd_id = str(r.get("id", ""))
                    content = re.sub(r"<[^>]+>", "", r.get("text", "")).strip()[:200]
                    ts = r.get("created_at", "")
                    try:
                        dt = datetime.strptime(ts, "%a %b %d %H:%M:%S %z %Y")
                        ts = dt.strftime("%Y-%m-%d %H:%M")
                    except ValueError:
                        pass

                    forwards.append({
                        "weibo_id": fwd_id,
                        "user_id": str(user.get("id", "")),
                        "user_name": user.get("screen_name", ""),
                        "content": content,
                        "timestamp": ts,
                    })

                time.sleep(random.uniform(0.5, 1.5))
            except Exception as e:
                logger.debug(f"Get forwards error: {e}")
                break
        return forwards


# ---------------------------------------------------------------------------
# Main orchestrator
# ---------------------------------------------------------------------------
def run_crawler(keywords, max_pages=5, max_forwards_per_post=100,
                max_forward_depth=3, cookie_file="data/cookies.txt"):
    """Run full crawler"""
    cookie_str = read_cookie_file(cookie_file)
    if not cookie_str:
        logger.error("Cookie file is empty!")
        return {"posts": [], "forwards": [], "relations": []}

    # Verify login by checking user info
    logger.info("Verifying login...")
    api = WeiboAPICrawler(cookie_str)
    try:
        test_html = fetch_url("https://m.weibo.cn/api/container/getIndex?type=uid&value=3199951774", cookie_str)
        test_data = json.loads(test_html)
        if test_data.get("ok"):
            user_info = test_data.get("data", {}).get("userInfo", {})
            logger.info(f"Login OK - User: {user_info.get('screen_name', 'Unknown')}")
        else:
            logger.warning("Login verification returned not ok, continuing anyway...")
    except Exception as e:
        logger.warning(f"Login check error (continuing): {e}")

    # Search
    all_posts = []
    for kw in keywords:
        logger.info(f"======= Searching: {kw} =======")
        posts = api.search(kw, max_pages)
        all_posts.extend(posts)
        logger.info(f"'{kw}' total: {len(posts)}")
        time.sleep(random.uniform(2, 4))

    # Deduplicate
    seen = set()
    unique_posts = []
    for p in all_posts:
        if p.weibo_id not in seen:
            seen.add(p.weibo_id)
            unique_posts.append(p)
    logger.info(f"After dedup: {len(unique_posts)} posts")

    # Crawl forward chains
    fc = ForwardAPICrawler(cookie_str)
    all_forwards = []
    all_relations = []

    for post in unique_posts[:20]:  # limit to 20 posts for speed
        if post.reposts_count > 0:
            logger.info(f"Forward chain: {post.weibo_id} ({post.user_name}, {post.reposts_count} reposts)")
            forwards, relations = fc.crawl_forward_chain(
                post.weibo_id,
                max_depth=max_forward_depth,
                max_forwards=min(max_forwards_per_post, post.reposts_count),
                root_user_id=post.user_id,
                root_user_name=post.user_name,
            )
            all_forwards.extend(forwards)
            all_relations.extend(relations)

            logger.info(f"  Got {len(forwards)} forwards, {len(relations)} relations")
            time.sleep(random.uniform(2, 4))

    logger.info(f"DONE! Posts:{len(unique_posts)} Forwards:{len(all_forwards)} Relations:{len(all_relations)}")

    return {
        "posts": [p.to_dict() for p in unique_posts],
        "forwards": all_forwards,
        "relations": [r.to_dict() for r in all_relations],
    }
