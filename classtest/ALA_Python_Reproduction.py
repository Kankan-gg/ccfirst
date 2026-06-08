"""
人工旅鼠算法 (Artificial Lemming Algorithm, ALA) Python 复现
=============================================================
论文原文: Yaning Xiao, Hao Cui, Ruba Abu Khurma, Pedro A. Castillo
"Artificial lemming algorithm: A novel bionic meta-heuristic technique
 for solving real-world engineering optimization problems"
Artificial Intelligence Review, Vol. 58, Article 84, 2025

本代码将原文 MATLAB 实现翻译为 Python，并包含标准基准测试函数的测试。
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
import warnings
warnings.filterwarnings('ignore')

# ===================== 基准测试函数 =====================

def Sphere(x):
    """Sphere函数 - 单峰"""
    return np.sum(x ** 2)

def Rastrigin(x):
    """Rastrigin函数 - 多峰"""
    dim = len(x)
    return 10 * dim + np.sum(x ** 2 - 10 * np.cos(2 * np.pi * x))

def Rosenbrock(x):
    """Rosenbrock函数 - 单峰，病态"""
    return np.sum(100 * (x[1:] - x[:-1] ** 2) ** 2 + (1 - x[:-1]) ** 2)

def Ackley(x):
    """Ackley函数 - 多峰"""
    dim = len(x)
    sum1 = np.sum(x ** 2)
    sum2 = np.sum(np.cos(2 * np.pi * x))
    return -20 * np.exp(-0.2 * np.sqrt(sum1 / dim)) - np.exp(sum2 / dim) + 20 + np.e

def Griewank(x):
    """Griewank函数 - 多峰"""
    dim = len(x)
    sum1 = np.sum(x ** 2) / 4000
    prod1 = np.prod(np.cos(x / np.sqrt(np.arange(1, dim + 1))))
    return sum1 - prod1 + 1

def Schwefel(x):
    """Schwefel函数 - 多峰"""
    dim = len(x)
    return 418.9829 * dim - np.sum(x * np.sin(np.sqrt(np.abs(x))))

# 测试函数配置：名称、函数、下界、上界、维度、全局最优值
BENCHMARK_FUNCTIONS = {
    'F1_Sphere':     {'func': Sphere,    'lb': -100, 'ub': 100,  'dim': 30, 'optimum': 0},
    'F2_Rastrigin':  {'func': Rastrigin, 'lb': -5.12, 'ub': 5.12, 'dim': 30, 'optimum': 0},
    'F3_Rosenbrock': {'func': Rosenbrock,'lb': -30,   'ub': 30,   'dim': 30, 'optimum': 0},
    'F4_Ackley':     {'func': Ackley,    'lb': -32,   'ub': 32,   'dim': 30, 'optimum': 0},
    'F5_Griewank':   {'func': Griewank,  'lb': -600,  'ub': 600,  'dim': 30, 'optimum': 0},
    'F6_Schwefel':   {'func': Schwefel,  'lb': -500,  'ub': 500,  'dim': 30, 'optimum': 0},
}


# ===================== Levy 飞行 =====================

def Levy(dim):
    """
    Levy飞行，用于ALA的逃避捕食者阶段
    参数:
        dim: 维度
    返回:
        step: Levy飞行步长向量
    """
    beta = 1.5
    sigma = (np.math.gamma(1 + beta) * np.sin(np.pi * beta / 2) /
             (np.math.gamma((1 + beta) / 2) * beta * 2 ** ((beta - 1) / 2))) ** (1 / beta)
    u = np.random.randn(dim) * sigma
    v = np.random.randn(dim)
    step = u / np.abs(v) ** (1 / beta)
    return step


# ===================== ALA 算法主程序 =====================

def ALA(N, MaxFEs, lb, ub, dim, fobj):
    """
    人工旅鼠算法 (Artificial Lemming Algorithm)

    参数:
        N: 种群大小 (搜索个体数量)
        MaxFEs: 最大函数评估次数
        lb: 下界 (标量或数组)
        ub: 上界 (标量或数组)
        dim: 问题维度
        fobj: 目标函数 (适应度函数)

    返回:
        Score: 最优适应度值
        Position: 最优位置
        Convergence_curve: 收敛曲线
    """
    # 将 lb, ub 转换为数组
    if np.isscalar(lb):
        lb = np.full(dim, lb)
        ub = np.full(dim, ub)

    # 初始化种群
    X = np.random.rand(N, dim) * (ub - lb) + lb

    # 记录最优
    Best_Pos = np.zeros(dim)
    Best_Score = np.inf
    fitness = np.zeros(N)

    Convergence_curve = []
    vec_flag = [1, -1]  # 方向标志

    FEs = 0

    # 初始评估
    for i in range(N):
        FEs += 1
        fitness[i] = fobj(X[i, :])
        if fitness[i] < Best_Score:
            Best_Score = fitness[i]
            Best_Pos = X[i, :].copy()

    # 主优化循环
    while FEs < MaxFEs:
        RB = np.random.randn(N, dim)  # 布朗运动
        F = vec_flag[np.random.randint(0, 2)]  # 随机方向标志 (-1 或 1)
        theta = 2 * np.arctan(1 - FEs / MaxFEs)  # 时变参数

        Xnew = np.zeros_like(X)

        for i in range(N):
            E = 2 * np.log(1 / np.random.random()) * theta  # 能量参数

            if E > 1:  # 探索阶段
                if np.random.random() < 0.3:
                    # (1) 长距离迁徙
                    r1 = 2 * np.random.rand(dim) - 1
                    rand_idx = np.random.randint(N)
                    Xnew[i, :] = (Best_Pos + F * RB[i, :] *
                                  (r1 * (Best_Pos - X[i, :]) +
                                   (1 - r1) * (X[i, :] - X[rand_idx, :])))
                else:
                    # (2) 挖洞行为
                    r2 = np.random.random() * (1 + np.sin(0.5 * FEs))
                    rand_idx = np.random.randint(N)
                    Xnew[i, :] = X[i, :] + F * r2 * (Best_Pos - X[rand_idx, :])

            else:  # 开发阶段
                if np.random.random() < 0.5:
                    # (3) 觅食行为 (螺旋搜索)
                    radius = np.sqrt(np.sum((Best_Pos - X[i, :]) ** 2))
                    r3 = np.random.random()
                    spiral = radius * (np.sin(2 * np.pi * r3) + np.cos(2 * np.pi * r3))
                    Xnew[i, :] = Best_Pos + F * X[i, :] * spiral * np.random.random()
                else:
                    # (4) 逃避捕食者 (Levy飞行)
                    G = 2 * (1 if np.random.random() > 0.5 else -1) * (1 - FEs / MaxFEs)
                    levy_step = Levy(dim)
                    Xnew[i, :] = Best_Pos + F * G * levy_step * (Best_Pos - X[i, :])

        # 边界检查和评估
        for i in range(N):
            # 边界修正
            Xnew[i, :] = np.clip(Xnew[i, :], lb, ub)

            # 评估新解
            new_fit = fobj(Xnew[i, :])
            FEs += 1

            # 贪婪选择
            if new_fit < fitness[i]:
                X[i, :] = Xnew[i, :].copy()
                fitness[i] = new_fit

            if fitness[i] < Best_Score:
                Best_Score = fitness[i]
                Best_Pos = X[i, :].copy()

        # 记录收敛曲线
        Convergence_curve.append(Best_Score)

    return Best_Score, Best_Pos, np.array(Convergence_curve)


# ===================== 单次测试函数 =====================

def run_single_test(func_name, func_config, N=30, MaxFEs=30000):
    """
    运行单次ALA测试
    """
    fobj = func_config['func']
    lb = func_config['lb']
    ub = func_config['ub']
    dim = func_config['dim']

    best_score, best_pos, conv_curve = ALA(N, MaxFEs, lb, ub, dim, fobj)

    return best_score, conv_curve


# ===================== 多次实验与统计 =====================

def run_multiple_trials(func_name, func_config, num_runs=20, N=30, MaxFEs=30000):
    """
    多次运行ALA并统计结果
    """
    results = []
    all_curves = []

    for run in range(num_runs):
        best_score, conv_curve = run_single_test(func_name, func_config, N, MaxFEs)
        results.append(best_score)
        all_curves.append(conv_curve)

    results = np.array(results)

    stats = {
        'mean': np.mean(results),
        'std': np.std(results),
        'best': np.min(results),
        'worst': np.max(results),
        'median': np.median(results),
    }

    return stats, np.array(all_curves)


# ===================== 可视化 =====================

def plot_convergence(all_curves, func_name, stats):
    """绘制收敛曲线（中文标注）"""
    plt.figure(figsize=(10, 6))

    mean_curve = np.mean(all_curves, axis=0)
    lower_bound = np.percentile(all_curves, 25, axis=0)
    upper_bound = np.percentile(all_curves, 75, axis=0)

    iterations = np.arange(1, len(mean_curve) + 1)

    for i in range(min(10, all_curves.shape[0])):
        plt.semilogy(iterations, all_curves[i], alpha=0.15, color='gray', linewidth=0.5)

    plt.semilogy(iterations, mean_curve, 'b-', linewidth=2.5, label='平均收敛曲线')
    plt.fill_between(iterations, lower_bound, upper_bound, alpha=0.3, color='blue',
                     label='25%-75% 百分位区间')

    plt.xlabel('迭代次数', fontsize=14)
    plt.ylabel('最优适应度值 (对数坐标)', fontsize=14)
    # 中英文混合：函数名保持英文专业术语
    name_cn = func_name.replace('_', ' ')
    plt.title(f'ALA 算法在 {name_cn} 上的收敛曲线\n'
              f'平均值={stats["mean"]:.2e}, 标准差={stats["std"]:.2e}, '
              f'最优值={stats["best"]:.2e}', fontsize=12)
    plt.legend(fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f'classtest/ALA_{func_name}_convergence.png', dpi=150)
    plt.close()


def plot_results_summary(all_stats):
    """绘制所有函数的结果汇总对比（中文标注）"""
    func_names = list(all_stats.keys())
    # 中文名称映射
    name_map = {
        'F1_Sphere': 'Sphere',
        'F2_Rastrigin': 'Rastrigin',
        'F3_Rosenbrock': 'Rosenbrock',
        'F4_Ackley': 'Ackley',
        'F5_Griewank': 'Griewank',
        'F6_Schwefel': 'Schwefel',
    }
    cn_labels = [name_map.get(f, f) for f in func_names]

    mean_vals = [all_stats[f]['mean'] for f in func_names]
    std_vals = [all_stats[f]['std'] for f in func_names]

    plt.figure(figsize=(12, 5))
    x_pos = np.arange(len(func_names))

    bars = plt.bar(x_pos, mean_vals, yerr=std_vals, capsize=5,
                   color='steelblue', alpha=0.8, edgecolor='navy')

    plt.yscale('log')
    plt.xticks(x_pos, cn_labels, rotation=45, ha='right', fontsize=11)
    plt.ylabel('平均最优适应度值 (对数坐标)', fontsize=13)
    plt.title('ALA 算法在基准测试函数上的性能表现 (30维, 20次独立运行)', fontsize=14)
    plt.grid(True, alpha=0.3, axis='y')

    for bar, val, std in zip(bars, mean_vals, std_vals):
        plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.1,
                 f'{val:.1e}\n±{std:.1e}', ha='center', va='bottom',
                 fontsize=8, rotation=0)

    plt.tight_layout()
    plt.savefig('classtest/ALA_Summary_Benchmark.png', dpi=150)
    plt.close()


# ===================== 主程序 =====================

if __name__ == '__main__':
    print("=" * 70)
    print("人工旅鼠算法 (ALA) Python 复现")
    print("论文: Artificial Lemming Algorithm: A Novel Bionic Meta-Heuristic Technique")
    print("=" * 70)

    # 算法参数
    N = 30          # 种群大小
    MaxFEs = 30000  # 最大函数评估次数
    num_runs = 20   # 独立运行次数

    all_stats = {}

    # 对每个基准函数进行测试
    for func_name, config in BENCHMARK_FUNCTIONS.items():
        print(f"\n{'='*60}")
        print(f"测试函数: {func_name}")
        print(f"{'='*60}")
        print(f"  维度: {config['dim']}D, 范围: [{config['lb']}, {config['ub']}]")
        print(f"  种群大小: {N}, 最大评估次数: {MaxFEs}")
        print(f"  独立运行次数: {num_runs}")

        try:
            stats, all_curves = run_multiple_trials(func_name, config, num_runs, N, MaxFEs)
            all_stats[func_name] = stats

            print(f"  结果统计:")
            print(f"    最优值: {stats['best']:.2e}")
            print(f"    最差值: {stats['worst']:.2e}")
            print(f"    平均值: {stats['mean']:.2e}")
            print(f"    中位数: {stats['median']:.2e}")
            print(f"    标准差: {stats['std']:.2e}")

            # 绘制收敛曲线
            plot_convergence(all_curves, func_name, stats)
            print(f"  收敛曲线已保存: ALA_{func_name}_convergence.png")

        except Exception as e:
            print(f"  错误: {e}")

    # 绘制汇总结果
    if all_stats:
        plot_results_summary(all_stats)
        print(f"\n{'='*60}")
        print("汇总结果已保存: ALA_Summary_Benchmark.png")
        print("=" * 60)

        # 打印汇总表格
        print(f"\n{'='*80}")
        print(f"{'函数':<20} {'平均值':<15} {'标准差':<15} {'最优值':<15} {'最差值':<15}")
        print(f"{'='*80}")
        for func_name, stats in all_stats.items():
            print(f"{func_name:<20} {stats['mean']:<15.2e} {stats['std']:<15.2e} "
                  f"{stats['best']:<15.2e} {stats['worst']:<15.2e}")
        print(f"{'='*80}")

    print("\n程序运行完毕！")
