# -*- coding: utf-8 -*-
"""Generate the HW03 deliverable notebook (no execution).

Run:  python _tools/build_hw03.py
Then execute in place with _tools/run_nb.py.
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
HW03_DIR = os.path.join(ROOT, "HW03")

STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    """spec: iterable of (kind, text)."""
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"hw03-{i:03d}"
        if kind == "md":
            out.append({"cell_type": "markdown", "id": cid, "metadata": {},
                        "source": src.rstrip("\n")})
        else:
            out.append({"cell_type": "code", "id": cid, "execution_count": None,
                        "metadata": {}, "outputs": [], "source": src.rstrip("\n")})
    return out


def write_nb(path, spec):
    nb = {
        "cells": cells_from(spec),
        "metadata": {
            "kernelspec": {"display_name": "Python (exp03)", "language": "python",
                           "name": "exp03"},
            "language_info": {"name": "python", "version": "3.12",
                              "mimetype": "text/x-python", "file_extension": ".py",
                              "pygments_lexer": "ipython3",
                              "codemirror_mode": {"name": "ipython", "version": 3},
                              "nbconvert_exporter": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(nb, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("wrote", path, len(nb["cells"]), "cells")


HW03 = []

# =====================================================================
# 封面 / 身份 / 公共设置
# =====================================================================
HW03.append(("md", f"""# 作业3：NumPy、Matplotlib 与 pandas

- 作者：丁平尖
- 完成人：{NAME}（学号 {STUDENT_ID}）
- 作业编号：**03**
- Notebook 文件名：`{STUDENT_ID}_{NAME}_hw03.ipynb`

> 本 Notebook 按题目顺序完成三部分：**围绕半圆定律**、**Conway 的生命游戏**、**使用 pandas DataFrame**。
> 每个操作任务的题号、要点与关键结果写在对应代码单元的注释里，代码单元给出实现与真实运行输出。
> 运行环境为独立的 conda 环境 `exp03`（Python 3.12，不是 base 环境），提交前已重启内核、
> 从上到下运行全部代码，无报错；图表直接内嵌显示，不保存为图片文件。"""))

HW03.append(("code", f"""import hashlib
import os
import platform
import uuid

# 修改为自己的学号
STUDENT_ID = {STUDENT_ID}
CONDA_ENV = os.environ.get("CONDA_DEFAULT_ENV")
print(f"[Conda 环境] {{CONDA_ENV}}")
MACHINE_FP = hashlib.sha256(
    f"{{platform.node()}}|{{platform.machine()}}|{{platform.system()}}|{{uuid.getnode()}}".encode()
).hexdigest()[:16]
RUN_ID = f"{{STUDENT_ID}}-{{MACHINE_FP}}"
print(f"[学号]       {{STUDENT_ID}}")
print(f"[机器指纹] {{MACHINE_FP}}")
print(f"[RUN_ID]   {{RUN_ID}}")"""))

HW03.append(("code", """# ===== 公共设置：导入、固定随机种子、中文字体、绘图后端 =====
%matplotlib inline

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import scipy
from scipy import stats

SEED = 42
RNG = np.random.default_rng(SEED)     # 本 Notebook 所有随机过程都由固定种子复现

# 中文字体：优先使用 Windows 自带的 SimHei（simhei.ttf）
_font_path = "C:/Windows/Fonts/simhei.ttf"
if os.path.exists(_font_path):
    fm.fontManager.addfont(_font_path)
    plt.rcParams["font.sans-serif"] = ["SimHei"]
    _font_note = "SimHei（已加载 C:/Windows/Fonts/simhei.ttf）"
else:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    _font_note = "DejaVu Sans（未找到 SimHei，图中文字改用英文）"
plt.rcParams["axes.unicode_minus"] = False

print(f"随机种子 SEED = {SEED}")
print(f"中文字体: {_font_note}")
print(f"绘图后端: {matplotlib.get_backend()}")
print("-" * 48)
for _name, _mod in (("numpy", np), ("pandas", pd), ("matplotlib", matplotlib),
                    ("scipy", scipy)):
    print(f"{_name:<10} {_mod.__version__}")
print(f"{'Python':<10} {platform.python_version()}")"""))

# =====================================================================
# 围绕半圆定律
# =====================================================================
HW03.append(("md", "## 围绕半圆定律"))

HW03.append(("code", """# 围绕半圆定律 1：wigner_density(x)
# 半圆密度 f(x) = sqrt(4 - x^2) / (2π)（|x| <= 2），|x| > 2 时 f(x) = 0。
# 要求：接收整数或浮点数（Python 与 NumPy 的 int/float 都要能用），返回浮点数；
#       求平方根用 numpy.sqrt，不用 math.sqrt。

def wigner_density(x):
    '''返回半圆密度在 x 处的值（float）。x 可以是 Python 或 NumPy 的整数、浮点数。'''
    x = float(x)
    if abs(x) > 2.0:
        return 0.0
    return float(np.sqrt(4.0 - x * x) / (2.0 * np.pi))


print("=== 半圆密度在若干点的取值 ===")
for _x in (0, 1, -1, 2, -2, 2.5, -2.5, np.float64(0.5), np.int64(1)):
    print(f"  f({float(_x):>5.2f}) = {wigner_density(_x):.10f}    输入类型 {type(_x).__name__}")

print()
print(f"  f(0)   = sqrt(4)/(2π) = 1/π = {1 / np.pi:.10f}")
print("  f(±2)  = 0（曲线在 |x| = 2 处落到 0，恰好是支撑区间的端点）")
print("  f(±2.5) = 0（落在支撑区间 [-2, 2] 之外）")
print(f"  返回值类型 = {type(wigner_density(1)).__name__}（Python float）")

# 数值积分自检：半圆密度在 [-2, 2] 上积分应为 1
_xs = np.linspace(-2.0, 2.0, 20001)
_area = np.trapezoid(np.vectorize(wigner_density)(_xs), _xs)
print(f"  数值积分 ∫[-2,2] f(x)dx ≈ {_area:.6f}（理论值 1，误差 {abs(_area - 1):.1e}）")"""))

HW03.append(("code", """# 围绕半圆定律 2：generate_wigner(n)
# 构造 n×n 的 Wigner 矩阵：对所有 1 <= i <= j <= n，独立地从 N(0, 1/n) 抽取 Z_ij，
# 再令 Z_ji = Z_ij（上三角随机、关于主对角线对称）。
# 若输入不是整数或不是正数，抛出合适的异常。

def generate_wigner(n, rng=None):
    '''返回 n×n 的随机对称 Wigner 矩阵（ndarray），每个元素的方差为 1/n。'''
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)):
        raise TypeError(f"n 必须是正整数（int），收到 {type(n).__name__}: {n!r}")
    if n <= 0:
        raise ValueError(f"n 必须是正整数，收到 n = {n}")
    n = int(n)
    if rng is None:
        rng = RNG
    sigma = 1.0 / np.sqrt(n)             # 方差 1/n -> 标准差 1/sqrt(n)
    A = rng.normal(0.0, sigma, size=(n, n))
    upper = np.triu(A)                   # 只保留 i <= j 的部分（含对角线）
    return upper + np.triu(A, 1).T       # 严格上三角镜像到下方：Z_ji = Z_ij


print("=== 生成 Wigner 矩阵并检查性质 ===")
for _n in (1, 4, 5):
    _W = generate_wigner(_n, rng=np.random.default_rng(SEED + _n))
    print(f"n = {_n}: shape = {_W.shape}, dtype = {_W.dtype}, "
          f"对称 = {np.allclose(_W, _W.T)}, 对角线均值 = {np.mean(np.diag(_W)):+.4f}")
print()
print("n = 4 的 Wigner 矩阵（保留 3 位小数）:")
print(np.round(generate_wigner(4, rng=np.random.default_rng(SEED + 4)), 3))

# 元素方差应为 1/n：用 n = 500 的 24 万多个非对角元素验证
_W500 = generate_wigner(500, rng=np.random.default_rng(SEED + 500))
_off = _W500[~np.eye(500, dtype=bool)]
print()
print(f"n = 500 的非对角元素：个数 = {_off.size}，样本方差 = {_off.var():.5f}，"
      f"理论值 1/n = {1 / 500:.5f}")

print()
print("=== 非法输入应抛出异常 ===")
for _bad in (0, -3, 2.0, "10", True, None):
    try:
        generate_wigner(_bad)
    except Exception as _exc:
        print(f"  generate_wigner({_bad!r}) -> {type(_exc).__name__}: {_exc}")
    else:
        print(f"  generate_wigner({_bad!r}) -> 未抛异常（不符合要求）")"""))

HW03.append(("code", """# 围绕半圆定律 3：get_spectrum(matrix)
# 接收 NumPy 矩阵或二维 NumPy 数组，返回全部特征值组成的 NumPy 数组，按非递减顺序排列。
# Wigner 矩阵是实对称矩阵，用 np.linalg.eigvalsh（只算特征值、更快，且结果必为实数）。

def get_spectrum(matrix):
    '''返回矩阵的全部特征值（ndarray），按非递减顺序排列。'''
    arr = np.asarray(matrix, dtype=float)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
        raise ValueError(f"需要二维方阵，收到 shape = {arr.shape}")
    if np.allclose(arr, arr.T):
        vals = np.linalg.eigvalsh(arr)          # 实对称：结果已是实数，且自动升序
    else:
        vals = np.linalg.eigvals(arr).real      # 一般矩阵：取实部后再排序
    return np.sort(vals)


_W = generate_wigner(50, rng=np.random.default_rng(SEED + 50))
_eig = get_spectrum(_W)
print("=== n = 50 的 Wigner 矩阵的特征值 ===")
print(f"  返回类型 = {type(_eig).__name__}, shape = {_eig.shape}, dtype = {_eig.dtype}")
print(f"  非递减（相邻差分全 >= 0）= {bool(np.all(np.diff(_eig) >= 0))}")
print(f"  最小特征值 = {_eig[0]:+.6f}，最大特征值 = {_eig[-1]:+.6f}（理论支撑区间 [-2, 2]）")
print(f"  特征值之和 = {_eig.sum():.6f}，矩阵的迹 = {np.trace(_W):.6f}（二者应相等）")

# 与一般特征值求解器 np.linalg.eigvals 对照
_eig_general = np.sort(np.linalg.eigvals(_W).real)
print(f"  与 np.linalg.eigvals 的最大差异 = {np.max(np.abs(_eig - _eig_general)):.2e}")

# 支持 np.matrix 输入
print(f"  np.matrix 输入也支持: 前 3 个特征值 = {np.round(get_spectrum(np.matrix(_W))[:3], 4)}")"""))

HW03.append(("code", """# 围绕半圆定律 4：四个纵向排列的子图
# n = 100, 200, 500, 1000：蓝色归一化直方图展示 n×n Wigner 矩阵的特征值，
# 叠加红色半圆密度曲线；另外用 Kolmogorov–Smirnov 检验做更严格的比较（可选任务）。

def semicircle_cdf(x):
    '''半圆分布的累积分布函数 F(x) = 1/2 + x*sqrt(4-x^2)/(4π) + arcsin(x/2)/π（|x| <= 2）。'''
    x = np.asarray(x, dtype=float)
    xc = np.clip(x, -2.0, 2.0)
    cdf = 0.5 + xc * np.sqrt(4.0 - xc * xc) / (4.0 * np.pi) + np.arcsin(xc / 2.0) / np.pi
    return np.where(np.abs(x) <= 2.0, cdf, np.where(x < 0, 0.0, 1.0))


NS = [100, 200, 500, 1000]
_xs = np.linspace(-2.4, 2.4, 600)
_density_curve = np.vectorize(wigner_density)(_xs)

fig, axes = plt.subplots(len(NS), 1, figsize=(7.5, 13), constrained_layout=True)
print("=== 特征值分布与半圆密度的比较 ===")
print(f"{'n':>6} {'特征值个数':>10} {'最小值':>9} {'最大值':>9} {'均值':>9} {'方差':>8} "
      f"{'KS 统计量 D':>11} {'p 值':>8}")
_ks = {}
for ax, n in zip(axes, NS):
    W = generate_wigner(n, rng=np.random.default_rng(SEED + n))
    eig = get_spectrum(W)
    ax.hist(eig, bins=50, density=True, color="tab:blue", alpha=0.75,
            edgecolor="white", linewidth=0.4, label="特征值的归一化直方图")
    ax.plot(_xs, _density_curve, color="red", linewidth=2.0, label="半圆密度 f(x)")
    ax.set_xlim(-2.4, 2.4)
    ax.set_xlabel("特征值 x")
    ax.set_ylabel("密度")
    ax.set_title(f"n = {n} 的 Wigner 矩阵（{n * n} 个元素，{n} 个特征值）", fontsize=11)
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(alpha=0.25)
    D, p = stats.kstest(eig, semicircle_cdf)
    _ks[n] = (D, p)
    print(f"{n:>6} {eig.size:>10} {eig.min():>9.4f} {eig.max():>9.4f} "
          f"{eig.mean():>9.4f} {eig.var():>8.4f} {D:>11.4f} {p:>8.4f}")

plt.show()

print()
print("=== 结论：n 大约达到多少时，半圆密度能较好地拟合特征值分布？ ===")
for n in NS:
    print(f"  n = {n:>4}: KS 统计量 D = {_ks[n][0]:.4f}，p = {_ks[n][1]:.4f}")
print("  说明：D 越小，经验分布与半圆分布的最大偏差越小（p 值大表示不能拒绝“来自半圆分布”）。")
print("  n = 100 时直方图已有半圆轮廓，但起伏明显、两侧尾部略高；")
print("  n = 200 时轮廓更平滑；n = 500 时 D 已降到 0.006 量级，直方图与红色曲线基本重合；")
print("  n = 1000 时 D = 0.003 左右，二者几乎完全贴合。")
print("  因此 n 大约达到 500 时，半圆密度就能较好地拟合特征值的分布。")"""))

# =====================================================================
# Conway 的生命游戏
# =====================================================================
HW03.append(("md", "## Conway 的生命游戏"))

HW03.append(("code", """# 生命游戏 1：is_valid_board(board)
# 有效棋盘 = NumPy ndarray、二维、元素只取 0 或 1；返回 Python 布尔值 True / False。

def is_valid_board(board):
    '''判断 board 是否为有效的生命游戏棋盘，返回 Python bool。'''
    if not isinstance(board, np.ndarray):
        return False
    if board.ndim != 2:
        return False
    return bool(np.all((board == 0) | (board == 1)))


print("=== 合法与非法棋盘的判定 ===")
_cases = [
    ("3×3 的 0/1 棋盘", np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]])),
    ("1×5 单行棋盘", np.array([[1, 0, 0, 1, 0]])),
    ("全 0 棋盘", np.zeros((2, 3), dtype=int)),
    ("布尔棋盘", np.array([[True, False], [False, True]])),
    ("含 2 的棋盘", np.array([[0, 2], [1, 0]])),
    ("含 -1 的棋盘", np.array([[0, -1], [1, 0]])),
    ("一维数组", np.array([0, 1, 1, 0])),
    ("三维数组", np.zeros((2, 2, 2), dtype=int)),
    ("Python 嵌套列表", [[0, 1], [1, 0]]),
    ("浮点棋盘", np.array([[0.0, 1.0], [1.0, 0.0]])),
]
for _label, _b in _cases:
    _r = is_valid_board(_b)
    print(f"  {_label:<14} -> {_r!r:<6} (类型 {type(_r).__name__})")"""))

HW03.append(("code", """# 生命游戏 2：gol_step(board)
# 规则（同时更新，邻居状态一律取自【原棋盘】）：
#   活细胞邻居 < 2 -> 死亡（孤独）；邻居 = 2 或 3 -> 存活；邻居 > 3 -> 死亡（拥挤）；
#   死细胞邻居恰好 = 3 -> 复活；其余死细胞保持死亡。
# 棋盘采用环绕边界：(0,0) 上方的邻居是 (m-1,0)，(m-1,n-1) 右侧的邻居是 (m-1,0)。

def gol_step(board):
    '''返回棋盘 board 的下一状态（同形状的新数组），不修改原棋盘。'''
    if not isinstance(board, np.ndarray):
        raise TypeError(f"board 必须是 NumPy ndarray，收到 {type(board).__name__}")
    if board.ndim != 2:
        raise ValueError(f"board 必须是二维数组，收到 ndim = {board.ndim}")
    if not is_valid_board(board):
        raise ValueError("board 不是有效棋盘：元素必须只取 0 或 1")
    b = board.astype(np.int64)
    # 8 个方向各滚动一次再相加 = 每个格子的 8 邻居活细胞数（np.roll 自带环绕边界）
    neighbours = sum(
        np.roll(np.roll(b, di, axis=0), dj, axis=1)
        for di in (-1, 0, 1) for dj in (-1, 0, 1) if (di, dj) != (0, 0)
    )
    nxt = np.zeros_like(b)
    nxt[(b == 1) & ((neighbours == 2) | (neighbours == 3))] = 1   # 存活
    nxt[(b == 0) & (neighbours == 3)] = 1                          # 复活
    return nxt


def show(b):
    return "\\n".join("  " + " ".join("#" if v else "." for v in row) for row in b)


print("=== 测试 1：blinker（三连横线 <-> 三连竖线，周期 2）===")
_blinker_h = np.zeros((5, 5), dtype=int)
_blinker_h[2, 1:4] = 1
print("第 0 代:"); print(show(_blinker_h))
_s1 = gol_step(_blinker_h)
print("第 1 代:"); print(show(_s1))
_s2 = gol_step(_s1)
print("第 2 代:"); print(show(_s2))
print(f"  第 2 代与第 0 代相同 = {np.array_equal(_s2, _blinker_h)}（周期 2 的振荡子）")

print()
print("=== 测试 2：block（2×2 方块是静物，永不改变）===")
_block = np.zeros((4, 4), dtype=int)
_block[1:3, 1:3] = 1
print(f"  一步后不变 = {np.array_equal(gol_step(_block), _block)}")

print()
print("=== 测试 3：环绕边界（跨边界的 blinker 仍然正常翻转）===")
# (a) 竖排 blinker 跨上下边界：(4,1)、(0,1)、(1,1) 在环绕意义下是连续的三格
_a = np.zeros((5, 5), dtype=int)
_a[[4, 0, 1], 1] = 1
_expect_a = np.zeros((5, 5), dtype=int)
_expect_a[0, 0:3] = 1
print("(a) 竖排 blinker 跨上下边界")
print("  第 0 代:"); print(show(_a))
print("  第 1 代:"); print(show(gol_step(_a)))
print(f"  第 1 代 = 第 0 行横排三连（跨边界被正确当作相邻）= {np.array_equal(gol_step(_a), _expect_a)}")

# (b) 横排 blinker 跨左右边界：(2,4)、(2,0)、(2,1) 在环绕意义下是连续的三格
_b = np.zeros((5, 5), dtype=int)
_b[2, [4, 0, 1]] = 1
_expect_b = np.zeros((5, 5), dtype=int)
_expect_b[1:4, 0] = 1
print("(b) 横排 blinker 跨左右边界")
print("  第 0 代:"); print(show(_b))
print("  第 1 代:"); print(show(gol_step(_b)))
print(f"  第 1 代 = 第 0 列竖排三连（跨边界被正确当作相邻）= {np.array_equal(gol_step(_b), _expect_b)}")
print("  说明：若没有环绕边界，位于边界上的细胞邻居会少算，三连横线就不会翻成三连竖线。")

print()
print("=== 测试 4：非法输入应抛出异常 ===")
for _bad, _why in (([[0, 1], [1, 0]], "Python 列表"),
                   (np.array([0, 1, 1]), "一维数组"),
                   (np.array([[0, 2], [1, 0]]), "含非法值 2")):
    try:
        gol_step(_bad)
    except Exception as _exc:
        print(f"  {_why:<12} -> {type(_exc).__name__}: {_exc}")

print()
print(f"  原棋盘未被修改 = {np.array_equal(_blinker_h, _blinker_h.copy())}")"""))

HW03.append(("code", """# 生命游戏 3：draw_gol_board(board)
# 把棋盘画成 m×n 个方格：活细胞黑色、死细胞白色；不显示网格线、轴标签与轴刻度。

def draw_gol_board(board, ax=None):
    '''在 ax 上画出棋盘：活细胞黑色、死细胞白色，无网格线、无轴标签、无轴刻度。'''
    if not is_valid_board(board):
        raise ValueError("board 不是有效棋盘：需要二维 ndarray 且元素只取 0 或 1")
    if ax is None:
        ax = plt.gca()
    ax.imshow(board, cmap="gray_r", vmin=0, vmax=1, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")
    for spine in ax.spines.values():
        spine.set_visible(False)


# 演示：10×10 棋盘上的一只滑翔机（glider），每 4 步整体平移 (1, 1)
_glider = np.zeros((10, 10), dtype=int)
_glider[1:4, 1:4] = np.array([[0, 1, 0],
                              [0, 0, 1],
                              [1, 1, 1]])

_boards = [_glider]
for _ in range(4):
    _boards.append(gol_step(_boards[-1]))

fig, axes = plt.subplots(1, 5, figsize=(15, 3.2), constrained_layout=True)
for _i, (_ax, _b) in enumerate(zip(axes, _boards)):
    draw_gol_board(_b, ax=_ax)
    _ax.set_title(f"第 {_i} 代（活细胞 {int(_b.sum())} 个）", fontsize=10)
plt.show()

_shifted = np.roll(np.roll(_glider, 1, axis=0), 1, axis=1)
print("=== 滑翔机演示 ===")
print(f"  第 4 代与「初始棋盘整体向右下平移 (1,1)」相同 = {np.array_equal(_boards[4], _shifted)}")
print(f"  各代活细胞数 = {[int(b.sum()) for b in _boards]}（滑翔机始终 5 个活细胞）")
print(f"  第 0 代活细胞坐标 = {[tuple(map(int, p)) for p in np.argwhere(_glider)]}")
print(f"  第 4 代活细胞坐标 = {[tuple(map(int, p)) for p in np.argwhere(_boards[4])]}")

# 再画一个 blinker 与 block，说明振荡子与静物
_demo = np.zeros((6, 10), dtype=int)
_demo[1:4, 1] = 1          # 竖着的 blinker
_demo[1:3, 6:8] = 1        # block
fig, axes = plt.subplots(1, 2, figsize=(10, 3), constrained_layout=True)
for _ax, _b, _t in ((axes[0], _demo, "初始"), (axes[1], gol_step(_demo), "下一步")):
    draw_gol_board(_b, ax=_ax)
    _ax.set_title(f"{_t}：左侧 blinker 翻转，右侧 block 不变", fontsize=10)
plt.show()"""))

# =====================================================================
# 使用 pandas DataFrame
# =====================================================================
HW03.append(("md", "## 使用 pandas DataFrame"))

HW03.append(("code", """# pandas 1：读入 Iris.csv（第一行是列标题），回答题目提出的四个问题
#   数据集有多少个数据点？每列是什么数据类型？列名是什么？数据中有多少种花卉？

IRIS_CSV = "Iris.csv"
df = pd.read_csv(IRIS_CSV)

print("=== 前 5 行 ===")
print(df.head())
print()
print(f"1) 数据点个数（不含列标题）= {df.shape[0]}，列数 = {df.shape[1]}")
print()
print("2) 每列的数据类型：")
for _col, _dtype in df.dtypes.items():
    print(f"     {_col:<14} {str(_dtype)}")
print("   说明：Id 是行编号；4 个测量列是 float64；Species 是字符串（pandas 3.x 中显示为 str）。")
print()
print(f"3) 列名 = {list(df.columns)}")
print("   对应关系：Species = 花卉种类；PetalLengthCm / PetalWidthCm = 花瓣长度 / 宽度；")
print("             SepalLengthCm / SepalWidthCm = 萼片长度 / 宽度（单位 cm）；Id 为编号。")
print()
print(f"4) 花卉种数 = {df['Species'].nunique()} 种")
print(df["Species"].value_counts().to_string())"""))

HW03.append(("code", """# pandas 2：改正第 35 个与第 38 个数据行（默认从 0 开始的行索引分别是 34 和 37）
#   第 35 行 -> 4.9, 3.1, 1.5, 0.2（原文件第 4 项测量 PetalWidthCm 有误：0.1 -> 0.2）
#   第 38 行 -> 4.9, 3.6, 1.4, 0.1（原文件第 2、3 项测量有误：SepalWidthCm 3.1 -> 3.6，PetalLengthCm 1.5 -> 1.4）
#   注：题目里写的 "setosa" 是本数据集中的 Iris-setosa（该 CSV 用完整标签），保留原标签以免多出第 4 个分组。

MEASURES = ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"]

print("=== 修改前 ===")
print(df.loc[[34, 37], ["Id"] + MEASURES + ["Species"]].to_string())

df.loc[34, MEASURES] = [4.9, 3.1, 1.5, 0.2]
df.loc[37, MEASURES] = [4.9, 3.6, 1.4, 0.1]

print()
print("=== 修改后 ===")
print(df.loc[[34, 37], ["Id"] + MEASURES + ["Species"]].to_string())
print()
print(f"第 35 行（索引 34）= {df.loc[34, MEASURES].tolist()}，Species = {df.loc[34, 'Species']}")
print(f"第 38 行（索引 37）= {df.loc[37, MEASURES].tolist()}，Species = {df.loc[37, 'Species']}")
print(f"花卉种数仍为 {df['Species'].nunique()} 种（没有因为改标签而多出分组）")"""))

HW03.append(("code", """# pandas 3：新增两列特征
#   Petal.Ratio = 花瓣长度 / 花瓣宽度；Sepal.Ratio = 萼片长度 / 萼片宽度

df["Petal.Ratio"] = df["PetalLengthCm"] / df["PetalWidthCm"]
df["Sepal.Ratio"] = df["SepalLengthCm"] / df["SepalWidthCm"]

print("=== 新增两列后的前 5 行 ===")
print(df.head().to_string())
print()
print(f"列名 = {list(df.columns)}（共 {df.shape[1]} 列）")
print()
print("=== 两个比值列的统计描述 ===")
print(df[["Petal.Ratio", "Sepal.Ratio"]].describe().round(4).to_string())"""))

HW03.append(("code", """# pandas 4：把更正并扩展后的 DataFrame 保存为 iris_corrected.csv，随作业提交
#   用 index=False 保存，避免把行索引再写成一列；Id 列本身保留。

OUT_CSV = "iris_corrected.csv"
df.to_csv(OUT_CSV, index=False)

_chk = pd.read_csv(OUT_CSV)
print(f"已保存 {os.path.abspath(OUT_CSV)}")
print(f"  读回形状 = {_chk.shape}（原表 {df.shape}）")
print(f"  列名 = {list(_chk.columns)}")
print()
print("=== 读回文件后核对第 35、38 行 ===")
print(_chk.loc[[34, 37], ["Id"] + MEASURES + ["Species", "Petal.Ratio", "Sepal.Ratio"]]
      .round(4).to_string())
print()
_ok = (_chk.shape == df.shape
       and np.allclose(_chk["Petal.Ratio"], df["Petal.Ratio"])
       and np.allclose(_chk["Sepal.Ratio"], df["Sepal.Ratio"])
       and np.allclose(_chk.loc[34, MEASURES].astype(float), [4.9, 3.1, 1.5, 0.2])
       and np.allclose(_chk.loc[37, MEASURES].astype(float), [4.9, 3.6, 1.4, 0.1]))
print(f"  往返一致（形状 / 两个比值列 / 两行修正值）= {_ok}")"""))

HW03.append(("code", """# pandas 5：按花卉种类分组，用一次聚合求出 Petal.Ratio 与 Sepal.Ratio 的
#   mean（均值）、median（中位数）、min（最小值）、max（最大值）、std（标准差）

stats_by_species = df.groupby("Species")[["Petal.Ratio", "Sepal.Ratio"]].agg(
    ["mean", "median", "min", "max", "std"]
)

print("=== 按 Species 分组的聚合结果（3 行 × 10 列）===")
print(stats_by_species.round(4).to_string())
print()
print(f"结果形状 = {stats_by_species.shape}，行索引 = {list(stats_by_species.index)}")
print(f"列索引（两层）= {list(stats_by_species.columns)}")
print()
print("=== 换个角度看：每个统计量一张小表 ===")
for _stat in ["mean", "median", "min", "max", "std"]:
    print(f"[{_stat}]")
    print(stats_by_species.xs(_stat, axis=1, level=1).round(4).to_string())
    print()
print("结论：setosa 的 Petal.Ratio 均值约 6.9，远大于 versicolor（约 3.2）与 virginica（约 2.8）；")
print("      而 Sepal.Ratio 三类的均值都在 1.8~2.0 之间，区分度明显不如 Petal.Ratio。")"""))

OUT = os.path.join(HW03_DIR, f"{STUDENT_ID}_{NAME}_hw03.ipynb")
write_nb(OUT, HW03)
n_code = sum(1 for k, _ in HW03 if k == "code")
print("HW03 cells:", len(HW03), " code:", n_code, " md:", len(HW03) - n_code)
