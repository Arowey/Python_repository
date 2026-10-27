# -*- coding: utf-8 -*-
"""Generate the HW02 deliverable notebook (no execution).

The notebook is written here, then executed in place by _tools/run_nb.py with
the exp01 interpreter, so every output in the delivered file is a real run.
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
HW02_DIR = os.path.join(ROOT, "HW02")
STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"hw02-{i:03d}"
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
            "kernelspec": {"display_name": "Python (exp01)", "language": "python",
                           "name": "exp01"},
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
    n_md = sum(1 for c in nb["cells"] if c["cell_type"] == "markdown")
    n_code = len(nb["cells"]) - n_md
    print("wrote HW02 notebook:", len(nb["cells"]), "cells =",
          n_md, "markdown +", n_code, "code")


HW = []

# ============================================================ 封面 / 注意事项
HW.append(("md", f'''# 作业2：列表，字典和类

- 作者：丁平尖
- 完成人：{NAME}（学号 {STUDENT_ID}）
- 作业编号：**02**

> 本 Notebook 按题目顺序给出每个函数/类的实现、测试与真实输出，关键处用 Markdown 写下思路与结论。
> 提交前已重启内核、从上到下顺序运行全部单元格。
'''))

HW.append(("md", '''## 注意事项

1. 尽早开始！如果在安装或导入包时遇到问题，最好提前发现这些问题，而不是在作业截止前一晚。
2. 确保备份您的工作！推荐学习使用 git。
3. 请先将第一个代码框中的学号修改为自己的学号，再完成以下作业，并按顺序运行各个代码框。'''))

HW.append(("md", '''### 第一个代码框：身份记录

下面按任务书原样给出身份记录代码，只把 `STUDENT_ID` 替换为自己的学号。
本 Notebook 运行于独立 conda 环境 **`exp01`**（Python 3.12，不是 base 环境）。'''))

HW.append(("code", '''import hashlib
import os
import platform
import uuid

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

HW.append(("md", f'''## 作业写作和提交说明

未能遵循这些说明将导致失分。本作业写在一个 Jupyter Notebook 文件中，提交文件名为
`学号_姓名_hw02.ipynb`，本次实际提交文件名为 **`{STUDENT_ID}_{NAME}_hw02.ipynb`**。

- 第一个代码框已按要求把 `STUDENT_ID` 改为本人学号 `{STUDENT_ID}`；
- 所有代码单元已按从上到下的顺序依次运行，输出均为真实执行结果（未手动编辑）；
- 运行环境为 conda 环境 `exp01`（Python 3.12），只使用标准库。'''))

HW.append(("md", '''## 提交补充说明

题目要求：按从上到下的顺序数**代码单元**（不计 Markdown 单元），在**第二个代码单元**中加入一行
Python 注释 `# bonjour`，并把该注释保留在最终提交的 `.ipynb` 文件中。

本 Notebook 的代码单元顺序为：第 1 个 = 开头的身份记录框；第 2 个 = `is_palindrome` 的实现与测试。
因此 `# bonjour` 放在第 2 个代码单元（`is_palindrome`）的第一行，详见下面"字符串的乐趣"一节。'''))

# ============================================================ 字符串的乐趣
HW.append(("md", '''## 字符串的乐趣

本题实现三个处理字符串的函数。题目说明：**这一部分不需要做错误检查**，
因此下面三个函数都只针对题目保证的合法输入工作。'''))

HW.append(("md", '''### 1. `is_palindrome`

**题意要点**：回文指从前往后读与从后往前读相同的词或短语。判断时**忽略空格与大小写**，
因此 `tacocat` 和 `T A C O cat` 都算回文；题目还提到 `rats live on no evil star`、
`Was it a car or a cat I saw?` 这类忽略空格和标点后的回文短语。

**思路**：
1. 先"清洗"字符串：只保留字母和数字（`str.isalnum()`），并统一转成小写，
   这同时实现了"忽略空格"与"忽略标点"；
2. 用双指针 `i`、`j` 分别从两端向中间比较，一旦不等立即返回 `False`；
3. 指针相遇则说明对称，返回 `True`。

时间复杂度 O(n)、额外空间 O(n)。空串和单字符按定义视为回文。'''))

# 注意：下面这个单元是第 2 个代码单元，首行必须是独立的 "# bonjour"
HW.append(("code", '''# bonjour
# 上面这一行是"提交补充说明"要求的注释：本单元是从上往下数的第 2 个代码单元
# （第 1 个是开头的身份记录框），该注释需保留在最终提交的 .ipynb 中。

def is_palindrome(text):
    """判断 text 是否为回文：忽略大小写、空格与标点。

    题目只保证输入由字母、数字和空格组成；为了也能处理
    "Was it a car or a cat I saw?" 这类带标点的句子，这里只保留字母和数字。
    """
    chars = [ch.lower() for ch in text if ch.isalnum()]
    i, j = 0, len(chars) - 1
    while i < j:
        if chars[i] != chars[j]:
            return False
        i += 1
        j -= 1
    return True


cases = [
    ("level", True),
    ("kayak", True),
    ("pop", True),
    ("tacocat", True),
    ("T A C O cat", True),
    ("rats live on no evil star", True),
    ("Was it a car or a cat I saw?", True),
    ("A man, a plan, a canal: Panama", True),
    ("12321", True),
    ("a", True),
    ("", True),
    ("hello", False),
    ("tacocats", False),
    ("ab", False),
]

print(f"{'输入':<34}{'结果':<8}{'期望':<8}判定")
for s, expected in cases:
    got = is_palindrome(s)
    print(f"{s!r:<34}{str(got):<8}{str(expected):<8}{'OK' if got == expected else 'FAIL'}")

print()
print("全部用例通过:", all(is_palindrome(s) == e for s, e in cases))'''))

HW.append(("md", '''### 2. `is_abecedarian`

**题意要点**：若一个词的字母从左到右按字母顺序排列，则称它是"字母顺序的"，**允许字母重复**；
判断时**忽略空格**。例如 `adder`、`beet`、`abcd efgh xyz` 是字母顺序的，`dog`、`cat` 不是。

**思路**：只需遍历一次，用 `prev` 记住上一个读到的字母；遇到空格跳过，
当前字母（统一转小写后）只要不小于 `prev` 就继续，否则立即返回 `False`。
允许重复，所以判断条件是 `<` 而不是 `<=`。空串和单字母按定义返回 `True`。'''))

HW.append(("code", '''def is_abecedarian(text):
    """判断 text 的字母是否按字母表顺序排列：忽略空格，允许重复，只遍历一次。"""
    prev = ""
    for ch in text:
        if ch == " ":
            continue
        ch = ch.lower()
        if prev != "" and ch < prev:   # 当前字母比上一个字母小 -> 不是字母顺序
            return False
        prev = ch
    return True


cases = [
    ("adder", True),
    ("beet", True),
    ("abcd efgh xyz", True),
    ("aabbcc", True),
    ("a", True),
    ("", True),
    ("ABC", True),
    ("dog", False),
    ("cat", False),
    ("ab cd ef gh xyz a", False),
]

print(f"{'输入':<26}{'结果':<8}{'期望':<8}判定")
for s, expected in cases:
    got = is_abecedarian(s)
    print(f"{s!r:<26}{str(got):<8}{str(expected):<8}{'OK' if got == expected else 'FAIL'}")

print()
print("全部用例通过:", all(is_abecedarian(s) == e for s, e in cases))'''))

HW.append(("md", '''### 3. `remove_vowels`

**题意要点**：返回去掉所有元音后的字符串；本题的元音是字母 `a`、`e`、`i`、`o`、`u`。
例如 `remove_vowels('cat')` 返回 `'ct'`，`remove_vowels('audio')` 返回 `'d'`，
全部由元音组成的字符串应返回空串。

**思路**：用 `str.join` 加条件过滤，只保留不在元音集合中的字符，一次遍历完成。

**大小写处理策略（需要说明的取舍）**：题目列出的是小写元音 `a e i o u`。
本实现**同时删除大写元音 `A E I O U`**，这样"去掉所有元音"在大小写混排时更符合直觉，
例如 `remove_vowels("Audio")` 返回 `"d"`；若严格只按小写处理，则会把大写 `A` 留下。
空格、标点、数字和中文等非元音字符一律原样保留。'''))

HW.append(("code", '''def remove_vowels(text):
    """去掉 text 中的所有元音 a/e/i/o/u（同时处理大写 A/E/I/O/U），其余字符原样保留。"""
    vowels = "aeiouAEIOU"
    return "".join(ch for ch in text if ch not in vowels)


cases = [
    ("cat", "ct"),
    ("audio", "d"),
    ("aeiou", ""),
    ("AEIOU", ""),
    ("rhythm", "rhythm"),
    ("Python 数据分析", "Pythn 数据分析"),
    ("GOAT", "GT"),
    ("", ""),
]

print(f"{'输入':<20}{'结果':<16}{'期望':<16}判定")
for s, expected in cases:
    got = remove_vowels(s)
    print(f"{s!r:<20}{got!r:<16}{expected!r:<16}{'OK' if got == expected else 'FAIL'}")

print()
print("全部用例通过:", all(remove_vowels(s) == e for s, e in cases))
print()
print("两种大小写策略对比（以 'Audio' 为例）：")
print("  同时删除大写元音（本实现）: remove_vowels('Audio') =", repr(remove_vowels("Audio")))
lower_only = "".join(ch for ch in "Audio" if ch not in "aeiou")
print("  只删除小写元音            :", repr(lower_only), "（大写 A 被保留）")'''))

# ============================================================ 列表的乐趣
HW.append(("md", '''## 列表的乐趣

本题实现两个简单的列表操作。'''))

HW.append(("md", '''### 1. `list_reverse`

**题意要点**：接收一个列表，返回反转后的列表；例如输入 `[1, 2, 3]` 应返回 `[3, 2, 1]`。
**若输入不是列表，应引发适当的错误**。

**思路**：
- 先用 `isinstance` 检查参数类型，不是 `list` 就抛出 `TypeError`（带清晰错误消息）；
- 用切片 `lst[::-1]` 生成反转后的**新列表**，不改动传入的原列表。'''))

HW.append(("code", '''def list_reverse(lst):
    """返回列表 lst 的反转副本；输入不是 list 时抛出 TypeError。"""
    if not isinstance(lst, list):
        raise TypeError(f"list_reverse 需要 list 类型，收到 {type(lst).__name__}")
    return lst[::-1]


def show_error(label, func):
    """测试辅助：执行 func 并打印返回值或预期的异常类型与消息。"""
    try:
        value = func()
        print(f"{label:<44} -> 返回 {value!r}")
    except (TypeError, ValueError) as exc:
        print(f"{label:<44} -> {type(exc).__name__}: {exc}")


cases = [([1, 2, 3], [3, 2, 1]), ([], []), ([1], [1]),
         (["a", "b", "c"], ["c", "b", "a"]), ([[1, 2], [3, 4]], [[3, 4], [1, 2]])]

print(f"{'输入':<28}{'结果':<28}{'期望':<24}判定")
for lst, expected in cases:
    got = list_reverse(lst)
    print(f"{lst!r:<28}{got!r:<28}{expected!r:<24}{'OK' if got == expected else 'FAIL'}")

print()
original = [1, 2, 3]
reversed_copy = list_reverse(original)
print("原列表保持不变:", original, "| 反转副本:", reversed_copy)
print("返回的是新列表（不是原列表本身）:", reversed_copy is not original)
print()
print("错误输入（应全部抛出 TypeError）：")
for bad in ((1, 2, 3), "abc", 123, None, {"a": 1}, range(3)):
    show_error(f"list_reverse({bad!r})", lambda b=bad: list_reverse(b))'''))

HW.append(("md", '''### 2. `is_sorted`

**题意要点**：接收一个序列 `seq`，若按升序排列返回 `True`，否则返回 `False`。
可以假设 `seq` 是合法序列、元素都支持比较，因此**不需要检查输入类型**。
关键限制：**函数只应遍历序列一次**，需要多次遍历的低效写法不能得满分。

**思路**：只用一个 `for` 循环比较**相邻两个元素**：从 `i = 1` 到 `len(seq)-1`，
一旦发现 `seq[i-1] > seq[i]` 就立即返回 `False`；循环结束都没发现则返回 `True`。
实现中不排序、不复制切片、不重复遍历，时间复杂度 O(n)。

因为只用 `len()` 和下标访问，所以 list、tuple、str、range 等序列都能直接使用——
这正体现了 Python 动态类型的特点：只要支持索引、元素支持比较，就无需预先知道序列的具体类型。'''))

HW.append(("code", '''def is_sorted(seq):
    """判断序列 seq 是否按升序（非递减）排列：只遍历一次，比较相邻元素。"""
    for i in range(1, len(seq)):
        if seq[i - 1] > seq[i]:     # 相邻元素逆序 -> 未排序
            return False
    return True


cases = [
    ([1, 2, 2, 3], True),
    ([1, 2, 3], True),
    ([2, 1], False),
    ([1, 3, 2], False),
    ([], True),
    ([5], True),
    ([1.0, 1.5, 2], True),
    ((1, 2, 3), True),
    ((3, 1, 2), False),
    ("abc", True),
    ("acb", False),
    (range(5), True),
]

print(f"{'输入':<20}{'结果':<8}{'期望':<8}判定")
for seq, expected in cases:
    got = is_sorted(seq)
    print(f"{seq!r:<20}{str(got):<8}{str(expected):<8}{'OK' if got == expected else 'FAIL'}")

print()
print("全部用例通过:", all(is_sorted(seq) == e for seq, e in cases))
print("实现说明：只有一个 for 循环、每对相邻元素只比较一次，因此只遍历序列一次；")
print("      没有使用内置排序，也没有用切片/zip 复制出第二个序列。")'''))

# ============================================================ 作为向量的元组
HW.append(("md", '''## 作为向量的元组

本部分用元组表示向量：一个长度为 d 的元组表示 d 维向量。

再扩展到矩阵：用一个"元组的元组"表示 m×n 矩阵，外层元组长度为 m，
每个内层元组长度为 n，表示矩阵的一行。'''))

HW.append(("md", '''### 1. `vec_scalar_mult`

**题意要点**：接收一个由整数或浮点数组成的元组 `t` 和一个整数或浮点数标量 `s`，
返回与 `t` 等长的新元组，每个元素等于 `t` 对应元素乘以 `s`。
**类型不合适时要抛出带适当错误消息的 `TypeError`**；整数标量和整数元组都是合法输入。

**思路**：依次检查：
1. `t` 必须是 `tuple`；
2. `s` 必须是 `int` 或 `float`（`bool` 是 `int` 的子类，按题意不算数值，故排除）；
3. `t` 的每个元素都必须是 `int` 或 `float`。
任何一项不满足就 `raise TypeError`，消息中说明期望类型与实际类型；全部通过后用生成器表达式逐项相乘并转成元组返回。'''))

HW.append(("code", '''def _is_num(x):
    """判断 x 是否为整数或浮点数（排除 bool，因为 bool 只是 int 的子类）。"""
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def vec_scalar_mult(t, s):
    """返回元组 t 的每个元素乘以标量 s 后的新元组。"""
    if not isinstance(t, tuple):
        raise TypeError(f"vec_scalar_mult 的第一个参数必须是 tuple，收到 {type(t).__name__}")
    if not _is_num(s):
        raise TypeError(f"vec_scalar_mult 的第二个参数必须是 int 或 float，收到 {type(s).__name__}")
    if not all(_is_num(x) for x in t):
        raise TypeError("元组 t 的所有元素都必须是 int 或 float")
    return tuple(x * s for x in t)


cases = [
    ((1, 2, 3), 2, (2, 4, 6)),
    ((1, 2, 3), 0, (0, 0, 0)),
    ((1.0, 2.5), 0.5, (0.5, 1.25)),
    ((1,), -1, (-1,)),
    ((), 5, ()),
    ((1, 2), 2.5, (2.5, 5.0)),
]

print(f"{'t':<16}{'s':<6}{'结果':<20}{'期望':<20}判定")
for t, s, expected in cases:
    got = vec_scalar_mult(t, s)
    print(f"{t!r:<16}{s!r:<6}{got!r:<20}{expected!r:<20}{'OK' if got == expected else 'FAIL'}")

print()
print("错误输入（应全部抛出 TypeError）：")
show_error("vec_scalar_mult('x', 2)", lambda: vec_scalar_mult("x", 2))
show_error("vec_scalar_mult((1, 2), 'x')", lambda: vec_scalar_mult((1, 2), "x"))
show_error("vec_scalar_mult([1, 2], 2)", lambda: vec_scalar_mult([1, 2], 2))
show_error("vec_scalar_mult((1, 'a'), 2)", lambda: vec_scalar_mult((1, "a"), 2))
show_error("vec_scalar_mult((1, 2), None)", lambda: vec_scalar_mult((1, 2), None))'''))

HW.append(("md", '''### 2. `vec_inner_product`

**题意要点**：接收两个由整数或浮点数组成的 d 维元组，返回这两个向量的内积（题目要求返回浮点数）。
内积定义是

$$\\mathbf{x} \\cdot \\mathbf{y} = \\sum_{j=1}^{d} x_j\\, y_j$$

**错误处理**：任一输入不是元组 → `TypeError`；两个元组长度不一致 → `ValueError`。

**思路**：先检查类型与长度，再用 `zip` 把对应坐标相乘并累加，最后用 `float()` 转成浮点数返回
（即使输入全是整数，也按题意返回浮点结果）。'''))

HW.append(("code", '''def vec_inner_product(u, v):
    """返回两个 d 维向量（元组）的内积，结果为 float。"""
    if not isinstance(u, tuple) or not isinstance(v, tuple):
        raise TypeError("vec_inner_product 的两个参数都必须是 tuple")
    if len(u) != len(v):
        raise ValueError(f"两个向量长度不一致：{len(u)} != {len(v)}")
    if not all(_is_num(x) for x in u) or not all(_is_num(x) for x in v):
        raise TypeError("向量的所有元素都必须是 int 或 float")
    total = 0
    for a, b in zip(u, v):
        total += a * b
    return float(total)


cases = [
    ((1, 2, 3), (4, 5, 6), 32.0),
    ((1.0, 2.0), (3.0, 4.0), 11.0),
    ((1, 0), (0, 1), 0.0),
    ((1, 2), (-1, 1), 1.0),
    ((), (), 0.0),
]

print(f"{'u':<14}{'v':<14}{'结果':<10}{'期望':<10}判定")
for u, v, expected in cases:
    got = vec_inner_product(u, v)
    print(f"{u!r:<14}{v!r:<14}{got!r:<10}{expected!r:<10}{'OK' if got == expected else 'FAIL'}")

print()
print("手算核对：(1, 2, 3) · (4, 5, 6) = 1*4 + 2*5 + 3*6 =", 1 * 4 + 2 * 5 + 3 * 6)
print("返回值类型:", type(vec_inner_product((1, 2, 3), (4, 5, 6))).__name__, "（题目要求浮点数）")
print()
print("错误输入：")
show_error("vec_inner_product([1, 2], (3, 4))", lambda: vec_inner_product([1, 2], (3, 4)))
show_error("vec_inner_product((1, 2), [3, 4])", lambda: vec_inner_product((1, 2), [3, 4]))
show_error("vec_inner_product((1, 2), (1, 2, 3))", lambda: vec_inner_product((1, 2), (1, 2, 3)))'''))

HW.append(("md", '''### 3. `check_valid_mx`

**题意要点**：判断参数是否为有效矩阵，有效则返回 `True`，否则返回 `False`（**不抛异常**）。有效矩阵满足：
1. 外层元组的每个元素本身都是元组；
2. 所有内层元组长度相同；
3. 每个内层元组的每个元素都是整数或浮点数。

**思路**：按顺序逐条检查，任何一条不满足就返回 `False`：
- 先看外层是不是 `tuple`，不是则直接 `False`；
- 遍历每一行：不是 `tuple` → `False`；记下第一行的列数 `width`，之后每行长度不同 → `False`；
- 再检查行内每个元素是否为 `int`/`float`，不是 → `False`。

**边界约定**：空矩阵 `()` 没有行，无法确定列数 n，也无法作为 m≥1 的矩阵参与后续乘法，因此判为 `False`；
而 `((), ())` 满足"每行等长（0 列）且无非法元素"，按题目三条规则判为 `True`。'''))

HW.append(("code", '''def check_valid_mx(mx):
    """判断 mx 是否为有效矩阵（元组的元组）；任何输入都返回 True/False，不抛异常。"""
    if not isinstance(mx, tuple):
        return False
    if len(mx) == 0:            # 边界约定：没有行就无法确定列数 n
        return False
    width = None
    for row in mx:
        if not isinstance(row, tuple):
            return False
        if width is None:
            width = len(row)
        elif len(row) != width:
            return False
        for x in row:
            if not _is_num(x):
                return False
    return True


valid = [
    ((1, 2), (3, 4)),
    ((1, 2),),
    ((1.5, 2.0),),
    ((1, 2), (3, 4), (5, 6)),
    ((), ()),
]
invalid = [
    [1, 2],                    # 不是元组
    ((1, 2), [3, 4]),          # 内层不是元组
    ((1, 2), (3,)),            # 行长度不一致
    ((1, "a"), (2, 3)),        # 元素不是数字
    (1, 2),                    # 元素不是元组
    (),                        # 边界约定：空矩阵无效
    None,
    5,
    "abc",
]

print("有效矩阵（期望 True）：")
for mx in valid:
    print(f"  check_valid_mx({mx!r}) = {check_valid_mx(mx)}")
print()
print("无效输入（期望 False）：")
for mx in invalid:
    print(f"  check_valid_mx({mx!r}) = {check_valid_mx(mx)}")
print()
print("所有有效用例均为 True:", all(check_valid_mx(mx) is True for mx in valid))
print("所有无效用例均为 False:", all(check_valid_mx(mx) is False for mx in invalid))
print("以上调用全部正常返回，未抛出异常。")'''))

HW.append(("md", '''### 4. `mx_vec_mult`

**题意要点**：接收矩阵 `mx`（元组的元组）和向量 `v`（元组），返回矩阵与向量相乘得到的数值元组。
矩阵的第 i 行与向量做内积，得到结果向量的第 i 个分量：

$$(M\\mathbf{v})_i = \\sum_{j=1}^{n} M_{ij}\\, v_j$$

题目要求用 `check_valid_mx` 检查矩阵参数是否合理，对不合理的输入引发适当的错误。

**错误处理策略**：
- 矩阵不合法（不是元组的元组、行不等长、含非数值元素）→ `TypeError`（类型/结构错误）；
- 向量不是元组、或含非数值元素 → `TypeError`；
- 矩阵列数与向量维度不一致 → `ValueError`（长度错误）。

**思路**：先 `check_valid_mx(mx)`，再检查向量，然后用外层循环遍历行、内层 `zip` 做内积，把每行结果收集成元组返回。'''))

HW.append(("code", '''def mx_vec_mult(mx, v):
    """计算矩阵 mx 与向量 v 的乘积，返回数值元组。"""
    if not check_valid_mx(mx):
        raise TypeError("mx 必须是有效矩阵：元组的元组，每行等长且元素为 int/float")
    if not isinstance(v, tuple):
        raise TypeError(f"v 必须是 tuple，收到 {type(v).__name__}")
    if not all(_is_num(x) for x in v):
        raise TypeError("向量 v 的所有元素都必须是 int 或 float")
    width = len(mx[0])
    if len(v) != width:
        raise ValueError(f"矩阵列数 {width} 与向量维度 {len(v)} 不一致")
    result = []
    for row in mx:
        total = 0
        for a, b in zip(row, v):
            total += a * b
        result.append(total)
    return tuple(result)


cases = [
    (((1, 2), (3, 4)), (1, 1), (3, 7)),
    (((1, 2, 3), (4, 5, 6)), (1, 1, 1), (6, 15)),
    (((1, 2), (3, 4), (5, 6)), (2, 3), (8, 18, 28)),
    (((1.0, 0.0), (0.0, 1.0)), (5, 7), (5.0, 7.0)),
]

print(f"{'mx':<34}{'v':<10}{'结果':<20}{'期望':<20}判定")
for mx, v, expected in cases:
    got = mx_vec_mult(mx, v)
    print(f"{mx!r:<34}{v!r:<10}{got!r:<20}{expected!r:<20}{'OK' if got == expected else 'FAIL'}")

print()
print("手算核对 3×2 矩阵 × 向量 (2, 3)：")
print("  第 1 行: 1*2 + 2*3 =", 1 * 2 + 2 * 3)
print("  第 2 行: 3*2 + 4*3 =", 3 * 2 + 4 * 3)
print("  第 3 行: 5*2 + 6*3 =", 5 * 2 + 6 * 3)
print()
print("错误输入：")
show_error("mx_vec_mult([(1, 2), (3, 4)], (1, 1))", lambda: mx_vec_mult([(1, 2), (3, 4)], (1, 1)))
show_error("mx_vec_mult(((1, 2), (3,)), (1, 1))", lambda: mx_vec_mult(((1, 2), (3,)), (1, 1)))
show_error("mx_vec_mult((), ())", lambda: mx_vec_mult((), ()))
show_error("mx_vec_mult(((1, 2), (3, 4)), [1, 1])", lambda: mx_vec_mult(((1, 2), (3, 4)), [1, 1]))
show_error("mx_vec_mult(((1, 2), (3, 4)), (1, 2, 3))", lambda: mx_vec_mult(((1, 2), (3, 4)), (1, 2, 3)))'''))

# ============================================================ 更多向量的乐趣
HW.append(("md", '''## 更多向量的乐趣

本部分用面向对象的方法重新实现向量：定义 `Vector` 类，并实现比较、内积与乘法运算。
下面先给出五个小问的设计说明，再用一个代码单元给出完整类，最后按小问分别测试。'''))

HW.append(("md", '''### 1. `Vector` 的初始化

**题意要点**：初始化函数的第一个参数是维度（非负整数），第二个参数是由整数或浮点数组成的列表或元组，
表示向量的元素；如果只提供维度而不提供元素，要选择合理的默认行为。
若维度类型不正确或为负数应抛出合适的异常；若维度与元素个数不一致也应抛出异常。

**实现约定**：
- 默认值取**全 0 向量**：`Vector(2)` → `(0, 0)`，这是最常用也最不意外的默认行为；
- 维度必须是真正的 `int`（`bool` 虽是其子类，但按题意不算维度），否则 `TypeError`；
- 维度为负，或元素个数与维度不一致，抛 `ValueError`；
- 元素必须是 list 或 tuple，且每个元素都是 int/float，否则抛 `TypeError`；
- 内部把元素**拷贝成元组**保存：既保证向量不会被外部列表的后续修改影响，也让向量天然不可变、便于比较。'''))

HW.append(("md", '''### 2. 维度和元素应是类属性还是实例属性？

**结论：都应该设计为实例属性**，即在 `__init__` 中写 `self.dim` 和 `self.elements`，而不是放在类体中。

理由：
1. **每个向量都有自己独立的维度与坐标**：`Vector(2, (1, 2))` 和 `Vector(3, (7, 8, 9))` 的 `dim` 不同。
   类属性在类上只有一份值，无法同时表示不同实例的不同状态。
2. **类属性会被所有实例共享**：如果把元素列表定义成类属性（例如 `coords = []`），
   所有实例就会指向同一个列表，修改一个实例会"串改"其它实例，这是典型的别名 bug。
3. **正确性依赖构造时校验**：`__init__` 中的类型/长度检查保证"`dim` 与 `elements` 长度一致"这一不变式，
   这只有在每个实例各自保存 `self.dim`/`self.elements` 时才成立。
4. 类属性并非没有用处：它适合保存所有实例共享的**常量**（例如默认元素 `DEFAULT_ELEMENT = 0`），
   但**可变状态**（dim、elements）必须放在实例上。

下面的"第 2 题演示"代码单元会对比"类属性被共享"和"实例属性彼此独立"，并检查 `Vector` 的 `dim`/`elements`
确实保存在实例字典里，而不是类字典里。'''))

HW.append(("md", '''### 3. 比较运算符

**题意要点**：实现 `==`、`<`、`<=`、`>`、`>=`。两个 `Vector` 对象坐标相同则相等；
否则按 Python 元组的**字典序**比较：先比较第一个坐标，再比较第二个，依此类推；
例如二维向量 `(2, 4)` 小于 `(2, 5)`。**比较维度不同的两个向量时，应抛出异常**。

**实现思路**：
- 先比较 `dim`：不同则抛 `ValueError`（题目要求"比较维度不同的两个向量时抛出异常"，对 `==` 同样适用）；
- 其余交给元组自带的字典序比较（`self.elements < other.elements`），天然满足"先第一个、再第二个……"；
- 与非 `Vector` 对象比较时返回 `NotImplemented`：`==` 得到 `False`、`<` 由 Python 抛出 `TypeError`，
  这符合 Python 的运算符惯例。'''))

HW.append(("md", '''### 4. `Vector.dot`

**题意要点**：接收另一个 `Vector` 对象，返回两向量的内积；若参数类型不正确或维度不一致，应抛出合适的异常。

**实现思路**：参数不是 `Vector` → `TypeError`；维度不同 → `ValueError`；
其余用 `zip` 把对应坐标相乘后求和（内积定义 $\\sum_i a_i b_i$）。'''))

HW.append(("md", '''### 5. 乘法运算符

**题意要点**：
- 标量**左乘或右乘**（如 `2 * v` 和 `v * 2`）返回一个各元素都乘以该标量的**新** `Vector`；
- 两个 `Vector` 相乘（`v * w`）时，对应位置的元素逐一相乘，结果仍是**新** `Vector`，
  例如 `Vector(2, (2, 3)) * Vector(2, (4, 5))` 的元素为 `(8, 15)`；
- 两个向量维度不一致时抛出合适的异常。

**实现思路**：
- `__mul__` 分三种情况：另一个是 `Vector`（检查维度后逐元素相乘）、是数值标量（逐元素乘）、其它类型（`TypeError`）；
- `2 * v` 时 Python 先尝试 `int.__mul__(v)`，它返回 `NotImplemented`，于是回落到 `Vector.__rmul__(2)`，
  所以 `__mul__` 和 `__rmul__` 都要实现；
- 两个方法都返回**新的** `Vector`，不修改 `self` 或 `other`，保证运算无副作用。'''))

HW.append(("md", '''### `Vector` 类的完整实现（覆盖第 1、3、4、5 题）

上面五点是设计说明。由于第 1、3、4、5 题都是在扩展同一个类，下面用一个代码单元给出**完整**的
`Vector` 类（构造 + 比较 + 内积 + 乘法），随后按小问分别做测试。'''))

HW.append(("code", '''class Vector:
    """d 维向量：dim 为维度（非负整数），elements 为长度 dim 的坐标元组。"""

    def __init__(self, dim, elements=None):
        if not isinstance(dim, int) or isinstance(dim, bool):
            raise TypeError(f"维度必须是 int，收到 {type(dim).__name__}")
        if dim < 0:
            raise ValueError(f"维度必须是非负整数，收到 {dim}")
        if elements is None:
            elements = [0] * dim              # 默认：全 0 向量
        if not isinstance(elements, (list, tuple)):
            raise TypeError(f"元素必须是 list 或 tuple，收到 {type(elements).__name__}")
        if len(elements) != dim:
            raise ValueError(f"维度 {dim} 与元素个数 {len(elements)} 不一致")
        checked = []
        for x in elements:
            if not _is_num(x):
                raise TypeError(f"元素必须是 int 或 float，收到 {type(x).__name__}")
            checked.append(x)
        self.dim = dim                        # 实例属性
        self.elements = tuple(checked)        # 实例属性；拷贝成元组，避免外部列表影响

    def __repr__(self):
        return f"Vector({self.dim}, {self.elements})"

    # ---------------- 比较运算符 ----------------
    def _check_dims(self, other):
        """两个 Vector 维度不同时抛出 ValueError。"""
        if self.dim != other.dim:
            raise ValueError(f"维度不一致：{self.dim} vs {other.dim}")

    def __eq__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        self._check_dims(other)
        return self.elements == other.elements

    def __lt__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        self._check_dims(other)
        return self.elements < other.elements

    def __le__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        self._check_dims(other)
        return self.elements <= other.elements

    def __gt__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        self._check_dims(other)
        return self.elements > other.elements

    def __ge__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        self._check_dims(other)
        return self.elements >= other.elements

    # ---------------- 内积 ----------------
    def dot(self, other):
        if not isinstance(other, Vector):
            raise TypeError(f"dot 的参数必须是 Vector，收到 {type(other).__name__}")
        if self.dim != other.dim:
            raise ValueError(f"维度不一致：{self.dim} vs {other.dim}")
        return sum(a * b for a, b in zip(self.elements, other.elements))

    # ---------------- 乘法 ----------------
    def __mul__(self, other):
        if isinstance(other, Vector):
            if self.dim != other.dim:
                raise ValueError(f"维度不一致：{self.dim} vs {other.dim}")
            return Vector(self.dim, [a * b for a, b in zip(self.elements, other.elements)])
        if _is_num(other):
            return Vector(self.dim, [a * other for a in self.elements])
        raise TypeError(f"Vector 只能与 Vector 或数值相乘，收到 {type(other).__name__}")

    def __rmul__(self, other):
        if _is_num(other):
            return Vector(self.dim, [other * a for a in self.elements])
        raise TypeError(f"数值只能与 Vector 相乘，收到 {type(other).__name__}")


print("Vector 类定义完成：", Vector)
v = Vector(2, (4, 5))
print("v =", v, "| v.dim =", v.dim, "| v.elements =", v.elements)
print("Vector(2) 默认（全 0 向量） =", Vector(2))
print("v 是 Vector 的实例:", isinstance(v, Vector))'''))

HW.append(("md", '''### 第 1 题测试：构造、默认值与异常'''))

HW.append(("code", '''print("正常构造：")
print("  Vector(3)             =", Vector(3))
print("  Vector(0)             =", Vector(0))
print("  Vector(2, [1, 2])     =", Vector(2, [1, 2]))
print("  Vector(2, (1.5, 2.5)) =", Vector(2, (1.5, 2.5)))
print("  Vector(3) 的元素全为 0:", Vector(3).elements == (0, 0, 0))
print()
print("非法构造（应抛出异常）：")
show_error("Vector(-1)", lambda: Vector(-1))
show_error("Vector(2.0)", lambda: Vector(2.0))
show_error("Vector('2')", lambda: Vector("2"))
show_error("Vector(2, (1, 2, 3))", lambda: Vector(2, (1, 2, 3)))
show_error("Vector(2, (1,))", lambda: Vector(2, (1,)))
show_error("Vector(2, 'ab')", lambda: Vector(2, "ab"))
show_error("Vector(2, (1, 'a'))", lambda: Vector(2, (1, "a")))'''))

HW.append(("md", '''### 第 2 题演示：类属性被共享 vs 实例属性独立'''))

HW.append(("code", '''print("【对比 1】类属性被所有实例共享（错误示范）")


class SharedCoords:
    coords = [0, 0]          # 类属性：所有实例共用同一个列表


s1, s2 = SharedCoords(), SharedCoords()
s1.coords[0] = 99
print("  s1.coords =", s1.coords, "| s2.coords =", s2.coords, "→ s2 也被改到了")
print()
print("【对比 2】实例属性彼此独立（Vector 采用的做法）")


class OwnCoords:
    def __init__(self):
        self.coords = [0, 0]  # 每个实例各自创建一份


o1, o2 = OwnCoords(), OwnCoords()
o1.coords[0] = 99
print("  o1.coords =", o1.coords, "| o2.coords =", o2.coords, "→ o2 未受影响")
print()
print("【检查 Vector 的 dim / elements 属于实例而不是类】")
v1, v2 = Vector(2, (1, 2)), Vector(2, (3, 4))
print("  v1 =", v1, "| v2 =", v2, "| v1 和 v2 是不同对象:", v1 is not v2)
print("  'dim' 在 Vector 类字典中吗？     ", "dim" in vars(Vector))
print("  'elements' 在 Vector 类字典中吗？", "elements" in vars(Vector))
print("  'dim' 在实例 v1.__dict__ 中吗？      ", "dim" in vars(v1))
print("  'elements' 在实例 v1.__dict__ 中吗？ ", "elements" in vars(v1))
print()
print("【拷贝保护】外部列表被修改不影响已构造的向量")
raw = [5, 6]
v3 = Vector(2, raw)
raw[0] = 999
print("  raw 改为", raw, "后 v3 =", v3, "（向量内部是拷贝，不受影响）")'''))

HW.append(("md", '''### 第 3 题测试：比较运算符'''))

HW.append(("code", '''a = Vector(2, (2, 4))
b = Vector(2, (2, 5))
print("a =", a, "| b =", b)
print("a == b :", a == b, "（期望 False）")
print("a <  b :", a < b, "（期望 True：第一个坐标相同，再比第二个 4 < 5）")
print("a <= b :", a <= b, "（期望 True）")
print("a >  b :", a > b, "（期望 False）")
print("a >= b :", a >= b, "（期望 False）")
print()
print("相等判定：")
print("  Vector(2, (1, 2)) == Vector(2, (1, 2)) :", Vector(2, (1, 2)) == Vector(2, (1, 2)), "（期望 True）")
print("  Vector(2, (1, 2)) == Vector(2, (1, 3)) :", Vector(2, (1, 2)) == Vector(2, (1, 3)), "（期望 False）")
print()
print("字典序：先比较第一个坐标，再比较第二个")
print("  Vector(2, (1, 9)) < Vector(2, (2, 0)) :", Vector(2, (1, 9)) < Vector(2, (2, 0)), "（期望 True）")
print("  Vector(3, (1, 2, 3)) < Vector(3, (1, 2, 4)) :", Vector(3, (1, 2, 3)) < Vector(3, (1, 2, 4)), "（期望 True）")
print()
print("维度不同的比较（应抛出 ValueError）：")
show_error("Vector(2,(1,2)) == Vector(3,(1,2,3))", lambda: Vector(2, (1, 2)) == Vector(3, (1, 2, 3)))
show_error("Vector(2,(1,2)) <  Vector(3,(1,2,3))", lambda: Vector(2, (1, 2)) < Vector(3, (1, 2, 3)))
show_error("Vector(2,(1,2)) >= Vector(3,(1,2,3))", lambda: Vector(2, (1, 2)) >= Vector(3, (1, 2, 3)))
print()
print("与普通数值比较（按 Python 惯例）：")
print("  Vector(2, (1, 2)) == 5 :", Vector(2, (1, 2)) == 5)
show_error("Vector(2, (1, 2)) < 5", lambda: Vector(2, (1, 2)) < 5)'''))

HW.append(("md", '''### 第 4 题测试：`Vector.dot`'''))

HW.append(("code", '''a = Vector(2, (1, 2))
b = Vector(2, (3, 4))
print("a =", a, "| b =", b)
print("a.dot(b) =", a.dot(b), "期望 11（1*3 + 2*4）")
print("a.dot(b) == 11 :", a.dot(b) == 11)
print()
print("三维：", Vector(3, (1, 2, 3)).dot(Vector(3, (4, 5, 6))), "期望 32")
print("正交：", Vector(2, (1, 0)).dot(Vector(2, (0, 1))), "期望 0")
print("浮点：", Vector(2, (0.5, 2.0)).dot(Vector(2, (4, 0.5))), "期望 3.0（0.5*4 + 2.0*0.5 = 2 + 1）")
print()
print("错误输入（应抛出异常）：")
show_error("a.dot((3, 4))", lambda: a.dot((3, 4)))
show_error("a.dot(Vector(3, (1, 2, 3)))", lambda: a.dot(Vector(3, (1, 2, 3))))'''))

HW.append(("md", '''### 第 5 题测试：乘法运算符'''))

HW.append(("code", '''v = Vector(2, (1, 2))
w = Vector(2, (3, 4))
print("v =", v, "| w =", w)
print("2 * v =", 2 * v, "（期望 Vector(2, (2, 4))）")
print("v * 2 =", v * 2, "（期望 Vector(2, (2, 4))）")
print("2.5 * v =", 2.5 * v)
print("v * 2 == 2 * v :", v * 2 == 2 * v)
print()
print("v * w =", v * w, "（期望 Vector(2, (3, 8))：对应坐标逐项相乘）")
product = v * w
print("product 是新的 Vector：", isinstance(product, Vector),
      "| 是 v 本身吗：", product is v,
      "| 是 w 本身吗：", product is w)
print("题目例子：Vector(2, (2, 3)) * Vector(2, (4, 5)) =",
      Vector(2, (2, 3)) * Vector(2, (4, 5)), "（期望 (8, 15)）")
print()
print("运算不修改原对象：v =", v, "| w =", w)
print()
print("错误输入（应抛出异常）：")
show_error("Vector(2,(1,2)) * Vector(3,(1,2,3))", lambda: Vector(2, (1, 2)) * Vector(3, (1, 2, 3)))
show_error("v * (1, 2)", lambda: v * (1, 2))
show_error("v * 'x'", lambda: v * "x")
show_error("'x' * v", lambda: "x" * v)'''))

# ============================================================ 小结
HW.append(("md", '''## 小结

| 部分 | 内容 | 函数 / 类 | 关键点 |
|---|---|---|---|
| A | 身份记录 | — | `STUDENT_ID = 20244080305`；输出含 Conda 环境 `exp01`、学号、机器指纹、RUN_ID |
| B1 | 字符串的乐趣 | `is_palindrome` | 只保留字母数字并转小写，双向指针比较；忽略空格/标点/大小写 |
| B2 | 字符串的乐趣 | `is_abecedarian` | 忽略空格、允许重复；单循环比较相邻字母 |
| B3 | 字符串的乐趣 | `remove_vowels` | 删除 a e i o u（同时处理大写），其余字符原样保留 |
| C1 | 列表的乐趣 | `list_reverse` | 非 list 抛 `TypeError`；返回反转副本 `lst[::-1]` |
| C2 | 列表的乐趣 | `is_sorted` | 单次遍历比较相邻元素，O(n)；适用任意可索引序列 |
| D1 | 作为向量的元组 | `vec_scalar_mult` | 类型检查（`TypeError`），返回等长新元组 |
| D2 | 作为向量的元组 | `vec_inner_product` | 非元组 → `TypeError`，长度不符 → `ValueError`，返回 float |
| D3 | 作为向量的元组 | `check_valid_mx` | 只返回 True/False 不抛异常；空矩阵 `()` 约定为无效 |
| D4 | 作为向量的元组 | `mx_vec_mult` | 先调用 `check_valid_mx`；类型错误 `TypeError`，维度不符 `ValueError` |
| E1 | 更多向量的乐趣 | `Vector.__init__` | 默认全 0 向量；非法维度/元素个数不符抛异常 |
| E2 | 更多向量的乐趣 | 类属性 vs 实例属性 | 维度与元素是**实例属性**，理由见第 2 题 |
| E3 | 更多向量的乐趣 | `== < <= > >=` | 维度不同抛 `ValueError`；其余按元组字典序比较 |
| E4 | 更多向量的乐趣 | `Vector.dot` | 类型/维度检查；返回内积 |
| E5 | 更多向量的乐趣 | `__mul__` / `__rmul__` | 标量与向量逐元素相乘，返回新 `Vector` |
| F | 提交补充说明 | — | 第 2 个代码单元含独立一行 `# bonjour` |

**运行环境**：Python 3.12（conda 环境 `exp01`），只使用标准库；提交前已重启内核、
从上到下顺序执行全部单元格，全部输出为真实运行结果，无报错。'''))

path = os.path.join(HW02_DIR, f"{STUDENT_ID}_{NAME}_hw02.ipynb")
write_nb(path, HW)

# 交付要求（老师/本人确认）：Markdown 只保留大标题，题目编号与关键结果写进代码注释。
# lean_notebooks.lean() 做这件事，并且是幂等的，可以重复调用。
import lean_notebooks  # noqa: E402  (same directory as this script)

lean_notebooks.lean(path)
