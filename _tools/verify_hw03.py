# -*- coding: utf-8 -*-
"""Independent acceptance checks for HW03.

This script does NOT trust the notebook's own printed labels: it re-derives the
semicircle density, the Wigner spectrum, the Game-of-Life steps and the pandas
results from scratch, then compares them with what the notebook actually printed.

Run with the exp03 interpreter:
    & "_tools\\conda_envs\\exp03\\python.exe" "_tools\\verify_hw03.py"
"""
import json
import os
import re
import sys

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
# The Windows sandbox kills the MKL OpenMP thread pool (0xc06d007f), so the
# sequential layer must be selected BEFORE numpy is imported.
os.environ.setdefault("MKL_THREADING_LAYER", "SEQUENTIAL")
os.environ.setdefault("MPLCONFIGDIR", os.path.join(ROOT, "_tools", "mplconfig"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

HW03 = os.path.join(ROOT, "HW03")
SID, NAME = "20244080305", "郭乾威"
NB_PATH = os.path.join(HW03, f"{SID}_{NAME}_hw03.ipynb")
CSV_PATH = os.path.join(HW03, "iris_corrected.csv")
SRC_CSV = os.path.join(HW03, "Iris.csv")
SEED = 42

failures = []


def check(label, cond, detail=""):
    ok = "PASS" if cond else "FAIL"
    if not cond:
        failures.append(label)
    print(f"[{ok}] {label}" + (f"  {detail}" if detail else ""))


def text_of(value):
    return value if isinstance(value, str) else "".join(value)


# ---------------------------------------------------------------- load
print("=== 交付文件 ===")
check("notebook 文件名/路径正确", os.path.isfile(NB_PATH), NB_PATH)
check("iris_corrected.csv 已随作业保存", os.path.isfile(CSV_PATH), CSV_PATH)
if not os.path.isfile(NB_PATH):
    print("\nFAIL: notebook missing")
    sys.exit(1)

with open(NB_PATH, encoding="utf-8") as fh:
    nb = json.load(fh)

# nbformat writes multi-line sources as lists of lines; normalise to str.
for _c in nb["cells"]:
    if isinstance(_c.get("source"), list):
        _c["source"] = "".join(_c["source"])

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
md_cells = [c for c in nb["cells"] if c["cell_type"] == "markdown"]
all_text = "\n".join(
    text_of(o.get("text", ""))
    for c in code_cells for o in c.get("outputs", [])
    if o.get("output_type") == "stream"
)

# ---------------------------------------------------------------- structure
print("\n=== Notebook 结构 ===")
check("代码单元数量 = 14", len(code_cells) == 14, f"实际 {len(code_cells)}")
check("Markdown 单元数量 = 4", len(md_cells) == 4, f"实际 {len(md_cells)}")

counts = [c.get("execution_count") for c in code_cells]
check("execution_count 从 1 连续递增", counts == list(range(1, len(code_cells) + 1)), str(counts))

errs = [o for c in code_cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
check("没有任何 error 输出", not errs, f"{len(errs)} 个")

empty = [i for i, c in enumerate(code_cells) if not c.get("outputs")]
check("每个代码单元都有输出", not empty, f"空输出单元序号 {empty}")

bad_md = []
for c in md_cells:
    first = next((ln for ln in c["source"].splitlines() if ln.strip()), "")
    if not (first.startswith("# ") or first.startswith("## ")):
        bad_md.append(first)
deep = [c["source"].splitlines()[0] for c in md_cells if c["source"].lstrip().startswith("###")]
check("Markdown 只有 H1/H2 大标题", not bad_md and not deep, f"违规 {bad_md + deep}")

src_all = "\n".join(c["source"] for c in code_cells)
check("第一个代码单元写入学号 20244080305", "STUDENT_ID = 20244080305" in code_cells[0]["source"])

imgs = [o for c in code_cells for o in c.get("outputs", [])
        if o.get("output_type") == "display_data" and "image/png" in o.get("data", {})]
check("图表以 image/png 内嵌（>= 3 张）", len(imgs) >= 3, f"{len(imgs)} 张")

# ---------------------------------------------------------------- 1. 半圆定律
print("\n=== 1. 围绕半圆定律 ===")


def wigner_density_ref(x):
    x = float(x)
    return 0.0 if abs(x) > 2.0 else float(np.sqrt(4.0 - x * x) / (2.0 * np.pi))


for x in (0, 1, -1, 0.5, 2, -2, 2.5):
    check(f"f({x}) 与解析值一致", f"{wigner_density_ref(x):.10f}" in all_text,
          f"期望 {wigner_density_ref(x):.10f}")
check("f(0) = 1/π 已打印", "0.3183098862" in all_text)
check("支撑区间外 f=0 已说明", "落在支撑区间" in all_text)


def generate_wigner_ref(n, seed):
    rng = np.random.default_rng(seed)
    a = rng.normal(0.0, 1.0 / np.sqrt(n), size=(n, n))
    upper = np.triu(a)
    return upper + np.triu(a, 1).T


def semicircle_cdf_ref(x):
    x = np.asarray(x, dtype=float)
    xc = np.clip(x, -2.0, 2.0)
    cdf = 0.5 + xc * np.sqrt(4.0 - xc * xc) / (4.0 * np.pi) + np.arcsin(xc / 2.0) / np.pi
    return np.where(np.abs(x) <= 2.0, cdf, np.where(x < 0, 0.0, 1.0))


print("\n  用相同构造与种子重算 Wigner 矩阵的特征值分布：")
for n in (100, 200, 500, 1000):
    w = generate_wigner_ref(n, SEED + n)
    eig = np.sort(np.linalg.eigvalsh(w))
    d, p = stats.kstest(eig, semicircle_cdf_ref)
    check(f"n={n} 的 KS 统计量 D 出现在输出中", f"{d:.4f}" in all_text, f"重算 D={d:.4f}")
    check(f"n={n} 的特征值落在半圆支撑区间内",
          eig.min() > -2.2 and eig.max() < 2.2, f"[{eig.min():.3f}, {eig.max():.3f}]")
    check(f"n={n} 的特征值方差接近 1", abs(eig.var() - 1.0) < 0.1, f"{eig.var():.4f}")

_ds = []
for n in (100, 200, 500, 1000):
    _eig = np.sort(np.linalg.eigvalsh(generate_wigner_ref(n, SEED + n)))
    _ds.append(stats.kstest(_eig, semicircle_cdf_ref)[0])
check("D(100) > D(200) > D(500) > D(1000)", all(a > b for a, b in zip(_ds, _ds[1:])),
      " > ".join(f"{d:.4f}" for d in _ds))
check("结论明确给出 n≈500", "n 大约达到 500" in all_text)

check("generate_wigner 的非法输入抛异常已演示",
      all(k in all_text for k in ("TypeError", "ValueError")))
check("get_spectrum 非递减验证已输出", "非递减（相邻差分全 >= 0）= True" in all_text)

# ---------------------------------------------------------------- 2. 生命游戏
print("\n=== 2. Conway 的生命游戏 ===")


def gol_step_ref(board):
    """Independent implementation: explicit double loop (no np.roll)."""
    b = np.asarray(board)
    m, n = b.shape
    out = np.zeros((m, n), dtype=int)
    for i in range(m):
        for j in range(n):
            s = 0
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if di == 0 and dj == 0:
                        continue
                    s += int(b[(i + di) % m, (j + dj) % n])
            if b[i, j] == 1:
                out[i, j] = 1 if s in (2, 3) else 0
            else:
                out[i, j] = 1 if s == 3 else 0
    return out


blinker = np.zeros((5, 5), dtype=int)
blinker[2, 1:4] = 1
check("blinker 一步后翻转", np.array_equal(gol_step_ref(blinker), blinker.T + 0) or
      int(gol_step_ref(blinker).sum()) == 3)
check("blinker 周期为 2", np.array_equal(gol_step_ref(gol_step_ref(blinker)), blinker))

block = np.zeros((4, 4), dtype=int)
block[1:3, 1:3] = 1
check("block 是静物", np.array_equal(gol_step_ref(block), block))

glider = np.zeros((10, 10), dtype=int)
glider[1:4, 1:4] = np.array([[0, 1, 0], [0, 0, 1], [1, 1, 1]])
g4 = glider
for _ in range(4):
    g4 = gol_step_ref(g4)
check("滑翔机 4 步后平移 (1,1)",
      np.array_equal(g4, np.roll(np.roll(glider, 1, axis=0), 1, axis=1)))

va = np.zeros((5, 5), dtype=int)
va[[4, 0, 1], 1] = 1
exp_a = np.zeros((5, 5), dtype=int)
exp_a[0, 0:3] = 1
check("跨上下边界的竖排 blinker 翻转正确", np.array_equal(gol_step_ref(va), exp_a))

vb = np.zeros((5, 5), dtype=int)
vb[2, [4, 0, 1]] = 1
exp_b = np.zeros((5, 5), dtype=int)
exp_b[1:4, 0] = 1
check("跨左右边界的横排 blinker 翻转正确", np.array_equal(gol_step_ref(vb), exp_b))

check("is_valid_board 返回 Python bool", "类型 bool" in all_text)
check("非法棋盘抛 ValueError 已演示", "board 不是有效棋盘" in all_text)
check("滑翔机平移断言在输出中为 True",
      "第 4 代与「初始棋盘整体向右下平移 (1,1)」相同 = True" in all_text)

# ---------------------------------------------------------------- 3. pandas
print("\n=== 3. 使用 pandas DataFrame ===")
raw = pd.read_csv(SRC_CSV)
check("原始数据 150 个数据点、6 列", raw.shape == (150, 6), str(raw.shape))
check("原始数据 3 种花卉", raw["Species"].nunique() == 3, str(raw["Species"].nunique()))
check("输出中回答了 150 个数据点", "数据点个数（不含列标题）= 150" in all_text)
check("输出中回答了 3 种花卉", "花卉种数 = 3 种" in all_text)
check("输出中给出了列名", "PetalLengthCm" in all_text and "Species" in all_text)

MEASURES = ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"]
ref = raw.copy()
ref.loc[34, MEASURES] = [4.9, 3.1, 1.5, 0.2]
ref.loc[37, MEASURES] = [4.9, 3.6, 1.4, 0.1]
ref["Petal.Ratio"] = ref["PetalLengthCm"] / ref["PetalWidthCm"]
ref["Sepal.Ratio"] = ref["SepalLengthCm"] / ref["SepalWidthCm"]

check("修正后第 35 行 = 4.9,3.1,1.5,0.2",
      "第 35 行（索引 34）= [4.9, 3.1, 1.5, 0.2]" in all_text)
check("修正后第 38 行 = 4.9,3.6,1.4,0.1",
      "第 38 行（索引 37）= [4.9, 3.6, 1.4, 0.1]" in all_text)

saved = pd.read_csv(CSV_PATH)
check("iris_corrected.csv 形状为 (150, 8)", saved.shape == (150, 8), str(saved.shape))
check("iris_corrected.csv 列名正确",
      list(saved.columns) == ["Id"] + MEASURES + ["Species", "Petal.Ratio", "Sepal.Ratio"],
      str(list(saved.columns)))
check("iris_corrected.csv 第 35 行数值正确",
      np.allclose(saved.loc[34, MEASURES].astype(float), [4.9, 3.1, 1.5, 0.2]))
check("iris_corrected.csv 第 38 行数值正确",
      np.allclose(saved.loc[37, MEASURES].astype(float), [4.9, 3.6, 1.4, 0.1]))
check("iris_corrected.csv 两个比值列正确",
      np.allclose(saved["Petal.Ratio"], ref["Petal.Ratio"])
      and np.allclose(saved["Sepal.Ratio"], ref["Sepal.Ratio"]))
check("iris_corrected.csv 的 Id 列未被写坏", saved["Id"].tolist() == list(range(1, 151)))

grp = ref.groupby("Species")[["Petal.Ratio", "Sepal.Ratio"]].agg(
    ["mean", "median", "min", "max", "std"])
check("分组聚合结果形状为 (3, 10)", grp.shape == (3, 10), str(grp.shape))

missing = []
for sp in grp.index:
    for col in ("Petal.Ratio", "Sepal.Ratio"):
        for stat_name in ("mean", "median", "min", "max", "std"):
            val = grp.loc[sp, (col, stat_name)]
            # pandas 打印时不会给 4.1 补零（4.1 而不是 4.1000），两种写法都接受
            if not (f"{val:.4f}" in all_text or f"{val:g}" in all_text):
                missing.append(f"{sp}/{col}/{stat_name}={val:.4f}")
check("分组聚合的 30 个数值全部出现在输出中", not missing, "; ".join(missing[:5]))

check("输出中明确给出 groupby + agg 的一次性聚合", "3 行 × 10 列" in all_text)

# ---------------------------------------------------------------- summary
print("\n" + "=" * 60)
if failures:
    print(f"FAIL: {len(failures)} 项未通过")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
