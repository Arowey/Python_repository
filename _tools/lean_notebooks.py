# -*- coding: utf-8 -*-
"""Trim the HW02 / EXP02 notebooks to "big headings only" Markdown.

Pipeline for both deliverables::

    build_hw02.py / build_exp02.py  ->  lean(path)  ->  run_nb.py  ->  lead_verify.py

Rules (requested by the course-work owner; see the screenshot in the chat):

* Markdown cells are kept only when they are the document title (H1) or one of
  the H2 section headings listed below.  Every smaller headline (``###``) and
  every explanatory paragraph is dropped.
* The question number, what the cell does and the key result are written as
  leading ``#`` comments of the corresponding code cell instead, so each code
  cell still maps one-to-one onto the task sheet.
* ``# bonjour`` stays in the second code cell (it is the first line there).
* Code cells, their outputs and execution counts are left untouched by ``lean``
  (the notebook is re-executed afterwards anyway).
"""
import os

import nbformat

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# --------------------------------------------------------------------------- HW02
HW02_KEEP = {
    "# 作业2：列表，字典和类",
    "## 字符串的乐趣",
    "## 列表的乐趣",
    "## 作为向量的元组",
    "## 更多向量的乐趣",
}

HW02_CODE_COMMENTS = {
    1: ["# 字符串的乐趣 1：is_palindrome —— 判断回文（忽略大小写、空格与标点）"],
    2: ["# 字符串的乐趣 2：is_abecedarian —— 判断字母是否按字母顺序排列（忽略空格，允许重复）"],
    3: ["# 字符串的乐趣 3：remove_vowels —— 去掉所有元音 a/e/i/o/u（含大写）"],
    4: ["# 列表的乐趣 1：list_reverse —— 返回反转后的列表（输入不是 list 抛 TypeError）"],
    5: ["# 列表的乐趣 2：is_sorted —— 只遍历一次，判断序列是否按升序排列"],
    6: ["# 作为向量的元组 1：vec_scalar_mult —— 元组向量乘以标量（类型不合适抛 TypeError）"],
    7: ["# 作为向量的元组 2：vec_inner_product —— 两个元组向量的内积"
        "（非 tuple → TypeError，长度不一致 → ValueError）"],
    8: ["# 作为向量的元组 3：check_valid_mx —— 判断“元组的元组”是否为合法矩阵（只返回 True/False）"],
    9: ["# 作为向量的元组 4：mx_vec_mult —— 矩阵乘向量（先调用 check_valid_mx 检查参数）"],
    10: ["# 更多向量的乐趣 1/3/4/5：Vector 类的完整实现（构造、比较运算符、dot、乘法）"],
    11: ["# 更多向量的乐趣 1：构造与默认值（Vector(2) → (0,0)；非法维度/元素个数不符抛异常）"],
    12: [
        "# 更多向量的乐趣 2：维度与元素应当是【实例属性】（self.dim / self.elements），不是类属性。",
        "# 理由：每个向量各自的维度与坐标不同；类属性属于类本身、被所有实例共享，改一个会影响全部实例。",
        "# 下面的对照演示说明这一点。",
    ],
    13: ["# 更多向量的乐趣 3：比较运算符 == < <= > >=（维度不同抛异常，相同维度按元组字典序比较）"],
    14: ["# 更多向量的乐趣 4：Vector.dot —— 两个向量的内积（类型/维度检查）"],
    15: ["# 更多向量的乐趣 5：乘法运算符 —— 2*v、v*2 为标量乘，v*w 逐元素乘，均返回新 Vector"],
}

# -------------------------------------------------------------------------- EXP02
EXP02_KEEP = {
    "# 实验报告02：NumPy、SciPy、Matplotlib 与 pandas 数据处理",
    "## 实验1：NumPy 数组、数据类型与索引",
    "## 实验2：随机抽样、统计与缺失值",
    "## 实验3：SciPy 数值计算与 Matplotlib 可视化",
    "## 实验4：pandas Series、DataFrame 与内存中的 CSV 读写",
}

EXP02_TITLE = """# 实验报告02：NumPy、SciPy、Matplotlib 与 pandas 数据处理

- 姓名：郭乾威
- 学号：20244080305
- 课程：Python数据分析
- Notebook 文件名：`20244080305_郭乾威_exp02.ipynb`

> 说明：本 Notebook 完成《实验报告02》PDF 的 4 个实验（实验1 NumPy、实验2 随机抽样与缺失值、
> 实验3 SciPy 数值计算与 Matplotlib 可视化、实验4 pandas DataFrame 与内存中的 CSV 读写）。
> 每个操作任务的题号、要点与关键结果写在代码单元的注释里，代码单元格给出计算过程与真实输出。
> 运行环境为独立的 conda 环境 `exp02`（Python 3.12，不是 base 环境），提交前已重启内核、
> 从上到下运行全部代码，无报错；图表直接内嵌显示，不保存为文件。
"""

EXP02_CODE_COMMENTS = {
    2: ["# 实验1 操作任务1：整数/浮点/布尔 ndarray 的 dtype、shape、ndim，与 Python 列表的区别"],
    3: ["# 实验1 操作任务2：np.arange(12) 变形为 (3,4) 与 (2,3,2)；reshape 前后元素总数必须相等"],
    4: ["# 实验1 操作任务3：(3,4) 数组取第 2 行、第 1~3 列、大于 6 的元素及其形状"],
    5: ["# 实验1 操作任务4：arange(10) 选出“<2 或 >7”“>3 且 <7”；| & 与 np.logical_* 两种写法"],
    6: ["# 实验1 操作任务5：* / np.multiply 逐元素乘 与 @ / np.matmul 矩阵乘的区别"],
    7: ["# 实验2 操作任务1：1000 个 N(70,10) 模拟成绩，np.clip 限制 0~100，"
        "输出样本数/最值/均值/标准差/极差（种子 42）"],
    8: ["# 实验2 操作任务2：从 arange(1,11) 不放回抽 5 个，均匀抽样 vs 按整数大小加权抽样"],
    9: ["# 实验2 操作任务3：permutation（返回新数组，原数组不变）vs shuffle（原地打乱）"],
    10: ["# 实验2 操作任务4：第 10/20/30 个值置 nan，对比 mean 与 np.nanmean，统计缺失数并解释 nan 传播"],
    11: ["# 实验2 操作任务5：用 io.StringIO 在内存中完成 CSV 读写，得到表格变量供实验4 直接使用（不写磁盘）"],
    12: ["# 实验3 操作任务1：scipy.linalg.solve 解 3x+y=9、x+2y=8（解 x=2, y=3），再用 NumPy 代入验证"],
    13: ["# 实验3 操作任务2：scipy.optimize.root 求 x^2-2=0 的正根与负根（±√2），检查 success 与 f(x)≈0"],
    14: ["# 实验3 操作任务3：scipy.optimize.minimize 求 f(x)=x^2+x+2 的最小值，与解析结果 (-0.5, 1.75) 比较"],
    15: ["# 实验3 操作任务4：两组各 100 个 N(0,1)/N(1,1) 样本做独立样本 t 检验（p<0.05 → 拒绝原假设）"],
    16: ["# 实验3 操作任务5（一）：实验2 有效成绩直方图（标题、坐标轴标签、均值虚线）"],
    17: ["# 实验3 操作任务5（二）：实验2 有效成绩箱线图（标题、坐标轴标签）"],
    18: ["# 实验3 操作任务5（三）：y=x、y=x^2、y=x^3 同一坐标系折线图（0≤x≤5，含标题、轴标签与图例）"],
    19: [],   # 该单元自带“直接复用内存表格”注释，不再重复加
    20: ["# 实验4 操作任务1：按 records 创建 DataFrame（行索引为姓名），计算 Total 与 Average"],
    21: ["# 实验4 操作任务2：loc 与 iloc 读取 Carol 的记录，并筛选平均分不低于 80 的学生"],
    22: ["# 实验4 操作任务3：mean(axis=0) 列均值 与 mean(axis=1) 行均值"],
    23: ["# 实验4 操作任务4：apply 每人三科最高分、agg 每科 min/mean/max、rank 排名"],
    24: ["# 实验4 操作任务5：groupby 统计每组人数与三科均值，transform('mean') 增加组内 Python 均分列"],
    25: ["# 实验4 操作任务6：filter 保留 Python 组均分≥80 的组（A=87.00、B=80.33，两组都过线）"],
    26: ["# 实验4 操作任务7：三科协方差矩阵与皮尔逊相关矩阵"
         "（cov(Math,English)=62.57>0、corr=0.6535，中等偏强正相关）"],
}


def _inject_comments(src, lines):
    """Put *lines* right after the leading comment block of a code cell.

    Idempotent: a cell that already carries the annotation is left untouched.
    """
    ls = src.split("\n")
    if any(line in ls for line in lines):
        return src
    i = 0
    while i < len(ls) and (not ls[i].strip() or ls[i].lstrip().startswith("#")):
        i += 1
    while i > 0 and not ls[i - 1].strip():      # keep the comment block tight
        i -= 1
    block = list(lines) + [""]
    return "\n".join(ls[:i] + block + ls[i:])


def lean(path):
    name = os.path.basename(path).lower()
    if "hw02" in name:
        keep, comments, title = HW02_KEEP, HW02_CODE_COMMENTS, None
    elif "exp02" in name:
        keep, comments, title = EXP02_KEEP, EXP02_CODE_COMMENTS, EXP02_TITLE
    else:
        raise SystemExit(f"unknown notebook for lean(): {path}")

    nb = nbformat.read(path, as_version=4)
    cells, code_i = [], -1
    for cell in nb.cells:
        if cell.cell_type == "markdown":
            first = next((ln.strip() for ln in cell.source.splitlines() if ln.strip()), "")
            if first not in keep:
                continue
            if title is not None and first.startswith("# 实验报告02"):
                cell.source = title
            cells.append(cell)
            continue
        code_i += 1
        extra = comments.get(code_i)
        if extra:
            cell.source = _inject_comments(cell.source, extra)
        cells.append(cell)

    nb.cells = cells
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        nbformat.write(nb, fh, version=4)
    n_code = sum(1 for c in cells if c.cell_type == "code")
    print(f"lean: {path} -> {len(cells)} cells ({n_code} code, {len(cells) - n_code} md)")
    return nb


def main():
    targets = [
        os.path.join(ROOT, "HW02", "20244080305_郭乾威_hw02.ipynb"),
        os.path.join(ROOT, "EXP02", "20244080305_郭乾威_exp02.ipynb"),
    ]
    for p in targets:
        lean(p)


if __name__ == "__main__":
    main()
