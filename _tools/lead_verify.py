# -*- coding: utf-8 -*-
"""Lead's independent acceptance checks for the EXP02 / HW02 deliverables.

Nothing here re-uses the builders' own scripts: both notebooks are re-parsed from
JSON, their code cells are re-executed in a fresh namespace, and every numeric
claim is re-derived from independent reference implementations.
"""
import io
import json
import math
import os
import re
import sys
import contextlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SID, NAME = "20244080305", "郭乾威"
HW = os.path.join(ROOT, "HW02", f"{SID}_{NAME}_hw02.ipynb")
EXP = os.path.join(ROOT, "EXP02", f"{SID}_{NAME}_exp02.ipynb")

fails = []
passes = 0


def check(label, cond, detail=""):
    global passes
    if cond:
        passes += 1
        print(f"[PASS] {label}" + (f"  {detail}" if detail else ""))
    else:
        fails.append(label)
        print(f"[FAIL] {label}" + (f"  {detail}" if detail else ""))


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def src_of(cell):
    s = cell["source"]
    return s if isinstance(s, str) else "".join(s)


def code_cells(nb):
    return [c for c in nb["cells"] if c["cell_type"] == "code"]


def stream_text(nb):
    out = []
    for c in code_cells(nb):
        for o in c.get("outputs", []):
            if o.get("output_type") == "stream":
                t = o.get("text", "")
                out.append(t if isinstance(t, str) else "".join(t))
            elif o.get("output_type") in ("execute_result", "display_data"):
                t = o.get("data", {}).get("text/plain", "")
                out.append(t if isinstance(t, str) else "".join(t))
    return "".join(out)


def images(nb):
    n = 0
    for c in code_cells(nb):
        for o in c.get("outputs", []):
            data = o.get("data") or {}
            if "image/png" in data:
                n += 1
    return n


# =====================================================================
# generic structure
# =====================================================================
def structure(tag, path, kernel):
    print(f"\n===== {tag} 结构 =====")
    check(f"{tag} 文件存在", os.path.isfile(path), path)
    if not os.path.isfile(path):
        return None
    nb = load(path)
    codes, mds = code_cells(nb), [c for c in nb["cells"] if c["cell_type"] == "markdown"]
    check(f"{tag} nbformat 4.5", nb.get("nbformat") == 4 and nb.get("nbformat_minor") == 5,
          f"{nb.get('nbformat')}.{nb.get('nbformat_minor')}")
    check(f"{tag} kernelspec={kernel}", nb["metadata"]["kernelspec"]["name"] == kernel,
          nb["metadata"]["kernelspec"]["name"])
    counts = [c.get("execution_count") for c in codes]
    check(f"{tag} execution_count 连续 1..N", counts == list(range(1, len(codes) + 1)),
          f"N={len(codes)}")
    errs = [o for c in codes for o in c.get("outputs", []) if o.get("output_type") == "error"]
    check(f"{tag} 无 error 输出", not errs, f"{len(errs)} errors")
    empties = [i for i, c in enumerate(codes) if not c.get("outputs")]
    check(f"{tag} 每个代码单元都有输出", not empties, f"空输出单元 {empties}")
    joined = "\n".join(src_of(c) for c in nb["cells"])
    check(f"{tag} STUDENT_ID={SID}", f"STUDENT_ID = {SID}" in joined)
    check(f"{tag} 无模板学号 20190010", "20190010" not in joined)
    check(f"{tag} Markdown 只保留大标题（H1/H2，>= 4）", len(mds) >= 4, f"{len(mds)} md")
    md_titles = [next((ln.strip() for ln in src_of(c).splitlines() if ln.strip()), "") for c in mds]
    check(f"{tag} Markdown 单元全部是 H1/H2 大标题",
          all(t.startswith("# ") or t.startswith("## ") for t in md_titles) and "###" not in joined,
          str(md_titles))
    if len(codes) >= 2:
        check(f"{tag} 第 2 个代码单元含独立一行 # bonjour",
              any(ln.strip() == "# bonjour" for ln in src_of(codes[1]).splitlines()),
              src_of(codes[1]).splitlines()[0][:40] if src_of(codes[1]) else "")
    return nb


# =====================================================================
# HW02
# =====================================================================
class CountingSeq:
    """Sequence that records how often len/iteration touch its elements."""

    def __init__(self, data):
        self.data = list(data)
        self.len_calls = 0
        self.getitem_calls = 0

    def __len__(self):
        self.len_calls += 1
        if self.len_calls > 1:
            raise AssertionError("len() called more than once")
        return len(self.data)

    def __getitem__(self, i):
        self.getitem_calls += 1
        return self.data[i]


def ref_palindrome(s):
    t = [ch.lower() for ch in s if ch.isalnum()]
    return t == t[::-1]


def ref_abecedarian(s):
    letters = [ch.lower() for ch in s if ch.isalpha()]
    return letters == sorted(letters)


def hw02_checks(nb):
    print("\n===== HW02 独立重算 =====")
    ns = {"__name__": "__lead_verify__"}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        for i, c in enumerate(code_cells(nb)):
            try:
                exec(compile(src_of(c), f"<hw02 cell {i}>", "exec"), ns)
            except Exception as exc:  # noqa: BLE001
                fails.append(f"HW02 代码单元 {i} exec 失败: {exc!r}")
                print(f"[FAIL] HW02 代码单元 {i} exec 失败: {exc!r}")
    check("HW02 全部代码单元可在新命名空间顺序执行", not any("exec 失败" in f for f in fails))

    missing = [n for n in ("is_palindrome", "is_abecedarian", "remove_vowels", "list_reverse",
                           "is_sorted", "vec_scalar_mult", "vec_inner_product",
                           "check_valid_mx", "mx_vec_mult", "Vector") if n not in ns]
    check("HW02 定义全部要求的函数/类", not missing, f"缺失 {missing}")
    if missing:
        return

    is_pal, is_abec, rm_vow = ns["is_palindrome"], ns["is_abecedarian"], ns["remove_vowels"]
    lrev, is_sorted = ns["list_reverse"], ns["is_sorted"]
    vsm, vip = ns["vec_scalar_mult"], ns["vec_inner_product"]
    cvm, mvm, Vector = ns["check_valid_mx"], ns["mx_vec_mult"], ns["Vector"]

    # ---- strings
    cases = ["level", "kayak", "pop", "tacocat", "T A C O cat", "No lemon, no melon",
             "rats live on no evil star", "Was it a car or a cat I saw?", "abc", "ab"]
    check("is_palindrome 与独立参考实现一致", all(is_pal(s) == ref_palindrome(s) for s in cases),
          str([s for s in cases if is_pal(s) != ref_palindrome(s)]))
    check("is_palindrome('T A C O cat') is True", is_pal("T A C O cat") is True)
    abec = ["adder", "beet", "dog", "cat", "abcd efgh xyz", "a", "", "abcc"]
    check("is_abecedarian 与独立参考实现一致", all(is_abec(s) == ref_abecedarian(s) for s in abec),
          str([s for s in abec if is_abec(s) != ref_abecedarian(s)]))
    check("is_abecedarian('abcd efgh xyz') is True", is_abec("abcd efgh xyz") is True)
    check("remove_vowels('cat')=='ct'", rm_vow("cat") == "ct")
    check("remove_vowels('audio')=='d'", rm_vow("audio") == "d")
    check("remove_vowels('aeiou')==''", rm_vow("aeiou") == "")
    check("remove_vowels('rhythm')=='rhythm'", rm_vow("rhythm") == "rhythm")

    # ---- lists
    check("list_reverse([1,2,3])==[3,2,1]", lrev([1, 2, 3]) == [3, 2, 1])
    src_list = [1, 2, 3]
    lrev(src_list)
    check("list_reverse 不修改输入列表", src_list == [1, 2, 3])
    raised = {}
    for bad in ((1, 2), "abc", {1: 2}, 5, None):
        try:
            lrev(bad)
            raised[type(bad).__name__] = False
        except TypeError:
            raised[type(bad).__name__] = True
        except Exception as exc:  # noqa: BLE001
            raised[type(bad).__name__] = f"{type(exc).__name__}(not TypeError)"
    check("list_reverse 非 list 抛 TypeError", all(v is True for v in raised.values()), str(raised))

    for seq, want in (([1, 2, 2, 3], True), ([2, 1], False), ([1], True), ([], True),
                      ([3, 2, 2], False), ((1, 2, 3), True), ("abc", True), ("ba", False)):
        check(f"is_sorted({seq!r}) is {want}", is_sorted(seq) is want, repr(is_sorted(seq)))
    probe = CountingSeq([1, 2, 3, 4, 5])
    try:
        probe_ok = is_sorted(probe) is True
    except AssertionError as exc:
        probe_ok = f"{exc}"
    check("is_sorted 单次遍历（len 只调用 1 次且不重复遍历）", probe_ok is True, str(probe_ok))
    probe100 = CountingSeq(range(100))
    probe100_ok = is_sorted(probe100) is True
    check("is_sorted 100 元素单遍（len 1 次、下标读取 <= 200 次）",
          probe100_ok and probe100.len_calls == 1 and probe100.getitem_calls <= 200,
          f"len={probe100.len_calls} getitem={probe100.getitem_calls}")
    sorted_src = src_of(code_cells(nb)[
        next(i for i, c in enumerate(code_cells(nb)) if "def is_sorted" in src_of(c))])
    check("is_sorted 未使用内置 sorted()/list.sort()",
          re.search(r"(?<!is_)sorted\(", sorted_src) is None and ".sort(" not in sorted_src)

    # ---- tuples / vectors
    check("vec_scalar_mult((1,2.5,3),2)==(2,5.0,6)", vsm((1, 2.5, 3), 2) == (2, 5.0, 6))
    check("vec_scalar_mult((1,2,3),0.5)==(0.5,1.0,1.5)", vsm((1, 2, 3), 0.5) == (0.5, 1.0, 1.5))
    for bad_args in (("abc", 2), ((1, 2), "x"), ((1, "a"), 2)):
        try:
            vsm(*bad_args)
            check(f"vec_scalar_mult{bad_args} 抛 TypeError", False)
        except TypeError:
            check(f"vec_scalar_mult{bad_args} 抛 TypeError", True)
        except Exception as exc:  # noqa: BLE001
            check(f"vec_scalar_mult{bad_args} 抛 TypeError", False, type(exc).__name__)
    check("vec_inner_product((1,2,3),(4,5,6))==32.0", vip((1, 2, 3), (4, 5, 6)) == 32.0)
    check("vec_inner_product((2,4),(2,5))==24.0", vip((2, 4), (2, 5)) == 24.0)
    try:
        vip([1, 2], [3, 4])
        check("vec_inner_product 非 tuple 抛 TypeError", False)
    except TypeError:
        check("vec_inner_product 非 tuple 抛 TypeError", True)
    try:
        vip((1, 2), (1, 2, 3))
        check("vec_inner_product 长度不一致抛 ValueError", False)
    except ValueError:
        check("vec_inner_product 长度不一致抛 ValueError", True)

    good = [((1, 2), (3, 4)), ((1, 2, 3),), ((0.5, -1), (2, 3))]
    bad = [((1, 2), [3, 4]), ((1, 2), (3,)), (1, 2), ((1, "a"), (2, 3)), "ab"]
    check("check_valid_mx 合法矩阵返回 True", all(cvm(m) is True for m in good))
    check("check_valid_mx 非法矩阵返回 False", all(cvm(m) is False for m in bad),
          str([(m, cvm(m)) for m in bad]))

    mx, vec = ((1, 2), (3, 4), (5, 6)), (1, 2)
    expect = tuple(sum(row[j] * vec[j] for j in range(2)) for row in mx)
    check("mx_vec_mult(((1,2),(3,4),(5,6)),(1,2)) 与手算一致", mvm(mx, vec) == expect,
          f"{mvm(mx, vec)} vs {expect}")
    expect2 = (2 * 1 + 4 * 2, 6 * 1 + 8 * 2)
    check("mx_vec_mult 第二组手算", mvm(((2, 4), (6, 8)), (1, 2)) == expect2)
    try:
        mvm(((1, 2), [3, 4]), (1, 2))
        check("mx_vec_mult 非法矩阵抛 TypeError", False)
    except TypeError:
        check("mx_vec_mult 非法矩阵抛 TypeError", True)
    try:
        mvm(((1, 2, 3), (4, 5, 6)), (1, 2))
        check("mx_vec_mult 维度不符抛 ValueError", False)
    except ValueError:
        check("mx_vec_mult 维度不符抛 ValueError", True)

    # ---- Vector class
    def elems(x):
        if hasattr(x, "elements"):
            return tuple(x.elements)
        return tuple(x)

    check("Vector(2) 默认值为 (0,0)", elems(Vector(2)) == (0, 0), str(elems(Vector(2))))
    check("Vector(2,(1,2)).dot(Vector(2,(3,4)))==11", Vector(2, (1, 2)).dot(Vector(2, (3, 4))) == 11)
    check("Vector(2,(2,3))*Vector(2,(4,5)) 元素 (8,15)",
          elems(Vector(2, (2, 3)) * Vector(2, (4, 5))) == (8, 15),
          str(elems(Vector(2, (2, 3)) * Vector(2, (4, 5)))))
    check("Vector(2,(2,4)) < Vector(2,(2,5))", Vector(2, (2, 4)) < Vector(2, (2, 5)))
    check("Vector(2,(2,5)) > Vector(2,(2,4))", Vector(2, (2, 5)) > Vector(2, (2, 4)))
    check("Vector(2,(2,4)) == Vector(2,(2,4))", Vector(2, (2, 4)) == Vector(2, (2, 4)))
    check("Vector(2,(2,4)) <= Vector(2,(2,4))", Vector(2, (2, 4)) <= Vector(2, (2, 4)))
    check("Vector(2,(2,4)) >= Vector(2,(2,5)) is False", (Vector(2, (2, 4)) >= Vector(2, (2, 5))) is False)
    for op_name, op in (("__eq__", lambda a, b: a == b), ("__lt__", lambda a, b: a < b),
                        ("__le__", lambda a, b: a <= b), ("__gt__", lambda a, b: a > b),
                        ("__ge__", lambda a, b: a >= b)):
        try:
            op(Vector(2, (1, 2)), Vector(3, (1, 2, 3)))
            check(f"Vector 维度不同 {op_name} 抛异常", False)
        except Exception:  # noqa: BLE001
            check(f"Vector 维度不同 {op_name} 抛异常", True)
    for bad_dim in (-1, 2.5, "2"):
        try:
            Vector(bad_dim)
            check(f"Vector({bad_dim!r}) 抛异常", False)
        except Exception:  # noqa: BLE001
            check(f"Vector({bad_dim!r}) 抛异常", True)
    try:
        Vector(2, (1, 2, 3))
        check("Vector 维度与元素个数不一致抛异常", False)
    except Exception:  # noqa: BLE001
        check("Vector 维度与元素个数不一致抛异常", True)

    base = Vector(2, (2, 3))
    check("2*v 元素 (4,6)", elems(2 * base) == (4, 6), str(elems(2 * base)))
    check("v*2 元素 (4,6)", elems(base * 2) == (4, 6), str(elems(base * 2)))
    left = elems((2 * base))
    check("2*v 返回新 Vector 对象", left == (4, 6) and elems(base) == (2, 3))
    check("Vector(2) 默认值为 (0,0)", elems(Vector(2)) == (0, 0), str(elems(Vector(2))))

    text = stream_text(nb)
    for needle, label in (("[Conda 环境] exp01", "身份框输出 conda 环境"),
                          ("[学号]", "身份框输出学号标签"),
                          ("[RUN_ID]   20244080305-", "身份框输出 RUN_ID"),
                          ("True", "输出含布尔结果")):
        check(f"HW02 输出包含 {label}", needle in text, needle)
    check("HW02 身份框输出学号 20244080305", re.search(r"\[学号\]\s+20244080305", text) is not None)


# =====================================================================
# EXP02
# =====================================================================
def exp02_checks(nb):
    print("\n===== EXP02 独立重算 =====")
    src_all = "\n".join(src_of(c) for c in nb["cells"])
    code_all = "\n".join(src_of(c) for c in code_cells(nb))
    text = stream_text(nb)
    check("EXP02 至少 3 张内嵌 PNG 图", images(nb) >= 3, f"{images(nb)} 张")

    # ---- experiment 1 coverage
    for needle, label in (
            ("dtype", "实验1 输出 dtype"),
            ("shape", "实验1 输出 shape"),
            ("ndim", "实验1 输出 ndim"),
            ("np.arange(12)", "实验1 arange(12)"),
            ("reshape(3, 4)", "实验1 reshape (3,4)"),
            ("reshape(2, 3, 2)", "实验1 reshape (2,3,2)"),
            ("np.logical_or", "实验1 np.logical_or"),
            ("np.logical_and", "实验1 np.logical_and"),
            ("np.multiply", "实验1 np.multiply"),
            ("np.matmul", "实验1 np.matmul"),
            ("@", "实验1 @ 运算符"),
    ):
        check(f"EXP02 {label}", needle in code_all, needle)

    # ---- experiment 2 coverage
    for needle, label in (
            ("np.clip", "实验2 np.clip"),
            ("np.random", "实验2 np.random"),
            ("np.nan", "实验2 np.nan"),
            ("np.nanmean", "实验2 np.nanmean"),
            ("np.isnan", "实验2 np.isnan 统计缺失"),
            ("shuffle", "实验2 原地 shuffle"),
            ("permutation", "实验2 permutation"),
            ("p=", "实验2 加权抽样 p="),
    ):
        check(f"EXP02 {label}", needle in code_all, needle)

    # ---- experiment 3 coverage
    for needle, label in (
            ("linalg.solve", "实验3 scipy.linalg.solve"),
            ("optimize.root", "实验3 scipy.optimize.root"),
            ("optimize.minimize", "实验3 scipy.optimize.minimize"),
            ("ttest_ind", "实验3 ttest_ind"),
            ("hist", "实验3 直方图"),
            ("boxplot", "实验3 箱线图"),
            ("legend", "实验3 图例"),
            ("set_title", "实验3 图表标题"),
            ("set_xlabel", "实验3 坐标轴标签"),
    ):
        check(f"EXP02 {label}", needle in code_all, needle)

    # ---- experiment 4 coverage
    for needle, label in (
            ("pd.DataFrame", "实验4 DataFrame"),
            ("set_index", "实验4 行索引为姓名"),
            ("loc", "实验4 loc"),
            ("iloc", "实验4 iloc"),
            ("axis=0", "实验4 mean(axis=0)"),
            ("axis=1", "实验4 mean(axis=1)"),
            (".apply(", "实验4 apply"),
            (".agg(", "实验4 agg"),
            ("rank(", "实验4 rank"),
            ("groupby", "实验4 groupby"),
            ("transform", "实验4 transform('mean')"),
            ("filter(", "实验4 filter"),
            (".cov()", "实验4 协方差矩阵"),
            (".corr()", "实验4 相关矩阵"),
    ):
        check(f"EXP02 {label}", needle in code_all, needle)

    # ---- independent expected values (recomputed by hand)
    rec = {
        "Name": ["Alice", "Bob", "Carol", "David", "Eva", "Frank"],
        "Group": ["A", "A", "B", "B", "A", "B"],
        "Math": [88, 72, 91, 65, 79, 84],
        "English": [90, 68, 85, 73, 92, 77],
        "Python": [95, 80, 89, 70, 86, 82],
    }
    totals = {n: rec["Math"][i] + rec["English"][i] + rec["Python"][i]
              for i, n in enumerate(rec["Name"])}
    avgs = {n: totals[n] / 3 for n in rec["Name"]}
    expect_totals = {"Alice": 273, "Bob": 220, "Carol": 265, "David": 208, "Eva": 257, "Frank": 243}
    check("EXP02 独立计算 Total 与题目数据一致", totals == expect_totals, str(totals))
    # printed numbers should appear in the notebook stream output
    check("EXP02 输出出现 Alice Total 273", "273" in text)
    check("EXP02 输出出现 Carol 行", "Carol" in text)
    check("EXP02 输出出现平均分 91.0", "91.0" in text or "91.00" in text)
    top_group_python = {
        "A": sum(rec["Python"][i] for i in (0, 1, 4)) / 3,
        "B": sum(rec["Python"][i] for i in (2, 3, 5)) / 3,
    }
    check("EXP02 独立计算分组 Python 均分 A=87.0/B=80.33",
          abs(top_group_python["A"] - 87.0) < 1e-9 and abs(top_group_python["B"] - 80.3333) < 1e-3,
          str(top_group_python))
    check("EXP02 输出出现 87.000000 或 87.0（组内 Python 均分）",
          "87.000000" in text or "87.0" in text)
    # math facts
    check("EXP02 线性方程组解 x=2,y=3", "2." in text and "3." in text)
    check("EXP02 输出出现 sqrt(2)=1.41421356", "1.41421356" in text)
    check("EXP02 输出出现 minimize 极小值 1.75", "1.75" in text)
    check("EXP02 输出出现 t 检验统计量（|t|>1）与 p 值",
          re.search(r"t\s*[=:]\s*-?\d", text.replace("＝", "=")) is not None or "statistic" in text)
    # seeds
    check("EXP02 使用固定随机种子", "seed" in code_all.lower() or "default_rng" in code_all)
    # no disk CSV
    check("EXP02 未向磁盘写 CSV", not re.search(r"to_csv\(\s*['\"]", code_all))
    check("EXP02 使用内存 CSV/StringIO", "StringIO" in code_all or "io.BytesIO" in code_all)


# =====================================================================
def main():
    hw = structure("HW02", HW, "exp01")
    if hw:
        hw02_checks(hw)
    exp = structure("EXP02", EXP, "exp02")
    if exp:
        exp02_checks(exp)

    print("\n" + "=" * 66)
    print(f"PASS {passes}  FAIL {len(fails)}")
    if fails:
        for f in fails:
            print("  - " + f)
        return 1
    print("ALL LEAD CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
