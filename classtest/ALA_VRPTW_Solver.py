"""
使用人工旅鼠算法（ALA）求解 VRPTW 问题
==========================================
问题描述：
- 1个配送中心(节点0) + 49个客户点
- 每辆车容量上限 60
- 每个客户有服务时间窗 [E_i, L_i]，早到/晚到有二次惩罚
- 目标：最小化总运输时间 + 时间窗惩罚
- 需分析车辆数量对目标值的影响
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun', 'STSong']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.family'] = 'sans-serif'
import numpy as np
import math
import openpyxl
import warnings
warnings.filterwarnings('ignore')

# ===================== 数据读取 =====================

def load_vrptw_data(filepath):
    """从Excel加载VRPTW数据"""
    wb = openpyxl.load_workbook(filepath)

    # 读取节点信息
    ws1 = wb['节点属性信息']
    nodes = {}
    capacity = 60  # 默认值

    for row in ws1.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        node_id = int(row[0])
        early = int(row[1])
        late = int(row[2])
        service_time = int(row[3])
        demand = int(row[4])

        if node_id == 0:
            if row[6] is not None:
                capacity = int(row[6])

        nodes[node_id] = {
            'early': early,
            'late': late,
            'service_time': service_time,
            'demand': demand
        }

    # 读取旅行时间矩阵
    ws2 = wb['旅行时间矩阵']
    travel_time = {}
    for row in ws2.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        i = int(row[0])
        for j, val in enumerate(row[1:], start=0):
            if val is not None:
                travel_time[(i, j)] = int(val)

    return nodes, travel_time, capacity


# ===================== VRPTW 解码 =====================

def decode_solution(priority_vector, nodes, travel_time, capacity):
    """
    将连续优先值向量解码为VRPTW路径

    参数:
        priority_vector: 长度为(num_customers)的连续值向量 (每个客户的优先级)
        nodes: 节点信息字典
        travel_time: 运输时间字典
        capacity: 车辆容量

    返回:
        routes: 路径列表，每条路径为客户ID列表
        total_travel: 总运输时间
        total_penalty: 总时间窗惩罚
        schedule: 每条路径的到达/开始/离开时间
    """
    num_nodes = len(nodes)
    customer_ids = [i for i in range(1, num_nodes)]  # 节点0是depot

    # 按优先级排序得到客户访问顺序
    order = np.argsort(priority_vector)
    permutation = [customer_ids[i] for i in order]

    # 贪心分割：在容量约束下分割路径
    routes = []
    current_route = []
    current_load = 0

    for cust in permutation:
        demand = nodes[cust]['demand']
        if current_load + demand <= capacity:
            current_route.append(cust)
            current_load += demand
        else:
            if current_route:
                routes.append(current_route)
            current_route = [cust]
            current_load = demand

    if current_route:
        routes.append(current_route)

    # 计算每条路径的运输时间和时间窗惩罚
    total_travel = 0
    total_penalty = 0
    all_schedules = []

    for route in routes:
        # 从depot出发
        current_time = 0
        prev_node = 0
        route_travel = 0
        route_penalty = 0
        route_schedule = []

        for cust in route:
            # 行驶到下一个客户
            travel = travel_time.get((prev_node, cust), travel_time.get((cust, prev_node), 1))
            current_time += travel
            route_travel += travel

            # 无空闲等待：立刻开始服务
            start_time = current_time
            early = nodes[cust]['early']
            late = nodes[cust]['late']
            service_time = nodes[cust]['service_time']

            # 时间窗惩罚（二次形式）
            early_penalty = max(0, early - start_time) ** 2 * 10  # α=10
            late_penalty = max(0, start_time - late) ** 2 * 20   # β=20
            penalty = early_penalty + late_penalty
            route_penalty += penalty

            # 服务完成后离开
            current_time = start_time + service_time
            prev_node = cust

            route_schedule.append({
                'customer': cust,
                'arrival': current_time - service_time,
                'start': start_time,
                'finish': current_time,
                'early_penalty': early_penalty,
                'late_penalty': late_penalty
            })

        # 返回depot
        return_travel = travel_time.get((prev_node, 0), travel_time.get((0, prev_node), 1))
        current_time += return_travel
        route_travel += return_travel

        total_travel += route_travel
        total_penalty += route_penalty
        all_schedules.append(route_schedule)

    return routes, total_travel, total_penalty, all_schedules


def compute_fitness(priority_vector, nodes, travel_time, capacity,
                    w_penalty=1.0, w_vehicle=50.0):
    """
    计算适应度（最小化目标）

    目标 = 总运输时间 + 时间窗惩罚 + 车辆数惩罚
    """
    routes, total_travel, total_penalty, _ = decode_solution(
        priority_vector, nodes, travel_time, capacity
    )

    num_vehicles = len(routes)
    fitness = total_travel + total_penalty * w_penalty + num_vehicles * w_vehicle

    return fitness


# ===================== ALA 算法 =====================

def Levy(dim):
    """Levy飞行"""
    beta = 1.5
    sigma = (math.gamma(1 + beta) * np.sin(np.pi * beta / 2) /
             (math.gamma((1 + beta) / 2) * beta * 2 ** ((beta - 1) / 2))) ** (1 / beta)
    u = np.random.randn(dim) * sigma
    v = np.random.randn(dim)
    return u / np.abs(v) ** (1 / beta)


def ALA(N, MaxFEs, lb, ub, dim, fobj):
    """
    人工旅鼠算法 (Artificial Lemming Algorithm)
    """
    if np.isscalar(lb):
        lb = np.full(dim, lb)
        ub = np.full(dim, ub)

    X = np.random.rand(N, dim) * (ub - lb) + lb

    Best_Pos = np.zeros(dim)
    Best_Score = np.inf
    fitness = np.zeros(N)

    Convergence_curve = []
    vec_flag = [1, -1]

    FEs = 0

    for i in range(N):
        FEs += 1
        fitness[i] = fobj(X[i, :])
        if fitness[i] < Best_Score:
            Best_Score = fitness[i]
            Best_Pos = X[i, :].copy()

    while FEs < MaxFEs:
        RB = np.random.randn(N, dim)
        F = vec_flag[np.random.randint(0, 2)]
        theta = 2 * np.arctan(1 - FEs / MaxFEs)

        Xnew = np.zeros_like(X)

        for i in range(N):
            E = 2 * np.log(1 / np.random.random()) * theta

            if E > 1:
                if np.random.random() < 0.3:
                    r1 = 2 * np.random.rand(dim) - 1
                    rand_idx = np.random.randint(N)
                    Xnew[i, :] = (Best_Pos + F * RB[i, :] *
                                  (r1 * (Best_Pos - X[i, :]) +
                                   (1 - r1) * (X[i, :] - X[rand_idx, :])))
                else:
                    r2 = np.random.random() * (1 + np.sin(0.5 * FEs))
                    rand_idx = np.random.randint(N)
                    Xnew[i, :] = X[i, :] + F * r2 * (Best_Pos - X[rand_idx, :])
            else:
                if np.random.random() < 0.5:
                    radius = np.sqrt(np.sum((Best_Pos - X[i, :]) ** 2))
                    r3 = np.random.random()
                    spiral = radius * (np.sin(2 * np.pi * r3) + np.cos(2 * np.pi * r3))
                    Xnew[i, :] = Best_Pos + F * X[i, :] * spiral * np.random.random()
                else:
                    G = 2 * (1 if np.random.random() > 0.5 else -1) * (1 - FEs / MaxFEs)
                    levy_step = Levy(dim)
                    Xnew[i, :] = Best_Pos + F * G * levy_step * (Best_Pos - X[i, :])

        for i in range(N):
            Xnew[i, :] = np.clip(Xnew[i, :], lb, ub)
            new_fit = fobj(Xnew[i, :])
            FEs += 1

            if new_fit < fitness[i]:
                X[i, :] = Xnew[i, :].copy()
                fitness[i] = new_fit

            if fitness[i] < Best_Score:
                Best_Score = fitness[i]
                Best_Pos = X[i, :].copy()

        Convergence_curve.append(Best_Score)

    return Best_Score, Best_Pos, np.array(Convergence_curve)


# ===================== 结果可视化 =====================

def plot_route_map(routes, all_schedules, nodes, travel_time, filename):
    """绘制路径地图（中文标注）"""
    num_nodes = len(nodes)
    n_customers = num_nodes - 1

    # 构建距离矩阵用于MDS
    dist_matrix = np.zeros((num_nodes, num_nodes))
    for i in range(num_nodes):
        for j in range(num_nodes):
            dist_matrix[i, j] = travel_time.get((i, j), travel_time.get((j, i), 1))

    # 简易MDS：使用前两个特征向量
    J = np.eye(num_nodes) - np.ones((num_nodes, num_nodes)) / num_nodes
    B = -0.5 * J @ (dist_matrix ** 2) @ J
    eigvals, eigvecs = np.linalg.eigh(B)
    idx = np.argsort(eigvals)[::-1]
    eigvals = eigvals[idx]
    eigvecs = eigvecs[:, idx]

    coords = eigvecs[:, :2] * np.sqrt(np.abs(eigvals[:2]))

    colors = plt.cm.tab20(np.linspace(0, 1, len(routes)))

    plt.figure(figsize=(14, 10))

    # 绘制配送中心
    plt.scatter(coords[0, 0], coords[0, 1], c='red', s=200, marker='s',
                edgecolors='black', linewidths=2, zorder=5, label='配送中心')

    # 绘制客户点
    for i in range(1, num_nodes):
        plt.scatter(coords[i, 0], coords[i, 1], c='lightblue', s=80,
                    edgecolors='gray', linewidths=1, zorder=4)
        plt.annotate(str(i), (coords[i, 0], coords[i, 1]),
                     textcoords="offset points", xytext=(3, 3), fontsize=7)

    # 绘制每条路径
    for r_idx, (route, schedule) in enumerate(zip(routes, all_schedules)):
        color = colors[r_idx]
        path = [0] + route + [0]
        for k in range(len(path) - 1):
            i, j = path[k], path[k + 1]
            plt.plot([coords[i, 0], coords[j, 0]],
                     [coords[i, 1], coords[j, 1]],
                     c=color, linewidth=1.5, alpha=0.7, zorder=3)

    plt.title(f'VRPTW 路径规划方案 — {len(routes)} 辆车', fontsize=16)
    plt.legend(fontsize=12)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()


def plot_convergence_curve(convergence, filename):
    """绘制收敛曲线（中文标注）"""
    plt.figure(figsize=(10, 6))
    plt.plot(convergence, 'b-', linewidth=2)
    plt.xlabel('迭代次数', fontsize=14)
    plt.ylabel('适应度值', fontsize=14)
    plt.title('ALA 算法求解 VRPTW 的收敛曲线', fontsize=16)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()


# ===================== 主程序 =====================

if __name__ == '__main__':
    print("=" * 70)
    print("使用人工旅鼠算法(ALA)求解VRPTW问题")
    print("=" * 70)

    # 加载数据
    data_path = 'D:/pycharm/cc/classtest/优化问题及数据/参考算例.xlsx'
    nodes, travel_time, capacity = load_vrptw_data(data_path)

    num_nodes = len(nodes)
    num_customers = num_nodes - 1  # 减去depot

    print(f"\n节点总数: {num_nodes} (1个配送中心 + {num_customers}个客户)")
    print(f"车辆容量: {capacity}")

    # 检查数据
    demands = [nodes[i]['demand'] for i in range(1, num_nodes)]
    total_demand = sum(demands)
    min_vehicles_needed = int(np.ceil(total_demand / capacity))
    print(f"总需求量: {total_demand}, 最少所需车辆数: {min_vehicles_needed}")

    # ALA参数
    N = 50          # 种群大小
    MaxFEs = 50000  # 最大评估次数
    dim = num_customers
    lb, ub = 0, 1  # 优先值范围

    # ===== 场景1：无限车辆（默认） =====
    print(f"\n{'='*60}")
    print("场景1: 车辆数量充足")
    print(f"{'='*60}")
    print(f"ALA参数: 种群={N}, 最大评估次数={MaxFEs}, 维度={dim}")

    def fobj_standard(x):
        return compute_fitness(x, nodes, travel_time, capacity,
                               w_penalty=1.0, w_vehicle=50.0)

    best_score, best_pos, conv_curve = ALA(N, MaxFEs, lb, ub, dim, fobj_standard)

    routes, total_travel, total_penalty, all_schedules = decode_solution(
        best_pos, nodes, travel_time, capacity
    )

    print(f"\n优化结果:")
    print(f"  使用车辆数: {len(routes)}")
    print(f"  总运输时间: {total_travel}")
    print(f"  总时间窗惩罚: {total_penalty:.2f}")
    print(f"  综合目标值: {best_score:.2f}")

    print(f"\n路径详情:")
    for r_idx, (route, schedule) in enumerate(zip(routes, all_schedules)):
        route_demand = sum(nodes[c]['demand'] for c in route)
        route_travel = 0
        route_penalty = 0
        prev = 0
        for s in schedule:
            route_travel += travel_time.get((prev, s['customer']),
                                            travel_time.get((s['customer'], prev), 1))
            route_penalty += s['early_penalty'] + s['late_penalty']
            prev = s['customer']
        route_travel += travel_time.get((prev, 0), travel_time.get((0, prev), 1))

        early_violations = sum(1 for s in schedule if s['early_penalty'] > 0)
        late_violations = sum(1 for s in schedule if s['late_penalty'] > 0)

        print(f"\n  车辆{r_idx+1}: {[0] + route + [0]}")
        print(f"    载货量: {route_demand}/{capacity}")
        print(f"    路径运输时间: {route_travel}")
        print(f"    时间窗惩罚: {route_penalty:.2f} (早到违反:{early_violations}, 晚到违反:{late_violations})")

        # 打印每个客户的到达时间
        for s in schedule:
            status = ''
            if s['early_penalty'] > 0:
                status = f"(早到{s['start'] - nodes[s['customer']]['early']}单位)"
            elif s['late_penalty'] > 0:
                status = f"(晚到{s['start'] - nodes[s['customer']]['late']}单位)"
            print(f"    客户{s['customer']:2d}: 到达={s['arrival']:2d}, "
                  f"开始={s['start']:2d}, 完成={s['finish']:2d}, "
                  f"时间窗=[{nodes[s['customer']]['early']:2d},{nodes[s['customer']]['late']:2d}] {status}")

    # 绘制收敛曲线和路径图
    plot_convergence_curve(conv_curve, 'classtest/VRPTW_Convergence.png')
    plot_route_map(routes, all_schedules, nodes, travel_time,
                   'classtest/VRPTW_Route_Map.png')

    # ===== 场景2：分析车辆数量影响 =====
    print(f"\n{'='*60}")
    print("场景2: 车辆数量对目标值的影响分析")
    print(f"{'='*60}")

    vehicle_counts = list(range(min_vehicles_needed, min(min_vehicles_needed + 8, 20)))
    vehicle_results = []

    for nv in vehicle_counts:
        print(f"\n  测试车辆数: {nv}")

        def make_fobj(max_vehicles):
            def fobj_limited(x):
                routes, total_travel, total_penalty, _ = decode_solution(
                    x, nodes, travel_time, capacity
                )
                num_vehicles = len(routes)
                penalty = 0
                if num_vehicles > max_vehicles:
                    penalty = (num_vehicles - max_vehicles) * 10000
                return total_travel + total_penalty + penalty
            return fobj_limited

        fobj_limited = make_fobj(nv)

        best_score_v, best_pos_v, _ = ALA(N, MaxFEs, lb, ub, dim, fobj_limited)
        routes_v, travel_v, penalty_v, _ = decode_solution(
            best_pos_v, nodes, travel_time, capacity
        )
        actual_vehicles = len(routes_v)

        vehicle_results.append({
            'max_vehicles': nv,
            'actual_vehicles': actual_vehicles,
            'total_travel': travel_v,
            'total_penalty': penalty_v,
            'total_cost': travel_v + penalty_v
        })

        print(f"    实际使用: {actual_vehicles}辆, 运输时间: {travel_v}, "
              f"时间窗惩罚: {penalty_v:.2f}")

    # 绘制车辆数量影响分析图（中文标注）
    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    n_trucks = [r['max_vehicles'] for r in vehicle_results]
    costs = [r['total_cost'] for r in vehicle_results]

    plt.plot(n_trucks, costs, 'bo-', linewidth=2, markersize=8)
    plt.xlabel('可用车辆数上限', fontsize=12)
    plt.ylabel('总成本 (运输时间 + 时间窗惩罚)', fontsize=12)
    plt.title('可用车辆数对总成本的影响', fontsize=13)
    plt.grid(True, alpha=0.3)

    plt.subplot(1, 2, 2)
    actual_used = [r['actual_vehicles'] for r in vehicle_results]
    plt.plot(n_trucks, actual_used, 'rs-', linewidth=2, markersize=8)
    plt.plot(n_trucks, n_trucks, 'k--', alpha=0.5, label='理论上限')
    plt.xlabel('可用车辆数上限', fontsize=12)
    plt.ylabel('实际使用车辆数', fontsize=12)
    plt.title('实际使用 vs 可用车辆数', fontsize=13)
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('classtest/VRPTW_Vehicle_Analysis.png', dpi=150)
    plt.close()

    # 汇总结果
    print(f"\n{'='*70}")
    print("VRPTW求解完成！生成文件:")
    print(f"  - VRPTW_Convergence.png (收敛曲线)")
    print(f"  - VRPTW_Route_Map.png    (路径地图)")
    print(f"  - VRPTW_Vehicle_Analysis.png (车辆数量影响分析)")
    print(f"{'='*70}")
