"""
网络分析与可视化模块
基于转发关系构建网络，计算中心度指标
"""

import json
import logging
import os
from collections import Counter, defaultdict
from datetime import datetime

import matplotlib
matplotlib.use("Agg")  # 使用非交互式后端
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd

# 中文字体设置
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

logger = logging.getLogger(__name__)


class WeiboNetworkAnalyzer:
    """微博转发网络分析器"""

    def __init__(self, data_dir: str = "data", event_name: str = "榕江洪水"):
        self.data_dir = data_dir
        self.event_name = event_name
        self.posts = []
        self.relations = []
        self.G = nx.DiGraph()  # 有向图
        self.metrics = {}
        self.communities = []

    def load_data(self, posts_file: str = "posts.json",
                  relations_file: str = "relations.json"):
        """加载爬取数据"""
        posts_path = os.path.join(self.data_dir, posts_file)
        relations_path = os.path.join(self.data_dir, relations_file)

        if os.path.exists(posts_path):
            with open(posts_path, "r", encoding="utf-8") as f:
                self.posts = json.load(f)
            logger.info(f"Loaded {len(self.posts)} posts")

        if os.path.exists(relations_path):
            with open(relations_path, "r", encoding="utf-8") as f:
                self.relations = json.load(f)
            logger.info(f"Loaded {len(self.relations)} relations")

        if not self.posts and not self.relations:
            logger.warning("No data loaded! Use load_sample_data() or provide real data.")
            return False
        return True

    def load_sample_data(self):
        """加载示例数据用于开发和测试"""
        logger.info("Loading sample data...")
        self.posts = SAMPLE_POSTS
        self.relations = SAMPLE_RELATIONS
        logger.info(f"Sample data: {len(self.posts)} posts, {len(self.relations)} relations")
        return True

    def build_network(self):
        """构建转发网络"""
        self.G = nx.DiGraph()

        # 添加转发关系边
        for rel in self.relations:
            from_user = rel.get("from_user_id", "")
            to_user = rel.get("to_user_id", "")
            from_name = rel.get("from_user_name", from_user)
            to_name = rel.get("to_user_name", to_user)

            if from_user and to_user:
                # 跳过根节点
                if to_user == "ROOT" and from_user != "ROOT":
                    self.G.add_node(from_user, name=from_name, type="poster")
                elif from_user != to_user:
                    self.G.add_edge(from_user, to_user,
                                    weibo_id=rel.get("to_weibo_id", ""),
                                    timestamp=rel.get("timestamp", ""),
                                    content=rel.get("content", ""))

        # 添加帖子节点属性
        for post in self.posts:
            uid = post.get("user_id", "")
            if uid and uid in self.G:
                self.G.nodes[uid].update({
                    "type": "poster",
                    "name": post.get("user_name", uid),
                    "weibo_id": post.get("weibo_id", ""),
                    "content": post.get("content", "")[:100],
                    "reposts": post.get("reposts_count", 0),
                    "comments": post.get("comments_count", 0),
                    "likes": post.get("likes_count", 0),
                })

        logger.info(f"Network built: {self.G.number_of_nodes()} nodes, "
                     f"{self.G.number_of_edges()} edges")
        return self.G

    def calculate_centrality(self):
        """计算各中心度指标"""
        if self.G.number_of_nodes() == 0:
            logger.warning("Empty network, cannot calculate centrality")
            return {}

        G_undirected = self.G.to_undirected()

        # 介数中心度 (Betweenness Centrality) - 核心指标
        betweenness = nx.betweenness_centrality(G_undirected, k=min(500, G_undirected.number_of_nodes()))
        # 度中心度
        degree = nx.degree_centrality(self.G)
        # 入度中心度 (被转发)
        in_degree = nx.in_degree_centrality(self.G)
        # 出度中心度 (转发他人)
        out_degree = nx.out_degree_centrality(self.G)
        # 接近中心度
        closeness = nx.closeness_centrality(G_undirected)
        # 特征向量中心度
        try:
            eigenvector = nx.eigenvector_centrality_numpy(G_undirected)
        except Exception:
            eigenvector = nx.eigenvector_centrality(G_undirected, max_iter=1000)

        self.metrics = {
            "betweenness": betweenness,
            "degree": degree,
            "in_degree": in_degree,
            "out_degree": out_degree,
            "closeness": closeness,
            "eigenvector": eigenvector,
        }

        # 生成节点综合统计表
        self._generate_node_stats()
        return self.metrics

    def _generate_node_stats(self):
        """生成节点综合统计"""
        rows = []
        for node in self.G.nodes():
            name = self.G.nodes[node].get("name", node)
            rows.append({
                "user_id": node,
                "user_name": name,
                "介数中心度": round(self.metrics["betweenness"].get(node, 0), 6),
                "度中心度": round(self.metrics["degree"].get(node, 0), 6),
                "入度(被转发)": round(self.metrics["in_degree"].get(node, 0), 6),
                "出度(转发他人)": round(self.metrics["out_degree"].get(node, 0), 6),
                "接近中心度": round(self.metrics["closeness"].get(node, 0), 6),
            })

        self.node_stats = pd.DataFrame(rows)
        self.node_stats = self.node_stats.sort_values("介数中心度", ascending=False)
        logger.info(f"Node stats generated: {len(self.node_stats)} nodes")

    def detect_communities(self):
        """检测网络社区结构"""
        G_undirected = self.G.to_undirected()
        if G_undirected.number_of_nodes() < 3:
            logger.warning("Too few nodes for community detection")
            return []

        # 使用 Louvain 社区检测
        try:
            import community as community_louvain
            partition = community_louvain.best_partition(G_undirected, random_state=42)
            # Group nodes by community
            comm_dict = {}
            for node, cid in partition.items():
                comm_dict.setdefault(cid, set()).add(node)
            self.communities = list(comm_dict.values())
            logger.info(f"Detected {len(self.communities)} communities")
        except Exception as e:
            logger.warning(f"Louvain failed: {e}, using label propagation")
            try:
                from networkx.algorithms.community import label_propagation_communities
                self.communities = list(label_propagation_communities(G_undirected))
            except Exception:
                # Fallback: single community
                self.communities = [set(G_undirected.nodes())]

        return self.communities

    def identify_key_brokers(self, top_n: int = 20):
        """
        识别关键数字中介节点 —— 介数中心度最高的节点
        这些节点在信息传递中起桥梁作用
        """
        betweenness = self.metrics.get("betweenness", {})
        sorted_nodes = sorted(betweenness.items(), key=lambda x: -x[1])

        brokers = []
        for node_id, bc in sorted_nodes[:top_n]:
            name = self.G.nodes[node_id].get("name", node_id) if node_id in self.G else node_id
            brokers.append({
                "user_id": node_id,
                "user_name": name,
                "betweenness_centrality": round(bc, 6),
                "degree": self.G.degree(node_id) if node_id in self.G else 0,
            })

        logger.info(f"Top {len(brokers)} key brokers identified")
        return brokers

    def network_statistics(self) -> dict:
        """网络整体统计指标"""
        if self.G.number_of_nodes() == 0:
            return {}

        G_undirected = self.G.to_undirected()
        stats = {
            "节点数": self.G.number_of_nodes(),
            "边数": self.G.number_of_edges(),
            "网络直径": nx.diameter(G_undirected) if nx.is_connected(G_undirected) else "N/A (不连通)",
            "平均度": sum(dict(self.G.degree()).values()) / self.G.number_of_nodes(),
            "网络密度": nx.density(self.G),
            "聚类系数": nx.average_clustering(G_undirected),
            "连通分量数": nx.number_connected_components(G_undirected),
            "最大连通分量节点比": max(nx.connected_components(G_undirected),
                              key=len).__len__() / self.G.number_of_nodes()
            if G_undirected.number_of_nodes() > 0 else 0,
        }
        if isinstance(stats["网络直径"], float):
            stats["网络直径"] = round(stats["网络直径"], 2)
        stats["平均度"] = round(stats["平均度"], 4)
        stats["网络密度"] = round(stats["网络密度"], 6)
        stats["聚类系数"] = round(stats["聚类系数"], 4)

        self.stats = stats
        return stats

    def generate_visualizations(self, output_dir: str = "output"):
        """生成网络可视化图表"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 1. 网络拓扑图 (Top 50 节点)
        self._plot_network_topology(output_dir, timestamp)

        # 2. 介数中心度分布
        self._plot_centrality_distribution(output_dir, timestamp)

        # 3. 度分布
        self._plot_degree_distribution(output_dir, timestamp)

        # 4. 转发量 top 帖子
        self._plot_top_posts(output_dir, timestamp)

        # 5. 社区结构
        if self.communities:
            self._plot_communities(output_dir, timestamp)

        logger.info(f"Visualizations saved to {output_dir}")
        return output_dir

    def _plot_network_topology(self, output_dir: str, timestamp: str):
        """绘制网络拓扑图"""
        fig, ax = plt.subplots(figsize=(16, 12))

        # 取前50个节点
        nodes = list(self.G.nodes())[:50]
        subG = self.G.subgraph(nodes)

        # 节点大小基于介数中心度
        betweenness = self.metrics.get("betweenness", {})
        node_sizes = [2000 * betweenness.get(n, 0.001) + 50 for n in subG.nodes()]

        # 节点颜色基于入度
        in_degrees = [subG.in_degree(n) for n in subG.nodes()]
        if max(in_degrees) > 0:
            node_colors = [d / max(in_degrees) for d in in_degrees]
        else:
            node_colors = [0.5] * len(in_degrees)

        # 布局
        pos = nx.spring_layout(subG, k=2, iterations=50, seed=42)

        # 绘制边
        nx.draw_networkx_edges(subG, pos, alpha=0.3, edge_color="gray",
                               arrows=True, arrowsize=10)

        # 绘制节点
        nx.draw_networkx_nodes(subG, pos, node_size=node_sizes,
                               node_color=node_colors, cmap=plt.cm.YlOrRd,
                               alpha=0.8, ax=ax)

        # 标签
        labels = {n: subG.nodes[n].get("name", n)[:6] for n in subG.nodes()}
        nx.draw_networkx_labels(subG, pos, labels, font_size=8,
                                font_family="sans-serif", ax=ax)

        ax.set_title(f"{self.event_name}微博转发网络拓扑图（Top 50节点）",
                     fontsize=14, fontweight="bold")
        ax.axis("off")

        plt.tight_layout()
        path = os.path.join(output_dir, f"network_topology_{timestamp}.png")
        plt.savefig(path, dpi=200, bbox_inches="tight")
        plt.close()
        logger.info(f"Saved: {path}")

    def _plot_centrality_distribution(self, output_dir: str, timestamp: str):
        """绘制介数中心度分布"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))

        betweenness = self.metrics.get("betweenness", {})
        values = list(betweenness.values())

        # 直方图
        axes[0].hist(values, bins=30, color="coral", edgecolor="black", alpha=0.7)
        axes[0].set_xlabel("介数中心度", fontsize=11)
        axes[0].set_ylabel("节点数", fontsize=11)
        axes[0].set_title("介数中心度分布", fontsize=12, fontweight="bold")
        axes[0].grid(True, alpha=0.3)

        # 累积分布
        sorted_vals = np.sort(values)[::-1]
        axes[1].plot(range(1, len(sorted_vals) + 1), sorted_vals,
                     color="darkred", linewidth=1.5)
        axes[1].set_xlabel("节点排名", fontsize=11)
        axes[1].set_ylabel("介数中心度", fontsize=11)
        axes[1].set_title("介数中心度累计排序", fontsize=12, fontweight="bold")
        if sorted_vals[0] > 0:
            axes[1].set_yscale("log")
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        path = os.path.join(output_dir, f"centrality_dist_{timestamp}.png")
        plt.savefig(path, dpi=200, bbox_inches="tight")
        plt.close()

    def _plot_degree_distribution(self, output_dir: str, timestamp: str):
        """绘制度分布"""
        fig, ax = plt.subplots(figsize=(8, 5))

        degrees = [d for _, d in self.G.degree()]
        ax.hist(degrees, bins=20, color="steelblue", edgecolor="black", alpha=0.7)
        ax.set_xlabel("节点度", fontsize=11)
        ax.set_ylabel("节点数", fontsize=11)
        ax.set_title("转发网络度分布", fontsize=12, fontweight="bold")
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        path = os.path.join(output_dir, f"degree_dist_{timestamp}.png")
        plt.savefig(path, dpi=200, bbox_inches="tight")
        plt.close()

    def _plot_top_posts(self, output_dir: str, timestamp: str):
        """绘制转发量最高的微博"""
        if not self.posts:
            return

        fig, ax = plt.subplots(figsize=(10, 6))

        sorted_posts = sorted(self.posts, key=lambda x: x.get("reposts_count", 0),
                              reverse=True)[:10]

        names = [p.get("user_name", "未知")[:6] for p in sorted_posts]
        reposts = [p.get("reposts_count", 0) for p in sorted_posts]

        bars = ax.barh(range(len(names)), reposts, color="darkorange", alpha=0.8)
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names, fontsize=9)
        ax.set_xlabel("转发量", fontsize=11)
        ax.set_title("转发量 Top 10 微博", fontsize=12, fontweight="bold")
        ax.invert_yaxis()

        for bar, v in zip(bars, reposts):
            ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                    str(v), ha="left", va="center", fontsize=9)

        plt.tight_layout()
        path = os.path.join(output_dir, f"top_posts_{timestamp}.png")
        plt.savefig(path, dpi=200, bbox_inches="tight")
        plt.close()

    def _plot_communities(self, output_dir: str, timestamp: str):
        """绘制社区结构"""
        fig, ax = plt.subplots(figsize=(14, 10))

        G_undirected = self.G.to_undirected()
        # 取前100个节点
        nodes = list(G_undirected.nodes())[:100]
        subG = G_undirected.subgraph(nodes)
        pos = nx.spring_layout(subG, k=3, iterations=100, seed=42)

        colors = plt.cm.Set3(np.linspace(0, 1, len(self.communities)))
        node_colors = {}
        for i, community in enumerate(self.communities):
            for node in community:
                if node in subG:
                    node_colors[node] = colors[i]

        max_deg = max(dict(subG.degree()).values())
        if max_deg == 0:
            max_deg = 1
        nc = [node_colors.get(n, (0.5, 0.5, 0.5)) for n in subG.nodes()]
        ns = [200 + 800 * (subG.degree(n) / max_deg) for n in subG.nodes()]

        nx.draw(subG, pos, node_color=nc, node_size=ns, ax=ax,
                with_labels=False, alpha=0.7, edge_color="gray", width=0.5)

        ax.set_title("微博转发网络社区结构", fontsize=14, fontweight="bold")
        ax.axis("off")

        plt.tight_layout()
        path = os.path.join(output_dir, f"communities_{timestamp}.png")
        plt.savefig(path, dpi=200, bbox_inches="tight")
        plt.close()

    def run_full_analysis(self, output_dir: str = "output") -> dict:
        """运行完整分析流程"""
        os.makedirs(output_dir, exist_ok=True)

        self.build_network()
        stats = self.network_statistics()
        metrics = self.calculate_centrality()
        communities = self.detect_communities()
        brokers = self.identify_key_brokers(top_n=20)
        viz_path = self.generate_visualizations(output_dir)

        # 保存分析结果
        results = {
            "network_stats": stats,
            "key_brokers": brokers,
            "num_communities": len(communities),
            "analysis_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "output_dir": output_dir,
        }

        # 导出关键数据
        self.node_stats.to_csv(os.path.join(output_dir, "node_centrality.csv"),
                               index=False, encoding="utf-8-sig")

        with open(os.path.join(output_dir, "analysis_results.json"), "w",
                  encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        brokers_df = pd.DataFrame(brokers)
        brokers_df.to_csv(os.path.join(output_dir, "key_brokers.csv"),
                          index=False, encoding="utf-8-sig")

        return results


# ============ 示例数据 ============
SAMPLE_POSTS = [
    {"weibo_id": "A001", "user_id": "U001", "user_name": "榕江守望者",
     "content": "榕江水位暴涨，求转发！平永镇告急，需要救生艇和食物！",
     "timestamp": "2025-06-24 08:30", "reposts_count": 1520, "comments_count": 345, "likes_count": 2800},
    {"weibo_id": "A002", "user_id": "U002", "user_name": "村超小将",
     "content": "球场已被淹，我们正在组织清淤，需要更多人帮忙！",
     "timestamp": "2025-06-24 09:15", "reposts_count": 890, "comments_count": 210, "likes_count": 1500},
    {"weibo_id": "A003", "user_id": "U003", "user_name": "贵州日报V",
     "content": "#为榕江搭把手# 紧急救援通道开启，请有需要的人联系我们",
     "timestamp": "2025-06-24 07:00", "reposts_count": 3200, "comments_count": 560, "likes_count": 5200},
    {"weibo_id": "A004", "user_id": "U004", "user_name": "公益救援队",
     "content": "我们已到达榕江，急需了解各安置点物资缺口，请互相转告",
     "timestamp": "2025-06-24 10:20", "reposts_count": 680, "comments_count": 430, "likes_count": 1200},
    {"weibo_id": "A005", "user_id": "U005", "user_name": "爱心传递者",
     "content": "转发！榕江二中安置点缺水和方便面，附近的朋友帮帮忙",
     "timestamp": "2025-06-24 11:00", "reposts_count": 2100, "comments_count": 380, "likes_count": 3400},
    {"weibo_id": "A006", "user_id": "U006", "user_name": "星空志愿者",
     "content": "已联系到物资，正在送往榕江，感谢大家的接力转发！",
     "timestamp": "2025-06-24 12:30", "reposts_count": 450, "comments_count": 120, "likes_count": 890},
    {"weibo_id": "A007", "user_id": "U007", "user_name": "时事观察者",
     "content": "分析榕江洪灾：三江汇流的地理因素是成灾关键，预警机制仍需完善",
     "timestamp": "2025-06-24 14:00", "reposts_count": 340, "comments_count": 280, "likes_count": 560},
    {"weibo_id": "A008", "user_id": "U008", "user_name": "温暖传递",
     "content": "#这就是中国人的团结# 看到大家都在为榕江加油，太感动了",
     "timestamp": "2025-06-24 15:00", "reposts_count": 780, "comments_count": 150, "likes_count": 2100},
    {"weibo_id": "A009", "user_id": "U009", "user_name": "本地通",
     "content": "榕江最新路况：高速已恢复通行，国道321部分路段仍需绕行",
     "timestamp": "2025-06-25 08:00", "reposts_count": 560, "comments_count": 180, "likes_count": 920},
    {"weibo_id": "A010", "user_id": "U010", "user_name": "应急救援中心",
     "content": "官方通报：榕江已安全转移5.1万人，设立安置点23个",
     "timestamp": "2025-06-25 10:00", "reposts_count": 1800, "comments_count": 420, "likes_count": 4100},
]

SAMPLE_RELATIONS = [
    {"from_user_id": "U011", "from_user_name": "小赵在贵阳", "to_weibo_id": "A001", "to_user_id": "U001", "to_user_name": "榕江守望者"},
    {"from_user_id": "U012", "from_user_name": "爱心人士张", "to_weibo_id": "A001", "to_user_id": "U001", "to_user_name": "榕江守望者"},
    {"from_user_id": "U013", "from_user_name": "远方祝福", "to_weibo_id": "A001", "to_user_id": "U001", "to_user_name": "榕江守望者"},
    {"from_user_id": "U014", "from_user_name": "贵州老乡会", "to_weibo_id": "A003", "to_user_id": "U003", "to_user_name": "贵州日报V"},
    {"from_user_id": "U015", "from_user_name": "媒体人李", "to_weibo_id": "A003", "to_user_id": "U003", "to_user_name": "贵州日报V"},
    {"from_user_id": "U016", "from_user_name": "正能量传播", "to_weibo_id": "A003", "to_user_id": "U003", "to_user_name": "贵州日报V"},
    {"from_user_id": "U017", "from_user_name": "学生志愿者", "to_weibo_id": "A005", "to_user_id": "U005", "to_user_name": "爱心传递者"},
    {"from_user_id": "U018", "from_user_name": "社区工作者", "to_weibo_id": "A005", "to_user_id": "U005", "to_user_name": "爱心传递者"},
    {"from_user_id": "U019", "from_user_name": "热心网友", "to_weibo_id": "A010", "to_user_id": "U010", "to_user_name": "应急救援中心"},
    {"from_user_id": "U020", "from_user_name": "新闻记者", "to_weibo_id": "A010", "to_user_id": "U010", "to_user_name": "应急救援中心"},
    {"from_user_id": "U021", "from_user_name": "公益人小王", "to_weibo_id": "A004", "to_user_id": "U004", "to_user_name": "公益救援队"},
    {"from_user_id": "U022", "from_user_name": "物资对接", "to_weibo_id": "A004", "to_user_id": "U004", "to_user_name": "公益救援队"},
    {"from_user_id": "U023", "from_user_name": "转发助力", "to_weibo_id": "A008", "to_user_id": "U008", "to_user_name": "温暖传递"},
    {"from_user_id": "U024", "from_user_name": "城市守护者", "to_weibo_id": "A002", "to_user_id": "U002", "to_user_name": "村超小将"},
    {"from_user_id": "U025", "from_user_name": "体育爱好者", "to_weibo_id": "A002", "to_user_id": "U002", "to_user_name": "村超小将"},
    # 转发链（多级转发）
    {"from_user_id": "U026", "from_user_name": "转发链1", "to_weibo_id": "A001", "to_user_id": "U011", "to_user_name": "小赵在贵阳"},
    {"from_user_id": "U027", "from_user_name": "转发链2", "to_weibo_id": "A001", "to_user_id": "U011", "to_user_name": "小赵在贵阳"},
    {"from_user_id": "U028", "from_user_name": "转发链3", "to_weibo_id": "A001", "to_user_id": "U026", "to_user_name": "转发链1"},
    {"from_user_id": "U029", "from_user_name": "转发链4", "to_weibo_id": "A003", "to_user_id": "U014", "to_user_name": "贵州老乡会"},
    {"from_user_id": "U030", "from_user_name": "转发链5", "to_weibo_id": "A003", "to_user_id": "U015", "to_user_name": "媒体人李"},
    {"from_user_id": "U031", "from_user_name": "转发链6", "to_weibo_id": "A003", "to_user_id": "U029", "to_user_name": "转发链4"},
    {"from_user_id": "U032", "from_user_name": "转发链7", "to_weibo_id": "A005", "to_user_id": "U017", "to_user_name": "学生志愿者"},
    {"from_user_id": "U033", "from_user_name": "转发链8", "to_weibo_id": "A005", "to_user_id": "U018", "to_user_name": "社区工作者"},
    {"from_user_id": "U034", "from_user_name": "转发链9", "to_weibo_id": "A010", "to_user_id": "U019", "to_user_name": "热心网友"},
    {"from_user_id": "U035", "from_user_name": "转发链10", "to_weibo_id": "A010", "to_user_id": "U020", "to_user_name": "新闻记者"},
    # 跨社区连接（弱关系桥梁）
    {"from_user_id": "U036", "from_user_name": "桥梁节点1", "to_weibo_id": "A001", "to_user_id": "U003", "to_user_name": "贵州日报V"},
    {"from_user_id": "U037", "from_user_name": "桥梁节点2", "to_weibo_id": "A005", "to_user_id": "U004", "to_user_name": "公益救援队"},
    {"from_user_id": "U038", "from_user_name": "桥梁节点3", "to_weibo_id": "A008", "to_user_id": "U010", "to_user_name": "应急救援中心"},
    {"from_user_id": "U039", "from_user_name": "桥梁节点4", "to_weibo_id": "A002", "to_user_id": "U005", "to_user_name": "爱心传递者"},
    {"from_user_id": "U040", "from_user_name": "桥梁节点5", "to_weibo_id": "A003", "to_user_id": "U008", "to_user_name": "温暖传递"},
]
