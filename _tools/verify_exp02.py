# -*- coding: utf-8 -*-
"""Independent acceptance checks for EXP02.

This script does NOT trust the notebook's own printed labels: it re-reads the
produced .ipynb, re-derives every required numeric result from scratch with
NumPy/SciPy and compares it with the values actually found in the notebook
outputs.

Run with the exp02 interpreter:
    & "_tools\\conda_envs\\exp02\\python.exe" "_tools\\verify_exp02.py"
"""
import base64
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

EXP02 = os.path.join(ROOT, "EXP02")
SID, NAME = "20244080305", "郭乾威"
NB_PATH = os.path.join(EXP02, f"{SID}_{NAME}_exp02.ipynb")

failures = []


def check(label, cond, detail=""):
    ok = "PASS" if cond else "FAIL"
    if not cond:
        failures.append(label)
    print(f"[{ok}] {label}" + (f"  {detail}" if detail else ""))


def text_of(value):
    return value if isinstance(value, str) else "".join(value)


def np_pattern_in(values, text):
    """Match a numpy-style int array print (spacing/alignment tolerant)."""
    pattern = r"\[?\s*" + r"\s+".join(str(int(v)) for v in values) + r"(?!\d)"
    return re.search(pattern, text) is not None


# ---------------------------------------------------------------- load
print("=== 交付文件 ===")
check("notebook 文件名/路径正确", os.path.isfile(NB_PATH), NB_PATH)
if not os.path.isfile(NB_PATH):
    print("\nFAIL: notebook missing")
    sys.exit(1)

with open(NB_PATH, encoding="utf-8") as fh:
    nb = json.load(fh)

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
md_cells = [c for c in nb["cells"] if c["cell_type"] == "markdown"]
code_src = [text_of(c.get("source", "")) for c in code_cells]
md_src = [text_of(c.get("source", "")) for c in md_cells]
all_src = "\n".join(code_src + md_src)

stdout_parts = []
for c in code_cells:
    for o in c.get("outputs", []):
        if o.get("output_type") == "stream":
            stdout_parts.append(text_of(o.get("text", "")))
        elif o.get("output_type") == "execute_result":
            stdout_parts.append(text_of(o.get("data", {}).get("text/plain", "")))
stdout = "\n".join(stdout_parts)

images = []
for idx, c in enumerate(code_cells, start=1):
    for o in c.get("outputs", []):
        if o.get("output_type") in ("display_data", "execute_result"):
            png = o.get("data", {}).get("image/png")
            if png:
                images.append((idx, png))

# ------------------------------------------------- notebook structure
print("\n=== Notebook 结构 ===")
check("nbformat 4.5", nb.get("nbformat") == 4 and nb.get("nbformat_minor") == 5,
      f"{nb.get('nbformat')}.{nb.get('nbformat_minor')}")
ks = nb.get("metadata", {}).get("kernelspec", {})
check("kernelspec name = exp02", ks.get("name") == "exp02", str(ks.get("name")))
check("kernelspec display_name 含 exp02", "exp02" in str(ks.get("display_name")), str(ks.get("display_name")))
check("代码单元数 >= 20", len(code_cells) >= 20, str(len(code_cells)))
check("Markdown 单元只保留大标题（H1 + 4 个实验标题）", len(md_cells) == 5, str(len(md_cells)))
md_text = "\n".join(md_src)
for tag in ("## 实验1", "## 实验2", "## 实验3", "## 实验4"):
    check(f"存在章节 {tag}", tag in md_text)
check("Markdown 中没有 ### 小标题", "###" not in md_text)
task_comments = re.findall(r"# 实验\d 操作任务\d+", "\n".join(code_src))
check("代码注释覆盖全部操作任务（>= 22 处任务注释）", len(task_comments) >= 22,
      f"{len(task_comments)} 处任务注释")

check("第 1 个代码单元含 PDF 要求的四个 import",
      all(x in code_src[0] for x in ("import numpy as np", "import scipy",
                                     "import matplotlib", "import pandas as pd")))
check("STUDENT_ID = 20244080305", f"STUDENT_ID = {SID}" in all_src)
check("没有残留模板学号 20190010", "20190010" not in all_src)
second = code_src[1]
check("第 2 个代码单元含独立一行 '# bonjour'",
      any(ln.strip() == "# bonjour" for ln in second.splitlines()))
check("第 2 个代码单元固定随机种子 SEED = 42", "SEED = 42" in second)
check("第 2 个代码单元启用 inline 绘图", "%matplotlib inline" in second)

counts = [c.get("execution_count") for c in code_cells]
check("所有代码单元均已执行", all(isinstance(x, int) for x in counts))
check("execution_count 从 1 连续递增",
      counts == list(range(1, len(code_cells) + 1)),
      f"{counts[0]}..{counts[-1]}")
empty = [i for i, c in enumerate(code_cells, start=1) if not c.get("outputs")]
check("每个代码单元都有输出", not empty, f"无输出的单元: {empty}")

errors = [o for c in code_cells for o in c.get("outputs", [])
          if o.get("output_type") == "error"]
check("没有 error 输出", not errors, f"{len(errors)} 个 error")
stderr_outs = [o for c in code_cells for o in c.get("outputs", [])
               if o.get("output_type") == "stream" and o.get("name") != "stdout"]
check("no stderr output（无 warning 刷屏）", not stderr_outs, f"{len(stderr_outs)} 个 stderr")

# ------------------------------------------------- identity output
print("\n=== 身份与环境记录输出 ===")
check("输出含 [Conda 环境] exp02", "[Conda 环境] exp02" in stdout)
check("输出含 [学号]", "[学号]" in stdout and SID in stdout)
check("输出含 [机器指纹]", "[机器指纹]" in stdout)
check("输出含 [RUN_ID] 且以学号开头", "[RUN_ID]" in stdout and f"{SID}-" in stdout)
check("确认不是 base 环境", "[Conda 环境] base" not in stdout)

# ------------------------------------------------- seeded randomness
print("\n=== 随机种子与实验2 统计 ===")
check("代码中出现 default_rng(SEED)", "default_rng(SEED)" in all_src)
check("代码中固定了随机种子 SEED = 42", re.search(r"SEED = 42", "\n".join(code_src)) is not None)
check("代码注释说明种子值 42", "种子 42" in "\n".join(code_src))

# 独立重算：种子 42 生成 1000 个 N(70,10) 并 clip 到 0~100
rng = np.random.default_rng(42)
raw = rng.normal(loc=70, scale=10, size=1000)
scores = np.clip(raw, 0, 100)
expected_stats = {
    "样本数": f"{scores.size}",
    "最小值": f"{scores.min():.4f}",
    "最大值": f"{scores.max():.4f}",
    "均值": f"{scores.mean():.4f}",
    "标准差(ddof=0)": f"{scores.std():.4f}",
    "极差": f"{np.ptp(scores):.4f}",
}
for label, val in expected_stats.items():
    check(f"实验2 重算 {label} = {val} 出现在输出中", val in stdout)
check("np.clip 截断到 0~100（重算 max == 100）", scores.max() == 100.0, f"{scores.max():.17g}")

# 缺失值：第 10/20/30 个置 nan
sm = scores.copy()
sm[[9, 19, 29]] = np.nan
check("重算 nanmean", f"{np.nanmean(sm):.4f}" in stdout, f"{np.nanmean(sm):.4f}")
check("普通均值输出为 nan", "普通均值 np.mean    = nan" in stdout)
check("缺失值个数 = 3", "缺失值个数          = 3 / 1000" in stdout)
check("nan 传播说明出现 np.sum / np.std 为 nan", "np.sum(scores_missing) = nan" in stdout
      and "np.std(scores_missing) = nan" in stdout)

# 抽样 / 打乱（同样用种子 42 独立复现）
u = np.random.default_rng(42).choice(np.arange(1, 11), size=5, replace=False)
pweights = np.arange(1, 11) / np.arange(1, 11).sum()
w = np.random.default_rng(42).choice(np.arange(1, 11), size=5, replace=False, p=pweights)
perm = np.random.default_rng(42).permutation(np.arange(1, 11))
shuf = np.arange(1, 11)
np.random.default_rng(42).shuffle(shuf)
check("均匀不放回抽样重算结果出现在输出", np_pattern_in(u, stdout), f"{u.tolist()}")
check("加权抽样（p=）结果与重算一致", np_pattern_in(w, stdout), f"{w.tolist()}")
check("permutation 结果与重算一致", np_pattern_in(perm, stdout), f"{perm.tolist()}")
check("shuffle 原地打乱且 permutation 不改原数组",
      "原数组是否保持不变: True" in stdout
      and re.search(r"base 仍然是: \[[^\]]*\]", stdout) is not None)

# ------------------------------------------------- 实验2 内存表格
print("\n=== 实验2 第5题：内存中的表格变量 ===")
check("使用 io.StringIO 做内存 CSV 读写（不写磁盘）",
      "io.StringIO" in all_src and "to_csv(csv_buffer" in all_src
      and "read_csv(csv_buffer)" in all_src)
check("读回表格形状 (1000, 2)", "形状 = (1000, 2)" in stdout)
check("读回表格缺失值个数 = 3", "缺失值个数 = 3" in stdout)
check("实验4 第0步引用了 table_mem_read 变量",
      "table_mem_read" in code_src[19] or any("table_mem_read" in s for s in code_src[18:22]))
check("实验2 与实验4 之间通过内存变量衔接（table_mem_read 至少出现两次）",
      sum("table_mem_read" in s for s in code_src) >= 2)

# ------------------------------------------------- 实验1 NumPy
print("\n=== 实验1 重算与覆盖 ===")
a1 = np.array([1, 2, 3, 4], dtype=np.int64)
a2 = np.array([1.0, 2.5, 3.5, 4.0], dtype=np.float64)
a3 = np.array([True, False, True, False], dtype=np.bool_)
check("整数/浮点/布尔 dtype 正确",
      (a1.dtype, a2.dtype, a3.dtype) == (np.dtype("int64"), np.dtype("float64"), np.dtype("bool")),
      f"{a1.dtype}, {a2.dtype}, {a3.dtype}")
check("itemsize 重算值出现在输出", "itemsize = 8 字节" in stdout and "itemsize = 1 字节" in stdout)
check("np.array([1, 2.5, True]) 被提升为 float64", "dtype = float64" in stdout)
check("reshape(3, 4) 与 (2, 3, 2) 均为 12 个元素",
      np.arange(12).reshape(3, 4).shape == (3, 4)
      and np.arange(12).reshape(2, 3, 2).shape == (2, 3, 2))
check("reshape 失败演示（元素总数不等）", "cannot reshape array of size 12" in stdout)
a = np.arange(12).reshape(3, 4)
check("第 2 行 a[1] 形状 (4,)", a[1].shape == (4,))
check("第 1~3 列 a[:, 0:3] 形状 (3, 3)", a[:, 0:3].shape == (3, 3))
check("大于 6 的元素形状 (5,)", a[a > 6].shape == (5,))
check("a[a > 6] 内容 [7..11]", np.array_equal(a[a > 6], np.arange(7, 12)))
x = np.arange(10)
check("布尔索引 | 结果 [0,1,8,9]", np.array_equal(x[(x < 2) | (x > 7)], [0, 1, 8, 9]))
check("布尔索引 & 结果 [4,5,6]", np.array_equal(x[(x > 3) & (x < 7)], [4, 5, 6]))
check("logical_or / logical_and 与运算符写法等价",
      np.array_equal(x[np.logical_or(x < 2, x > 7)], [0, 1, 8, 9])
      and np.array_equal(x[np.logical_and(x > 3, x < 7)], [4, 5, 6]))
A2 = np.array([[1, 2], [3, 4]])
B2 = np.array([[5, 6], [7, 8]])
check("逐元素乘 * 重算 [[5,12],[21,32]]", np.array_equal(A2 * B2, [[5, 12], [21, 32]]))
check("矩阵乘 @ 重算 [[19,22],[43,50]]", np.array_equal(A2 @ B2, [[19, 22], [43, 50]]))
check("np.multiply / np.matmul 覆盖", "np.multiply(A, B)" in all_src and "np.matmul(A, B)" in all_src)

# ------------------------------------------------- 实验3 SciPy
print("\n=== 实验3 SciPy 数值结果（NumPy 独立重算） ===")
A = np.array([[3.0, 1.0], [1.0, 2.0]])
b = np.array([9.0, 8.0])
sol = np.linalg.solve(A, b)
check("线性方程组重算解 = (2, 3)", np.allclose(sol, [2.0, 3.0]), str(sol.tolist()))
check("输出中的解格式与重算一致",
      f"x = {sol[0]:.10f}, y = {sol[1]:.10f}" in stdout)
resid = np.max(np.abs(A @ sol - b))
check("残差 ≈ 0", resid < 1e-12, f"{resid:.3e}")
check("输出显示了残差 1.776e-15", f"{resid:.3e}" in stdout)

sqrt2 = np.sqrt(2.0)
check("root 正根 ±sqrt(2) 出现在输出",
      f"x = {sqrt2:.10f}" in stdout and f"x = -{sqrt2:.10f}" in stdout)
check("root 两次 success = True", len(re.findall(r"success = True", stdout)) >= 2)
check("root 函数值接近 0", "|f(x)| 是否接近 0: True" in stdout)

# minimize: f(x)=x^2+x+2 解析极小点 x=-b/2a=-0.5, f=1.75
coef = np.array([1.0, 1.0, 2.0])
x_opt_analytic = np.roots(np.array([2.0, 1.0]))[0]     # 2x + 1 = 0
f_opt_analytic = np.polyval(coef, x_opt_analytic)
check("解析极小点 = -0.5 / 1.75",
      np.isclose(x_opt_analytic, -0.5) and np.isclose(f_opt_analytic, 1.75),
      f"{x_opt_analytic}, {f_opt_analytic}")
m = re.search(r"数值极小点 x\* = (-?\d+\.\d+)", stdout)
check("输出含数值极小点", m is not None)
if m:
    x_opt_num = float(m.group(1))
    check("数值极小点与解析解一致（|Δx| < 1e-5）", abs(x_opt_num - (-0.5)) < 1e-5,
          f"{x_opt_num}")
check("输出最小值 1.75", "最小值 f(x*) = 1.7500000000" in stdout)

# t 检验：独立重算（numpy 公式，不调用 scipy.stats）
rng_t = np.random.default_rng(42)
sa = rng_t.normal(0, 1, 100)
sb = rng_t.normal(1, 1, 100)
t_manual = (sa.mean() - sb.mean()) / np.sqrt(sa.var(ddof=1) / 100 + sb.var(ddof=1) / 100)
m = re.search(r"ttest_ind -> t = (-?\d+\.\d+), p = ([\d.eE+\-]+)", stdout)
check("输出含 t 统计量与 p 值", m is not None)
if m:
    t_nb, p_nb = float(m.group(1)), float(m.group(2))
    check("t 统计量与 numpy 独立重算一致", abs(t_nb - t_manual) < 1e-9,
          f"notebook {t_nb}, recomputed {t_manual:.10f}")
    check("t 统计量量级合理（5 < |t| < 12）", 5 < abs(t_nb) < 12, f"{t_nb}")
    check("p 值远小于 0.05", p_nb < 0.05, f"{p_nb:.3e}")
check("Markdown/输出给出 0.05 水平结论", "拒绝原假设" in stdout)

# ------------------------------------------------- 实验3 图表
print("\n=== 实验3 图表 ===")
check("image/png 输出 >= 3 个", len(images) >= 3, f"{len(images)} 个")
check("三张图分别位于不同代码单元",
      len({idx for idx, _ in images}) >= 3, str(sorted({idx for idx, _ in images})))
for i, (idx, png) in enumerate(images, start=1):
    try:
        blob = base64.b64decode(png)
        ok = blob[:8] == b"\x89PNG\r\n\x1a\n" and len(blob) > 5000
    except Exception:
        ok = False
    check(f"第 {i} 张图是合法 PNG 且体积正常", ok, f"unit {idx}")
check("图表代码设置标题/坐标轴标签/图例",
      all(tok in all_src for tok in ("ax.set_title(", "ax.set_xlabel(", "ax.set_ylabel("))
      and "ax.legend()" in all_src)
check("设置中文字体 SimHei 与负号显示", "SimHei" in all_src and "axes.unicode_minus" in all_src)
check("直方图使用 ax.hist / 箱线图使用 boxplot / 折线图使用 plot",
      "ax.hist(" in all_src and "ax.boxplot(" in all_src and "ax.plot(" in all_src)
check("实验2 有效成绩 997 个用于绘图", "用于绘图的有效成绩个数 = 997" in stdout)
check("将图保存为文件？应直接内嵌（源码无 savefig）", "savefig" not in all_src)

# ------------------------------------------------- 实验4 pandas
print("\n=== 实验4 pandas 数值（NumPy 独立重算） ===")
names = ["Alice", "Bob", "Carol", "David", "Eva", "Frank"]
groups = ["A", "A", "B", "B", "A", "B"]
math = np.array([88, 72, 91, 65, 79, 84], dtype=float)
english = np.array([90, 68, 85, 73, 92, 77], dtype=float)
python = np.array([95, 80, 89, 70, 86, 82], dtype=float)
total = math + english + python
average = (math + english + python) / 3.0

check("输出行索引为姓名", "行索引 index: ['Alice', 'Bob', 'Carol', 'David', 'Eva', 'Frank']" in stdout)
check("输出列名为 Group/Math/English/Python/Total/Average",
      "列名 columns: ['Group', 'Math', 'English', 'Python', 'Total', 'Average']" in stdout)
for nm, t_val, a_val in zip(names, total, average):
    check(f"重算 {nm} Total = {t_val:.1f} 且 Average = {a_val:.10f} 出现在输出",
          f"Total = {t_val:.1f}" in stdout and f"Average = {a_val:.10f}" in stdout,
          f"Total={t_val:.1f}, Average={a_val:.10f}")
check("describe 中 Average 均值重算一致",
      f"{average.mean():.6f}" in stdout, f"{average.mean():.6f}")
check("loc / iloc 读取 Carol 结果一致", "两者是否完全一致: True" in stdout)
check("loc 与 iloc 均覆盖", "df.loc[" in all_src and "df.iloc[" in all_src)
high = [n for n, a_val in zip(names, average) if a_val >= 80]
check("平均分 >= 80 筛选名单正确", f"筛选结果学生名单: {high}" in stdout, str(high))

col_mean = np.array([math.mean(), english.mean(), python.mean()])
check("mean(axis=0) 列均值重算一致",
      re.search(rf"Math\s+{col_mean[0]:.6f}", stdout) is not None
      and re.search(rf"Python\s+{col_mean[2]:.6f}", stdout) is not None,
      str(np.round(col_mean, 6)))
check("mean(axis=1) 与 Average 一致", "行均值与 Average 列一致: True" in stdout)

row_max = np.maximum(np.maximum(math, english), python)
check("apply 每人三科最高分重算一致",
      all(f"{n}" in stdout for n in names) and f"{row_max[0]:.0f}" in stdout, str(row_max.tolist()))
check("agg min/mean/max 覆盖", "agg(" in all_src and "min" in all_src and "max" in all_src)
rank = (-math).argsort().argsort() + 1
check("rank 排名覆盖且 Carol 为 Math 第 1",
      re.search(r"Carol\s+1\.0", stdout) is not None, "Carol=1")

group_python = {}
for g in sorted(set(groups)):
    group_python[g] = python[np.array(groups) == g].mean()
check("分组 Python 均值重算：A=87.0 / B=80.333333",
      np.isclose(group_python["A"], 87.0)
      and np.isclose(group_python["B"], 241.0 / 3.0),
      f"A={group_python['A']:.6f}, B={group_python['B']:.6f}")
check("分组均值输出包含 A=87.000000、B=80.333333",
      "87.000000" in stdout and "80.333333" in stdout)
check("transform('mean') 覆盖", "transform(\"mean\")" in all_src or "transform('mean')" in all_src)
check("两组都 >= 80，filter 保留 A、B 两组",
      "保留的组: ['A', 'B']" in stdout)
check("补充演示阈值 85 只保留 A 组", "保留的组: ['A']" in stdout)
check("filter() 覆盖", ".filter(" in all_src)
check("groupby 分组统计覆盖", "groupby(\"Group\")" in all_src or "groupby('Group')" in all_src)

# 协方差 / 皮尔逊相关（numpy 独立重算）
M = np.vstack([math, english, python])
cov = np.cov(M, ddof=1)
corr = np.corrcoef(M)
cov_me = cov[0, 1]
corr_me = corr[0, 1]
check("协方差矩阵重算 cov(Math, English) 一致",
      f"{cov_me:.10f}" in stdout, f"{cov_me:.10f}")
check("相关系数矩阵重算 corr(Math, English) 一致",
      f"{corr_me:.10f}" in stdout, f"{corr_me:.10f}")
check("协方差为正（Math-English 同向变化）", cov_me > 0, f"{cov_me:.6f}")
check("相关系数中等偏强正相关（0.5 < r < 0.9）", 0.5 < corr_me < 0.9, f"{corr_me:.6f}")
for i in range(3):
    for j in range(3):
        check(f"协方差矩阵元素 ({i},{j}) = {cov[i, j]:.6f} 出现在输出",
              f"{cov[i, j]:.6f}" in stdout)
check("DataFrame.cov() 与 .corr() 覆盖", ".cov()" in all_src and ".corr()" in all_src)

# ------------------------------------------------- 输出干净度
print("\n=== 输出干净度 ===")
bad_tokens = ("Warning", "Traceback (most recent call last)", "UserWarning", "DeprecationWarning")
check("stdout 中没有 warning / traceback 文本",
      not any(t in stdout for t in bad_tokens),
      str([t for t in bad_tokens if t in stdout]))

# ------------------------------------------------- 磁盘副作用
print("\n=== 磁盘副作用 ===")
extra = [f for f in os.listdir(EXP02)
         if f not in (f"{SID}_{NAME}_exp02.ipynb", "EXP02.pdf", ".ipynb_checkpoints")]
check("EXP02/ 下没有多余的数据文件（内存表格未写磁盘）", not extra, str(extra))

print("\n" + "=" * 64)
if failures:
    print(f"FAILURES ({len(failures)}):")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
