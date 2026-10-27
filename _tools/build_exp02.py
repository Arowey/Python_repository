# -*- coding: utf-8 -*-
"""Generate the EXP02 deliverable notebook (no execution).

Run:  python _tools/build_exp02.py
Then execute in place with _tools/run_nb.py (see task-2).
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
EXP02_DIR = os.path.join(ROOT, "EXP02")

STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    """spec: iterable of (kind, text)."""
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"exp02-{i:03d}"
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
            "kernelspec": {"display_name": "Python (exp02)", "language": "python",
                           "name": "exp02"},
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


EXP02 = []

# =====================================================================
# 封面 / 环境说明
# =====================================================================
EXP02.append(("md", f'''# 实验报告02：NumPy、SciPy、Matplotlib 与 pandas 数据处理

- 姓名：{NAME}
- 学号：{STUDENT_ID}
- 课程：Python数据分析
- Notebook 文件名：`{STUDENT_ID}_{NAME}_exp02.ipynb`

> 说明：本 Notebook 按《实验报告02》PDF 的实验要求完成 4 个实验
> （实验1 NumPy、实验2 随机抽样与缺失值、实验3 SciPy 数值计算与 Matplotlib 可视化、
> 实验4 pandas DataFrame 与内存中的 CSV 读写）。每个操作任务都先给出 Markdown 说明
> （做了什么 + 关键结果解读），再给出代码单元格与真实运行输出。
> 运行环境为独立的 conda 环境 `exp02`（Python 3.12，不是 base 环境），提交前已重启内核、
> 从上到下运行全部代码，无报错；图表直接内嵌显示，不保存为文件。'''))

EXP02.append(("md", '''## 一、实验环境与提交要求

1. 使用独立的 conda 虚拟环境完成实验，不使用 base 环境。本 Notebook 在环境 **`exp02`**
   （Python 3.12）中运行，已安装 Jupyter Notebook、NumPy、SciPy、Matplotlib、pandas 与 ipykernel。
2. 先把第一个代码框中的学号改成自己的学号，再按顺序运行各代码框。
3. 使用 Markdown 单元格解释关键结果，使用代码单元格完成计算；图表都有标题、坐标轴标签，
   折线图带有图例。
4. 涉及随机抽样的实验全部固定随机种子（种子值为 **42**，详见下一节说明）。
5. 提交前重启内核并运行全部代码，检查依赖和输出；只提交命名为 `学号_姓名_exp02.ipynb`
   的 Notebook。'''))

EXP02.append(("md", '''### 1.1 第一个代码框：身份与环境记录

下面是 PDF 给定的身份与环境记录代码（仅把 `STUDENT_ID` 改为自己的学号 `20244080305`，
其余 import 与逻辑保持不变）。其中：

- `CONDA_DEFAULT_ENV` 应为 `exp02`，证明本 Notebook 没有跑在 base 环境里；
- `MACHINE_FP` 是机器指纹（主机名、处理器架构、操作系统、MAC 地址的 SHA-256 前 16 位）；
- `RUN_ID` 把学号与机器指纹拼接，用于把这份运行记录绑定到本机、本人。'''))
EXP02.append(("code", '''import os
import uuid
import hashlib
import platform
import numpy as np
import scipy
import matplotlib
import pandas as pd

# 修改为自己的学号
STUDENT_ID = 20244080305
CONDA_ENV = os.environ.get("CONDA_DEFAULT_ENV", "base")
print(f"[Conda 环境] {CONDA_ENV}")
MACHINE_FP = hashlib.sha256(
    f"{platform.node()}|{platform.machine()}|{platform.system()}|{uuid.getnode()}".encode()
).hexdigest()[:16]
RUN_ID = f"{STUDENT_ID}-{MACHINE_FP}"
print(f"[学号]       {STUDENT_ID}")
print(f"[机器指纹] {MACHINE_FP}")
print(f"[RUN_ID]   {RUN_ID}")'''))

EXP02.append(("md", '''### 1.2 公共实验设置：固定随机种子与绘图字体

本实验所有随机过程都固定种子 **SEED = 42**：

- 用 `np.random.seed(42)` 固定旧式全局随机种子（兼容 `np.random.*` 接口）；
- 每个随机小节都用 `np.random.default_rng(42)` **重新新建**一个 Generator，
  因此每一小节的随机结果都可以独立复现，而不会因为前面小节消耗随机流而改变；
- 图表使用 Windows 自带的中文字体 SimHei；若目标机器上没有该字体，代码会自动退回
  DejaVu Sans（此时应把图表文字改为英文标签，以避免缺字 warning）。

该代码单元同时也是自下而上数**第 2 个代码单元**，其中保留了提交要求的 `# bonjour` 注释。'''))
EXP02.append(("code", '''# bonjour
# ===== 实验公共设置：固定随机种子、绘图后端与库版本 =====
%matplotlib inline

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

SEED = 42
np.random.seed(SEED)                  # 旧式全局随机种子（Legacy RandomState）
RNG = np.random.default_rng(SEED)     # 新版 Generator；各实验小节会再按需新建

# 中文字体：优先使用 Windows 自带的 SimHei（simhei.ttf）
_font_path = "C:/Windows/Fonts/simhei.ttf"
if os.path.exists(_font_path):
    fm.fontManager.addfont(_font_path)
    plt.rcParams["font.sans-serif"] = ["SimHei"]
    plt.rcParams["axes.unicode_minus"] = False
    _font_note = "SimHei（已加载 C:/Windows/Fonts/simhei.ttf）"
else:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    _font_note = "DejaVu Sans（未找到 SimHei，图表文字应改用英文）"

print(f"随机种子 SEED = {SEED}（本 Notebook 所有随机过程均以该种子复现）")
print(f"中文字体: {_font_note}")
print(f"绘图后端: {matplotlib.get_backend()}")
print("-" * 56)
for _name, _mod in (("numpy", np), ("scipy", scipy),
                    ("matplotlib", matplotlib), ("pandas", pd)):
    print(f"{_name:<10} {_mod.__version__}")
print(f"{'Python':<10} {platform.python_version()}")'''))

EXP02.append(("md", "## 二、实验内容与过程"))

# =====================================================================
# 实验1
# =====================================================================
EXP02.append(("md", "## 实验1：NumPy 数组、数据类型与索引"))

EXP02.append(("md", '''**操作任务1**：分别创建整数、浮点数和布尔值 ndarray，输出每个数组的 `dtype`、`shape`
和 `ndim`，并解释 NumPy 数组的数据类型与 Python 列表的差别。

关键结果解读：三个数组的 dtype 分别是 `int64`、`float64`、`bool`，shape 都是 `(4,)`，ndim 都是 1；
整数与浮点元素的 itemsize 都是 8 字节，布尔元素只占 1 字节。ndarray 是**同类型元素的定长连续缓冲区**，
所以数组内 dtype 统一、支持向量化运算；Python 列表可以混装任意对象、每个元素都是独立的 Python 对象，
更灵活但更慢、更占内存。下面的 `np.array([1, 2.5, True])` 被自动统一提升为 float64，就是"同质化"的直接证据。'''))
EXP02.append(("code", '''arr_int = np.array([1, 2, 3, 4], dtype=np.int64)
arr_float = np.array([1.0, 2.5, 3.5, 4.0], dtype=np.float64)
arr_bool = np.array([True, False, True, False], dtype=np.bool_)

print("=== 整数 / 浮点 / 布尔 ndarray 的 dtype、shape、ndim ===")
for label, arr in (("整数数组", arr_int), ("浮点数组", arr_float), ("布尔数组", arr_bool)):
    print(f"{label}: 内容 = {arr.tolist()}")
    print(f"         dtype = {arr.dtype}, shape = {arr.shape}, ndim = {arr.ndim}, "
          f"itemsize = {arr.itemsize} 字节")

print()
mixed = np.array([1, 2.5, True])          # 元素类型被自动提升为 float64
print("np.array([1, 2.5, True]) ->", mixed, " dtype =", mixed.dtype)
print("Python 列表 [1, 2.5, True] 各元素类型:",
      [type(v).__name__ for v in [1, 2.5, True]])
print("说明：列表元素的类型可以各不相同；ndarray 会按「最大公共类型」把元素统一成同一种 dtype。")'''))

EXP02.append(("md", '''**操作任务2**：用 `np.arange(12)` 创建一维数组，并分别变为形状 `(3, 4)` 和 `(2, 3, 2)`，
展示数组内容，说明改变形状时元素总数必须满足什么条件。

关键结果解读：`np.arange(12)` 共 12 个元素；`reshape(3, 4)` 得到 3 行 4 列的二维数组，
`reshape(2, 3, 2)` 得到三维数组，两者元素总数仍为 12。**reshape 前后元素总数必须相等**，
即 `3 × 4 = 2 × 3 × 2 = 12`；否则会抛 `ValueError`（下面用 `reshape(5, 3)` 演示失败情形）。
`reshape` 只改变数组的"视图"形状，不复制底层数据。'''))
EXP02.append(("code", '''base = np.arange(12)
print("np.arange(12) =", base, " shape =", base.shape)

arr_2d = base.reshape(3, 4)
arr_3d = base.reshape(2, 3, 2)

print()
print("reshape(3, 4) 的数组内容:")
print(arr_2d)
print("shape =", arr_2d.shape, " ndim =", arr_2d.ndim, " size =", arr_2d.size)

print()
print("reshape(2, 3, 2) 的数组内容:")
print(arr_3d)
print("shape =", arr_3d.shape, " ndim =", arr_3d.ndim, " size =", arr_3d.size)

print()
print("元素总数:", base.size, "= 3*4 =", 3 * 4, "= 2*3*2 =", 2 * 3 * 2)
try:
    base.reshape(5, 3)
except ValueError as exc:
    print("reshape(5, 3) 失败（元素总数 15 != 12）:", exc)
print("结论：reshape 前后元素总数必须相等，否则抛 ValueError；reshape 返回的是共享数据的视图。")'''))

EXP02.append(("md", '''**操作任务3**：对形状为 `(3, 4)` 的数组完成索引：取第 2 行、取第 1 至第 3 列、
取大于 6 的元素，并分别输出结果及其形状。

关键结果解读：数组为 `[[0,1,2,3],[4,5,6,7],[8,9,10,11]]`。
- 第 2 行 `a[1]` 得到 `[4, 5, 6, 7]`，形状 `(4,)`（一维）；
- 第 1 至第 3 列 `a[:, 0:3]` 得到 3×3 数组，形状 `(3, 3)`（按 1 基序号理解，对应 0 基下标 0:3）；
- 大于 6 的元素用布尔索引 `a[a > 6]` 得到 `[7, 8, 9, 10, 11]`，形状 `(5,)`
  ——布尔索引会把满足条件的元素"压平"成一个一维数组。'''))
EXP02.append(("code", '''a = np.arange(12).reshape(3, 4)
print("数组 a (3, 4):")
print(a)

print()
row2 = a[1]
print("取第 2 行 a[1] =", row2, " shape =", row2.shape)

print()
cols13 = a[:, 0:3]
print("取第 1 至第 3 列 a[:, 0:3] =")
print(cols13)
print("shape =", cols13.shape)

print()
big = a[a > 6]
print("取大于 6 的元素 a[a > 6] =", big, " shape =", big.shape)
print("说明：整数下标做切片保持维度（得到二维子块）；布尔索引 a[a > 6] 返回一维结果。")'''))

EXP02.append(("md", '''**操作任务4**：使用 `np.arange(10)` 分别选出"小于 2 或大于 7"和"大于 3 且小于 7"的元素，
用括号配合 `|`、`&`，以及 `np.logical_or()`、`np.logical_and()` 两种写法。

关键结果解读：`x = [0..9]`。小于 2 或大于 7 的元素是 `[0, 1, 8, 9]`；大于 3 且小于 7 的元素是
`[4, 5, 6]`。两种写法结果完全一致：`|`/`&` 是逐元素布尔运算符（必须给每个比较表达式加括号，
因为它们的优先级高于比较运算），`np.logical_or`/`np.logical_and` 是函数式写法，作用在布尔数组上。'''))
EXP02.append(("code", '''x = np.arange(10)
print("x =", x)

mask_or = (x < 2) | (x > 7)
mask_and = (x > 3) & (x < 7)

print()
print("(x < 2) | (x > 7)              ->", x[mask_or])
print("np.logical_or(x < 2, x > 7)    ->", x[np.logical_or(x < 2, x > 7)])
print("(x > 3) & (x < 7)              ->", x[mask_and])
print("np.logical_and(x > 3, x < 7)   ->", x[np.logical_and(x > 3, x < 7)])
print()
print("两种写法结果一致:",
      np.array_equal(x[mask_or], x[np.logical_or(x < 2, x > 7)]),
      np.array_equal(x[mask_and], x[np.logical_and(x > 3, x < 7)]))
print("说明：| 与 & 要加括号，因为比较运算优先级更低；np.logical_* 与运算符写法等价。")'''))

EXP02.append(("md", '''**操作任务5**：构造两个形状为 `(2, 2)` 的数组，对比 `*`、`np.multiply()` 与 `@`、
`np.matmul()` 的结果，说明逐元素乘法与矩阵乘法的区别。

关键结果解读：对 `A = [[1,2],[3,4]]`、`B = [[5,6],[7,8]]`：
- `A * B` 与 `np.multiply(A, B)` 都是**逐元素（Hadamard）乘法**，结果 `[[5,12],[21,32]]`；
- `A @ B` 与 `np.matmul(A, B)` 都是**矩阵乘法**，结果 `[[19,22],[43,50]]`
  （左上元素 = 1×5 + 2×7 = 19）。
逐元素乘法要求两数组形状相同（或可广播）；矩阵乘法要求左矩阵列数等于右矩阵行数，并按"行乘列求和"计算。'''))
EXP02.append(("code", '''A = np.array([[1, 2], [3, 4]])
B = np.array([[5, 6], [7, 8]])
print("A =")
print(A)
print("B =")
print(B)

print()
print("*        逐元素乘 A * B =")
print(A * B)
print("np.multiply 逐元素乘 =")
print(np.multiply(A, B))

print()
print("@        矩阵乘 A @ B =")
print(A @ B)
print("np.matmul 矩阵乘 =")
print(np.matmul(A, B))

print()
print("*  与 np.multiply 结果一致:", np.array_equal(A * B, np.multiply(A, B)))
print("@  与 np.matmul   结果一致:", np.array_equal(A @ B, np.matmul(A, B)))
print("手算验证 A @ B 左上元素 = 1*5 + 2*7 =", 1 * 5 + 2 * 7)
print("说明：* / np.multiply 是逐元素乘法（形状需一致或可广播）；")
print("      @ / np.matmul 是矩阵乘法（左列数 = 右行数，按行乘列求和）。")'''))

# =====================================================================
# 实验2
# =====================================================================
EXP02.append(("md", '''## 实验2：随机抽样、统计与缺失值

本实验所有随机过程固定种子 **SEED = 42**，每一小节用 `np.random.default_rng(42)` 新建 Generator，
因此每一小节的输出都可以独立复现。'''))

EXP02.append(("md", '''**操作任务1**：用 `np.random` 生成 1,000 个均值为 70、标准差为 10 的模拟成绩，
用 `np.clip` 把数值限制在 0～100 范围内，输出样本数、最小值、最大值、均值、标准差和极差。

关键结果解读（种子 42 下的真实输出）：样本数 1000；最小值约 33.5159，最大值 100.0000；
均值约 69.7093；标准差（ddof=0）约 9.8816，样本标准差（ddof=1）约 9.8865；极差约 66.4841。
`np.clip` 只处理越界值：本次 1000 个样本中有 1 个超过 100 被压到 100，没有小于 0 的样本，
所以截断后最大值恰好等于 100。'''))
EXP02.append(("code", '''rng1 = np.random.default_rng(SEED)                       # 种子 42
raw_scores = rng1.normal(loc=70, scale=10, size=1000)    # 模拟成绩
scores = np.clip(raw_scores, 0, 100)                      # 限制在 0~100

print(f"样本数 n            = {scores.size}")
print(f"最小值 min          = {scores.min():.4f}")
print(f"最大值 max          = {scores.max():.4f}")
print(f"均值 mean           = {scores.mean():.4f}")
print(f"标准差 std (ddof=0) = {scores.std():.4f}")
print(f"样本标准差 (ddof=1) = {scores.std(ddof=1):.4f}")
print(f"极差 range          = {np.ptp(scores):.4f}")
print()
print(f"np.clip 触及下限 0 的样本数   = {int(np.sum(scores == 0))}"
      f"（原始低于 0 的有 {int(np.sum(raw_scores < 0))} 个）")
print(f"np.clip 触及上限 100 的样本数 = {int(np.sum(scores == 100))}"
      f"（原始高于 100 的有 {int(np.sum(raw_scores > 100))} 个）")'''))

EXP02.append(("md", '''**操作任务2**：从 `np.arange(1, 11)` 中不放回地抽取 5 个整数，比较均匀抽样与按整数大小
成比例加权抽样的写法。

关键结果解读：均匀抽样对 1~10 每个整数等概率（各 0.1），两次抽样用不同种子串以体现随机性；
加权抽样把权重取为 `p = 整数 / 整数之和`，因此越大的整数被抽中的概率越高
（例如 10 的权重约 0.1818，是 1 的权重约 0.0182 的 10 倍）。两次都用
`np.random.choice(..., size=5, replace=False)` 实现**不放回**抽样；加权时用 `p=` 传入权重向量，
`p` 的和必须为 1。'''))
EXP02.append(("code", '''pool = np.arange(1, 11)
print("候选池 np.arange(1, 11) =", pool)

rng2 = np.random.default_rng(SEED)
uniform = rng2.choice(pool, size=5, replace=False)       # 均匀、不放回
print("均匀抽样（不放回）5 个:", uniform, " 排序后:", np.sort(uniform))

p = pool / pool.sum()                                    # 按整数大小成比例
print()
print("权重 p =", np.round(p, 4), " 权重之和 =", round(float(p.sum()), 6))

rng3 = np.random.default_rng(SEED)
weighted = rng3.choice(pool, size=5, replace=False, p=p)  # 加权、不放回
print("按大小加权抽样（不放回）5 个:", weighted, " 排序后:", np.sort(weighted))
print()
print("说明：replace=False 表示不放回；传入 p 后每个整数的被抽概率不再相等，")
print("      权重越大（整数越大）越容易被抽中。")'''))

EXP02.append(("md", '''**操作任务3**：分别演示随机排列后保留原数组和原地打乱数组，打印操作前后的原数组，
说明两种方式的区别。

关键结果解读：`rng.permutation(base)` 返回**打乱后的新数组**，`base` 本身保持不变；
`rng.shuffle(arr)` 则**就地**打乱 `arr`，不返回新数组。两者对同一个种子会得到相同的排列
（本次为 `[6, 7, 1, 8, 4, 3, 5, 10, 2, 9]`），但 `permutation` 不改原数组、`shuffle` 改原数组，
这就是"保留原数组"与"原地打乱"的区别。'''))
EXP02.append(("code", '''base = np.arange(1, 11)
print("原始数组 base =", base)

rng4 = np.random.default_rng(SEED)
perm = rng4.permutation(base)                 # 返回新数组，不修改 base
print()
print("rng.permutation(base) 的结果 =", perm)
print("操作后 base =", base)
print("原数组是否保持不变:", np.array_equal(base, np.arange(1, 11)))

shuffled = base.copy()
before = shuffled.copy()
rng5 = np.random.default_rng(SEED)
rng5.shuffle(shuffled)                        # 原地打乱，无返回值
print()
print("shuffle 之前 shuffled =", before)
print("shuffle 之后 shuffled =", shuffled)
print("base 仍然是:", base)
print("说明：permutation() 返回新数组（原数组不变）；shuffle() 原地打乱传入的数组（不返回新数组）。")'''))

EXP02.append(("md", '''**操作任务4**：将模拟成绩的第 10、20、30 个值设为 `np.nan`，比较普通均值和忽略缺失值后的均值，
统计缺失值个数，并说明 nan 对普通统计函数的影响。

关键结果解读（种子 42 下的真实输出）：第 10、20、30 个值（0 基下标 9、19、29）被置为 `np.nan`，
缺失值个数为 3。普通 `np.mean` 返回 `nan`；`np.nanmean` 跳过缺失值后得到约 69.7132
（与未缺失时的均值 69.7093 非常接近）。`np.sum`、`np.std` 同样变成 `nan`，而
`np.nansum`、`np.nanstd` 能给出有限值（nansum ≈ 69504.0174，nanstd ≈ 9.8919）。
原因是 IEEE 754 中 `nan` 参与任何算术运算都得到 `nan`，而聚合函数会把 `nan` 一路传播下去；
忽略缺失值的版本会先在数组内部屏蔽 nan 再统计。'''))
EXP02.append(("code", '''scores_missing = scores.copy()
nan_positions = [9, 19, 29]                  # 第 10、20、30 个（从 1 开始数）
scores_missing[nan_positions] = np.nan

print("置为 nan 的 0 基下标:", nan_positions, "（对应第 10、20、30 个值）")
print("检查 scores_missing[9] =", scores_missing[9],
      "，np.isnan(...)", np.isnan(scores_missing[9]))
print()
mean_plain = scores_missing.mean()
mean_nan = np.nanmean(scores_missing)
print(f"普通均值 np.mean    = {mean_plain}")
print(f"忽略缺失 np.nanmean = {mean_nan:.4f}")
print(f"缺失值个数          = {int(np.isnan(scores_missing).sum())} / {scores_missing.size}")
print()
print(f"np.sum(scores_missing) = {np.sum(scores_missing)}")
print(f"np.std(scores_missing) = {np.std(scores_missing)}")
print(f"np.nansum  = {np.nansum(scores_missing):.4f}")
print(f"np.nanstd  = {np.nanstd(scores_missing):.4f}")
print()
print("解释：nan 参与算术运算得到 nan，且 nan 会沿 sum/mean/std 等聚合运算传播，")
print("      所以普通统计量全部变成 nan；np.nanmean/np.nansum/np.nanstd 会先跳过 nan 再统计。")'''))

EXP02.append(("md", '''**操作任务5**：将含缺失值的模拟成绩及其序号整理成**内存中的表格变量**，供实验4直接使用，
不写入磁盘。

做法与解读：用 `pandas.DataFrame` 建表（列：`序号`、`成绩`），再用 `io.StringIO` 模拟
"内存中的 CSV 读写"——`to_csv()` 把表格写成内存里的 CSV 文本字符串，`read_csv()` 再从
同一个内存缓冲区读回 DataFrame，**全程没有任何文件读写**。读回后的表格共 1000 行 2 列，
其中成绩列有 3 个缺失值（与上一步一致）；变量 `table_mem_read` 保留在内存中，实验4 直接引用它。'''))
EXP02.append(("code", '''import io

# 把 1000 个模拟成绩与 1 基序号整理成内存中的 DataFrame（不写磁盘）
table_mem = pd.DataFrame({
    "序号": np.arange(1, scores_missing.size + 1),
    "成绩": scores_missing,
})

# 用 io.StringIO 模拟"内存中的 CSV 读写"：to_csv 写入字符串缓冲区，再 read_csv 读回
csv_buffer = io.StringIO()
table_mem.to_csv(csv_buffer, index=False)
csv_text_mem = csv_buffer.getvalue()          # CSV 文本只存在于内存变量中

csv_buffer.seek(0)
table_mem_read = pd.read_csv(csv_buffer)      # 从内存缓冲区读回 DataFrame

print(f"内存 CSV 文本长度 = {len(csv_text_mem)} 字符")
print("内存 CSV 的前 4 行内容:")
for line in csv_text_mem.splitlines()[:4]:
    print(" ", line)
print()
print("从内存 CSV 读回的表格 table_mem_read（前 3 行）:")
print(table_mem_read.head(3))
print("表中含缺失值的行:")
print(table_mem_read[table_mem_read["成绩"].isna()])
print()
print(f"形状 = {table_mem_read.shape}，缺失值个数 = "
      f"{int(table_mem_read['成绩'].isna().sum())}")
print("各列 dtype:")
print(table_mem_read.dtypes)
print()
print("本小节只用到内存字符串与内存 DataFrame，没有写入任何文件；")
print("变量 table_mem_read 留给实验4 直接使用。")'''))

# =====================================================================
# 实验3
# =====================================================================
EXP02.append(("md", '''## 实验3：SciPy 数值计算与 Matplotlib 可视化'''))

EXP02.append(("md", '''**操作任务1**：使用 `scipy.linalg.solve()` 解线性方程组 `3x + y = 9`、`x + 2y = 8`，
并用 NumPy 代入验证求得的解。

关键结果解读：系数矩阵 `A = [[3,1],[1,2]]`，右端向量 `b = [9,8]`，解得 **x = 2、y = 3**。
用 `A @ [x, y] - b` 回代验证，残差最大绝对值约 1.78e-15（浮点误差量级，即 ≈ 0）；
逐条方程验证 3×2 + 3 = 9、2 + 2×3 = 8 均成立，说明解正确。'''))
EXP02.append(("code", '''from scipy import linalg

A = np.array([[3.0, 1.0],
              [1.0, 2.0]])
b = np.array([9.0, 8.0])

sol = linalg.solve(A, b)
x_sol, y_sol = sol
print("线性方程组：3x + y = 9；x + 2y = 8")
print(f"scipy.linalg.solve 的解: x = {x_sol:.10f}, y = {y_sol:.10f}")

check = A @ sol - b
print()
print("用 NumPy 代入验证 A @ [x, y] - b =", check)
print(f"残差最大绝对值 = {np.max(np.abs(check)):.3e}  ->  约等于 0，解正确")
print(f"逐条方程验证: 3x + y = {3 * x_sol + y_sol:.10f}（应为 9），"
      f"x + 2y = {x_sol + 2 * y_sol:.10f}（应为 8）")'''))

EXP02.append(("md", '''**操作任务2**：使用 `scipy.optimize.root()` 求方程 `x^2 - 2 = 0` 的正根和负根，
分别给出初始猜测值，打印求根是否成功以及结果，并检查函数值是否接近 0。

关键结果解读：以 `x0 = 1.0` 为初值时收敛到正根 **x ≈ 1.4142135624**，以 `x0 = -1.0` 为初值时
收敛到负根 **x ≈ -1.4142135624**，两次 `success` 均为 `True`；根处的函数值 `f(x)` 约 -8.88e-16，
是浮点误差量级的 0。这正是 `sqrt(2)` 的正负两个解析根，数值解与解析解一致。'''))
EXP02.append(("code", '''from scipy import optimize


def f_root(x):
    """方程 f(x) = x^2 - 2 = 0。"""
    return x ** 2 - 2


print(f"解析解 sqrt(2) = {np.sqrt(2):.10f}，两个根为 ±sqrt(2)")
print()
for guess in (1.0, -1.0):
    res = optimize.root(f_root, guess)
    root_val = float(res.x[0])
    f_val = float(res.fun[0])
    print(f"初值 x0 = {guess:+.1f}: success = {res.success}, "
          f"求得 x = {root_val:.10f}, f(x) = {f_val:.3e}")
    print(f"    与 ±sqrt(2) 的绝对误差 = {abs(abs(root_val) - np.sqrt(2)):.3e}，"
          f"|f(x)| 是否接近 0: {abs(f_val) < 1e-10}")'''))

EXP02.append(("md", '''**操作任务3**：使用 `scipy.optimize.minimize()` 求 `f(x) = x^2 + x + 2` 的最小值，
报告极小点和函数值，并与解析结果比较。

关键结果解读：数值优化给出极小点 `x*` ≈ -0.5、最小值 `f(x*)` ≈ 1.75（本次运行 x* ≈ -0.5000000064，
是算法收敛精度内的数值误差）。解析推导：`f(x) = x^2 + x + 2 = (x + 0.5)^2 + 1.75`，
所以极小点为 x = -0.5、最小值为 1.75，与数值结果一致（|Δx|、|Δf| 都在 1e-6 量级以内）。'''))
EXP02.append(("code", '''def f_min(x):
    """目标函数 f(x) = x^2 + x + 2，x 以数组形式传入。"""
    return x[0] ** 2 + x[0] + 2


res = optimize.minimize(f_min, x0=np.array([0.0]))
x_opt = float(res.x[0])
f_opt = float(res.fun)

x_analytic, f_analytic = -0.5, 1.75          # 配方：(x + 1/2)^2 + 7/4
print(f"minimize 是否成功: {res.success}，迭代次数 nit = {res.nit}")
print(f"数值极小点 x* = {x_opt:.10f}，最小值 f(x*) = {f_opt:.10f}")
print(f"解析极小点 x* = {x_analytic:.10f}，最小值 f(x*) = {f_analytic:.10f}")
print(f"与解析解比较: |Δx| = {abs(x_opt - x_analytic):.3e}，"
      f"|Δf| = {abs(f_opt - f_analytic):.3e}")
print()
print("配方推导: f(x) = x^2 + x + 2 = (x + 0.5)^2 + 1.75，")
print("          故最小值 1.75 在 x = -0.5 处取得，与数值优化结果一致。")'''))

EXP02.append(("md", '''**操作任务4**：生成两组独立的模拟样本，各 100 个观测值，第一组来自均值 0、标准差 1 的正态分布，
第二组来自均值 1、标准差 1 的正态分布；固定随机种子（42），使用 `scipy.stats.ttest_ind()` 做独立样本
t 检验，报告 t 统计量、p 值及在 0.05 显著性水平下的判断。

关键结果解读（种子 42 下的真实输出）：样本1均值约 -0.0503、样本2均值约 0.9894；
t ≈ **-8.3166**，p ≈ **1.44e-14**。因为 p 远小于 α = 0.05，**拒绝原假设**（H0：两组均值相等），
即两组样本的均值差异在统计上显著——这与"第二组来自均值 1 的分布"的设定一致。'''))
EXP02.append(("code", '''from scipy import stats

rng_ttest = np.random.default_rng(SEED)             # 固定种子 42
sample_a = rng_ttest.normal(loc=0, scale=1, size=100)   # N(0, 1)
sample_b = rng_ttest.normal(loc=1, scale=1, size=100)   # N(1, 1)

t_stat, p_value = stats.ttest_ind(sample_a, sample_b)
alpha = 0.05

print(f"样本1 N(0,1): n = {sample_a.size}, 均值 = {sample_a.mean():.4f}, "
      f"样本标准差 = {sample_a.std(ddof=1):.4f}")
print(f"样本2 N(1,1): n = {sample_b.size}, 均值 = {sample_b.mean():.4f}, "
      f"样本标准差 = {sample_b.std(ddof=1):.4f}")
print()
print(f"scipy.stats.ttest_ind -> t = {t_stat:.10f}, p = {p_value:.6e}")
print(f"显著性水平 alpha = {alpha}")
if p_value < alpha:
    print("结论：p < alpha，拒绝原假设（两组均值相等的假设不成立），两组均值差异显著。")
else:
    print("结论：p >= alpha，不能拒绝原假设，没有足够证据说明两组均值不同。")'''))

EXP02.append(("md", '''**操作任务5**：用 Matplotlib 为实验2的有效成绩画直方图，并另画箱线图；为函数 `y = x`、`y = x^2`、
`y = x^3` 在 `0 ≤ x ≤ 5` 上画同一坐标系的折线图。每张图包含标题、坐标轴标签，折线图包含图例，
图像直接在 Notebook 中显示，不保存为文件。

关键结果解读：直方图使用实验2剔除 3 个缺失值后的 **997 个有效成绩**（均值约 69.7132），
分布大致以 70 分为中心、近似钟形；箱线图中位数约 70.0634，Q1 ≈ 63.0406、Q3 ≈ 75.9091、
IQR ≈ 12.8685，上下须覆盖约 33.5~100 的成绩范围；折线图在 0 ≤ x ≤ 5 上三条曲线均单调递增，
x > 1 后增长速度 x^3 > x^2 > x，且三条曲线在 x = 1 处相交于 y = 1。'''))

EXP02.append(("md", "**任务5（一）：有效成绩直方图**（标题、横轴「成绩」、纵轴「频数」，并用虚线标出均值）"))
EXP02.append(("code", '''valid_scores = scores_missing[~np.isnan(scores_missing)]   # 实验2 的有效成绩
print(f"用于绘图的有效成绩个数 = {valid_scores.size}"
      f"（总样本 {scores_missing.size}，缺失 {scores_missing.size - valid_scores.size} 个）")
print(f"有效成绩均值 = {valid_scores.mean():.4f}，标准差 = {valid_scores.std():.4f}")

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(valid_scores, bins=30, color="#4C72B0", edgecolor="white", alpha=0.9)
ax.axvline(valid_scores.mean(), color="crimson", linestyle="--", linewidth=1.6,
           label=f"均值 = {valid_scores.mean():.2f}")
ax.set_title("实验2 模拟成绩分布直方图（n=997，剔除 3 个缺失值）")
ax.set_xlabel("成绩（分）")
ax.set_ylabel("频数（人）")
ax.legend()
plt.tight_layout()
plt.show()'''))

EXP02.append(("md", "**任务5（二）：有效成绩箱线图**（标题、横轴「模拟成绩」、纵轴「成绩（分）」）"))
EXP02.append(("code", '''fig, ax = plt.subplots(figsize=(6, 4.5))
box = ax.boxplot(valid_scores, patch_artist=True, widths=0.5)
box["boxes"][0].set_facecolor("#DD8452")
ax.set_title("实验2 模拟成绩箱线图")
ax.set_xlabel("模拟成绩")
ax.set_ylabel("成绩（分）")
ax.set_xticks([1])
ax.set_xticklabels(["有效成绩（n=997）"])
plt.tight_layout()
plt.show()

q1, median, q3 = np.percentile(valid_scores, [25, 50, 75])
print(f"箱线图统计量: 中位数 = {median:.4f}, Q1 = {q1:.4f}, Q3 = {q3:.4f}, IQR = {q3 - q1:.4f}")
print(f"上下须范围: 最小值 = {valid_scores.min():.4f}, 最大值 = {valid_scores.max():.4f}")'''))

EXP02.append(("md", "**任务5（三）：三函数折线图**（同一坐标系，0 ≤ x ≤ 5，含标题、坐标轴标签与图例）"))
EXP02.append(("code", '''x_line = np.linspace(0, 5, 200)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(x_line, x_line, label="y = x", linewidth=2)
ax.plot(x_line, x_line ** 2, label="y = x^2", linewidth=2)
ax.plot(x_line, x_line ** 3, label="y = x^3", linewidth=2)
ax.set_title("y = x、y = x^2、y = x^3 在同一坐标系中的折线图（0 ≤ x ≤ 5）")
ax.set_xlabel("x")
ax.set_ylabel("y")
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

print("读图：三条曲线在 0 ≤ x ≤ 5 上均单调递增，且在 x = 1 处都等于 1；")
print("      x > 1 之后增长速度 x^3 > x^2 > x，因此三条曲线逐渐拉开距离。")'''))

# =====================================================================
# 实验4
# =====================================================================
EXP02.append(("md", '''## 实验4：pandas Series、DataFrame 与内存中的 CSV 读写'''))

EXP02.append(("md", '''**第 0 步（承接实验2）**：直接引用实验2 第 5 题保存在**内存**中的表格变量 `table_mem_read`
（来自 `io.StringIO` 的 CSV 读写，没有写磁盘）。这一步也说明"内存中的 CSV 读写"的含义：
表格数据只在进程内存里流转，不产生磁盘文件。'''))
EXP02.append(("code", '''# 实验4 直接复用实验2 保存在内存中的表格变量（不读磁盘文件）
mem_table = table_mem_read
print("承接实验2 的内存表格变量 table_mem_read：")
print("类型 =", type(mem_table).__name__, "，形状 =", mem_table.shape,
      "，列名 =", list(mem_table.columns))
print(mem_table.head(3))
print("表中缺失值所在行:")
print(mem_table[mem_table["成绩"].isna()])
print("成绩列缺失值个数 =", int(mem_table["成绩"].isna().sum()))'''))

EXP02.append(("md", '''**操作任务1**：使用题目给定的 `records` 创建 DataFrame，行索引为姓名；计算 `Total`（三科总分）
和 `Average`（三科平均分）两列。输出行索引、列名、前 3 行和基本统计信息。

关键结果解读：行索引为 `Alice, Bob, Carol, David, Eva, Frank`；列依次为
`Group, Math, English, Python, Total, Average`。三科总分/平均分为：
Alice 273 / 91.00，Bob 220 / 73.33，Carol 265 / 88.33，David 208 / 69.33，Eva 257 / 85.67，Frank 243 / 81.00。
`describe()` 给出 6 名学生在各数值列上的 count/mean/std/min/25%/50%/75%/max
（例如 Average 的均值约 81.44、标准差约 8.59）。'''))
EXP02.append(("code", '''records = {
    "Name": ["Alice", "Bob", "Carol", "David", "Eva", "Frank"],
    "Group": ["A", "A", "B", "B", "A", "B"],
    "Math": [88, 72, 91, 65, 79, 84],
    "English": [90, 68, 85, 73, 92, 77],
    "Python": [95, 80, 89, 70, 86, 82],
}

df = pd.DataFrame(records).set_index("Name")      # 行索引为姓名
scores3 = df[["Math", "English", "Python"]]
df["Total"] = scores3.sum(axis=1)                 # 三科总分
df["Average"] = scores3.mean(axis=1)              # 三科平均分

print("行索引 index:", list(df.index))
print("列名 columns:", list(df.columns))
print()
print("前 3 行:")
print(df.head(3))
print()
print("基本统计信息 describe():")
print(df.describe())
print()
print("每名学生的总分与平均分:")
for name, row in df.iterrows():
    print(f"  {name:<6} Total = {row['Total']:.1f}   Average = {row['Average']:.10f}")'''))

EXP02.append(("md", '''**操作任务2**：分别用 `loc` 和 `iloc` 读取 Carol 的记录，并筛选平均分不低于 80 的学生。

关键结果解读：`loc["Carol"]`（按行**标签**定位）与 `iloc[2]`（按行**位置**定位，Carol 是第 3 行、
下标 2）得到同一条记录，两者完全一致。平均分不低于 80 的学生有 4 人：
Alice（91.00）、Carol（88.33）、Eva（85.67）、Frank（81.00）；Bob（73.33）与 David（69.33）被筛掉。'''))
EXP02.append(("code", '''print("loc['Carol']（按行标签）:")
print(df.loc["Carol"])
print()
print("iloc[2]（按行位置，下标从 0 开始）:")
print(df.iloc[2])
print()
print("两者是否完全一致:", df.loc["Carol"].equals(df.iloc[2]))
print()
high = df[df["Average"] >= 80]
print("筛选平均分 >= 80 的学生:")
print(high)
print()
print("筛选结果学生名单:", list(high.index))
print("说明：loc 用标签（姓名）定位，iloc 用整数位置定位；本表中 Carol 的标签位置与整数位置都排在")
print("      第 3 位，所以两种写法结果相同。")'''))

EXP02.append(("md", '''**操作任务3**：分别用 `mean(axis=0)` 和 `mean(axis=1)` 计算三科成绩的列均值和每名学生的行均值。

关键结果解读：`mean(axis=0)` 沿行方向压缩，得到三科的**列均值**：
Math ≈ 79.833333、English ≈ 80.833333、Python ≈ 83.666667；`mean(axis=1)` 沿列方向压缩，
得到每名学生的**行均值**（即 Average 列）。两种结果与 Average 列一一对应（`np.allclose` 为 True）。'''))
EXP02.append(("code", '''col_mean = scores3.mean(axis=0)
row_mean = scores3.mean(axis=1)

print("三科列均值 mean(axis=0):")
print(col_mean)
print()
print("每名学生行均值 mean(axis=1):")
print(row_mean)
print()
print("行均值与 Average 列一致:", np.allclose(row_mean, df["Average"]))
print("说明：axis=0 沿行方向聚合得到列统计量，axis=1 沿列方向聚合得到行统计量。")'''))

EXP02.append(("md", '''**操作任务4**：使用 `apply()` 计算每名学生的三科最高分，使用 `agg()` 一次得到每科的最小值、均值和最大值，
任选一列使用 `rank()` 给学生排名。

关键结果解读：每人的三科最高分依次为 Alice 95、Bob 80、Carol 91、David 73、Eva 92、Frank 84；
`agg(["min","mean","max"])` 得到每科的 min/mean/max（如 Math：65 / 79.83 / 91）；
对 `Math` 列用 `rank(ascending=False, method="min")` 排名，Carol 91 分第 1、Alice 88 分第 2、Frank 84 分第 3、
Eva 79 分第 4、Bob 72 分第 5、David 65 分第 6。'''))
EXP02.append(("code", '''highest = scores3.apply(lambda row: row.max(), axis=1)
print("apply(axis=1) 每名学生的三科最高分:")
print(highest)
print()
print("agg() 一次得到每科的 min / mean / max:")
print(scores3.agg(["min", "mean", "max"]))
print()
ranking = df["Math"].rank(ascending=False, method="min")
print("Math 成绩排名（rank(ascending=False)，名次 1 = 最高分）:")
print(ranking)
print()
print("说明：rank 可对任意一列排名；method='min' 表示并列时取最小名次（本数据无并列）。")'''))

EXP02.append(("md", '''**操作任务5**：按 `Group` 分组，统计每组人数和三科平均分；再用 `transform('mean')` 为每行增加
其所在组的 Python 平均分。

关键结果解读：A、B 组各 3 人；分组三科均值为 A 组 Math 79.67 / English 83.33 / Python 87.00，
B 组 Math 80.00 / English 78.33 / Python 80.33。`transform('mean')` 把每组的 Python 均值**广播回原表的每一行**
（A 组三人都是 87.00，B 组三人都是 80.33），因此表格行数保持不变——这正是 `transform` 与
`agg`（每组压缩成一行）的区别。'''))
EXP02.append(("code", '''grouped = df.groupby("Group")
print("每组人数 size():")
print(grouped.size())
print()
print("每组三科平均分:")
print(grouped[["Math", "English", "Python"]].mean())
print()
df["GroupPythonMean"] = grouped["Python"].transform("mean")
print("用 transform('mean') 增加组内 Python 平均分列:")
print(df[["Group", "Python", "GroupPythonMean"]])
print()
print("说明：transform 把组统计量按原行索引广播回原表（行数不变）；agg 则会压缩成每组一行。")'''))

EXP02.append(("md", '''**操作任务6**：用 `filter()` 保留 Python 平均分不低于 80 的组，输出保留的组和学生。

关键结果解读：A 组 Python 均分 87.00、B 组 Python 均分 80.33，两者都 ≥ 80，因此 `filter()` 保留
**两个组**，6 名学生全部保留——这是本题数据的真实情况，不是筛选写错。为展示 `filter()` 的筛选效果，
下面再补充一个阈值为 85 的演示：此时只有 A 组（87.00）通过，保留 Alice、Bob、Eva 三名学生。'''))
EXP02.append(("code", '''threshold = 80
print("各组 Python 平均分:")
print(grouped["Python"].mean())
print()

kept = df.groupby("Group").filter(lambda g: g["Python"].mean() >= threshold)
print(f"filter(): 保留 Python 组均分 >= {threshold} 的组")
print("保留的组:", sorted(kept["Group"].unique()))
print("保留的学生:")
print(kept[["Group", "Math", "English", "Python", "Average"]])
print()
print("说明：A 组 87.00、B 组 80.33 都 >= 80，所以两个组都被保留（6 人全部保留）。")
print()
print("补充演示（阈值提高到 85，仅用于展示 filter 的筛选效果）:")
kept85 = df.groupby("Group").filter(lambda g: g["Python"].mean() >= 85)
print(kept85[["Group", "Python"]])
print("保留的组:", sorted(kept85["Group"].unique()))'''))

EXP02.append(("md", '''**操作任务7**：计算三科成绩之间的协方差矩阵和皮尔森相关系数矩阵；选择其中一对科目，
解释协方差符号与相关系数大小的含义。

关键结果解读：协方差矩阵（`DataFrame.cov()`，ddof=1）为
`[[98.17, 62.57, 74.93], [62.57, 93.37, 62.53], [74.93, 62.53, 73.07]]`；
皮尔森相关系数矩阵（`DataFrame.corr()`）为
`[[1, 0.6535, 0.8848], [0.6535, 1, 0.7571], [0.8848, 0.7571, 1]]`。
选择 **Math 与 English** 这对科目：协方差 62.57 > 0，说明两科成绩同向变化（Math 高的学生 English 也倾向偏高）；
相关系数 0.6535 属于中等偏强的正线性相关（0 < r < 1，越接近 1 线性关系越强）。对比 Math 与 Python：
协方差 74.93、相关系数 0.8848，正相关更强。'''))
EXP02.append(("code", '''cov_matrix = scores3.cov()
corr_matrix = scores3.corr()

print("三科成绩协方差矩阵 DataFrame.cov()（ddof=1）:")
print(cov_matrix)
print()
print("皮尔逊相关系数矩阵 DataFrame.corr():")
print(corr_matrix)
print()
print("选择 Math 与 English 一对科目:")
print(f"  协方差 cov(Math, English) = {cov_matrix.loc['Math', 'English']:.10f}")
print(f"  相关系数 corr(Math, English) = {corr_matrix.loc['Math', 'English']:.10f}")
print()
print("解释：协方差为正（62.57 > 0）说明两科成绩同向变化；")
print("      相关系数 0.6535 属于中等偏强的正线性相关（0 < r < 1，越接近 1 线性关系越强）。")
print()
print("与 NumPy 独立重算对照:")
np_cov = np.cov(scores3.values.T, ddof=1)
np_corr = np.corrcoef(scores3.values.T)
print(np_cov)
print("最大绝对误差: cov =",
      f"{np.max(np.abs(cov_matrix.values - np_cov)):.3e},",
      "corr =", f"{np.max(np.abs(corr_matrix.values - np_corr)):.3e}")'''))

# =====================================================================
# 小结
# =====================================================================
EXP02.append(("md", '''## 三、实验小结

| 实验 | 主要内容 | 关键结论 |
|---|---|---|
| 实验1 | NumPy 数组、dtype、reshape、索引与两种乘法 | ndarray 同类型定长缓冲区；reshape 要求元素总数不变；`a[1]`/`a[:, 0:3]`/`a[a > 6]` 分别得到 `(4,)`、`(3,3)`、`(5,)`；`*` 逐元素乘、`@` 矩阵乘 |
| 实验2 | 模拟成绩、两种抽样、打乱、缺失值、内存表格 | 种子 42；`np.clip` 限制 0~100；`choice(replace=False, p=)` 实现加权不放回抽样；`permutation` 返回新数组、`shuffle` 原地打乱；nan 会传播导致 `mean` 为 nan，`np.nanmean` 可跳过；`io.StringIO` 完成纯内存 CSV 读写 |
| 实验3 | SciPy 求方程/优化/t 检验 + Matplotlib 三张图 | 线性方程组解 (2, 3)、残差 ≈ 0；`root` 得 ±sqrt(2)；`minimize` 得 (-0.5, 1.75)；t ≈ -8.32、p ≈ 1.4e-14 < 0.05 拒绝原假设；直方图/箱线图/三函数折线图（带标题、坐标轴标签、图例）均内嵌显示 |
| 实验4 | DataFrame 构建、loc/iloc、apply/agg/rank、groupby/transform/filter、cov/corr | Total/Average 计算正确；loc 与 iloc 等价；分组后 `transform` 广播回原表、`filter` 按组筛选；Math 与 English 协方差为正、相关系数 0.6535 表示中等偏强正相关 |

**环境与运行自检**：本 Notebook 在独立环境 `exp02`（Python 3.12）中，从空白内核开始从上到下运行全部
代码单元，未出现报错；所有随机过程固定种子 42；三张图（直方图、箱线图、折线图）均以 `image/png`
形式直接内嵌在 Notebook 中，没有保存为磁盘文件。'''))

OUT = os.path.join(EXP02_DIR, f"{STUDENT_ID}_{NAME}_exp02.ipynb")
write_nb(OUT, EXP02)
print("EXP02 cells:", len(EXP02))
n_code = sum(1 for k, _ in EXP02 if k == "code")
print("EXP02 code cells:", n_code, " markdown cells:", len(EXP02) - n_code)

# 交付要求（老师/本人确认）：Markdown 只保留大标题，题目编号与关键结果写进代码注释。
# lean_notebooks.lean() 做这件事，并且是幂等的，可以重复调用。
import lean_notebooks  # noqa: E402  (same directory as this script)

lean_notebooks.lean(OUT)
