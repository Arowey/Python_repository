# -*- coding: utf-8 -*-
"""Independent checks for HW04.

Two parts:
1. Notebook structure: cell counts, continuous execution_count, no error output.
2. Content: re-implement the 12 regex tasks with different patterns and compare
   against the notebook's printed outputs; re-parse the saved Wikipedia HTML
   snapshots with a different traversal and compare row names.
"""
import glob
import json
import os
import re
import sys

from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_PATH = os.path.join(ROOT, "HW04", "20244080305_郭乾威_hw04.ipynb")
PAGES = os.path.join(ROOT, "_tools", "tmp", "pages")

failures = []


def check(label, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {label}" + (f"  ({detail})" if detail and not ok else ""))
    if not ok:
        failures.append(label)


with open(NB_PATH, encoding="utf-8") as fh:
    nb = json.load(fh)

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
md_cells = [c for c in nb["cells"] if c["cell_type"] == "markdown"]
check("代码单元 20 个", len(code_cells) == 20, str(len(code_cells)))
check("Markdown 单元 3 个", len(md_cells) == 3, str(len(md_cells)))

counts = [c.get("execution_count") for c in code_cells]
check("execution_count 从 1 连续递增", counts == list(range(1, len(code_cells) + 1)), str(counts))

errors = [o for c in code_cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
check("没有 error 输出", not errors, str(len(errors)))

texts = []
for c in code_cells:
    for o in c.get("outputs", []):
        if o.get("output_type") == "stream":
            texts.append("".join(o["text"]))
ALL = "\n".join(texts)

check("第一部分 12/12 通过", "第一部分共 12 题，通过 12 / 12 题" in ALL)

# ---------------------------------------------------------------------
# 1) 12 道正则题：用与 Notebook 不同的写法独立重算
# ---------------------------------------------------------------------
print()
print("--- 正则题独立重算 ---")

nb_src = "\n".join("".join(c["source"]) for c in code_cells)
check("12 个函数都在 Notebook 里定义", all(f"def {name}(" in nb_src for name in [
    "is_letters_digits_only", "match_a_then_bs", "match_a_then_one_or_more_bs",
    "match_a_any_b", "strip_ip_leading_zeros", "swap_spaces_and_underscores",
    "convert_date", "words_starting_with_a_or_e", "abbreviate_road",
    "words_of_length_at_least_4", "remove_non_alphanumeric", "remove_parentheses"]))

# 独立实现（尽量换一种写法，避免照抄）
def t1(s):
    return bool(re.match(r"^[0-9A-Za-z]+$", s))

def t2(s):
    return bool(re.match(r"^a[b]*$", s))

def t3(s):
    return bool(re.match(r"^a[b]+$", s))

def t4(s):
    return bool(re.match(r"^a[\s\S]*b$", s))

def t5(ip):
    parts = []
    for seg in ip.split("."):
        parts.append(re.sub(r"^0+(?=[0-9])", "", seg))
    return ".".join(parts)

def t6(s):
    return "".join("_" if ch == " " else (" " if ch == "_" else ch) for ch in s)

def t7(s):
    def swap(m):
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return re.sub(r"(?<![0-9])([0-9]{4})-([0-9]{2})-([0-9]{2})(?![0-9])", swap, s)

def t8(s):
    return re.findall(r"(?<![A-Za-z])[aAeE][A-Za-z]*", s)

def t9(s):
    return re.sub(r"(?<![A-Za-z])Road(?![A-Za-z])", "Rd", s)

def t10(s):
    return re.findall(r"(?<![A-Za-z])[A-Za-z]{4,}(?![A-Za-z])", s)

def t11(s):
    return "".join(ch for ch in s if ch.isascii() and ch.isalnum())

def t12(s):
    return re.sub(r"[ \t]*\([^()]*\)", "", s).strip()

cases = [
    ("t1", t1, [("Python3", True), ("Python 3", False), ("数据分析2024", False), ("", False)]),
    ("t2", t2, [("a", True), ("abbb", True), ("", False), ("b", False)]),
    ("t3", t3, [("ab", True), ("a", False), ("abbbc", False)]),
    ("t4", t4, [("ab", True), ("a123b", True), ("abx", False)]),
    ("t5", t5, [("192.168.001.010", "192.168.1.10"), ("000.000.000.000", "0.0.0.0")]),
    ("t6", t6, [("hello world", "hello_world"), ("a b_c d", "a_b c_d")]),
    ("t7", t7, [("2024-05-01", "01-05-2024"), ("2024-5-1", "2024-5-1")]),
    ("t8", t8, [("An apple and an elephant", ["An", "apple", "and", "an", "elephant"])]),
    ("t9", t9, [("Broad Road", "Broad Rd")]),
    ("t10", t10, [("This is a simple test", ["This", "simple", "test"])]),
    ("t11", t11, [("Hello, World! 2024", "HelloWorld2024")]),
    ("t12", t12, [("example (.com)", "example"), ("github (.com)", "github")]),
]
for name, func, items in cases:
    ok = all(func(arg) == expected for arg, expected in items)
    check(f"独立实现 {name} 与用例一致", ok)

# Notebook 中打印的关键结果
for needle in ["'192.168.001.010'  ->  '192.168.1.10'",
               "'000.000.000.000'  ->  '0.0.0.0'",
               "'a b_c d'  ->  'a_b c_d'",
               "'2024-05-01'  ->  '01-05-2024'",
               "'Broad Street and Roadside Road'  ->  'Broad Street and Roadside Rd'",
               "'Hello, World! 2024 #Python'  ->  'HelloWorld2024Python'",
               "'stackoverflow (.com)'  ->  'stackoverflow'"]:
    check(f"输出包含 {needle}", needle in ALL)

# ---------------------------------------------------------------------
# 2) 抓取部分：用保存的 HTML 快照独立重算行名
# ---------------------------------------------------------------------
print()
print("--- 抓取部分独立重算（本地快照）---")

def independent_row_names(html):
    soup = BeautifulSoup(html, "html.parser")
    table = None
    for t in soup.select("table"):
        for text in t.find_all(string=re.compile(r"climate\s+data\s+for", re.I)):
            if text.find_parent("table") is t:
                table = t
                break
        if table is not None:
            break
    if table is None:
        return None
    names = []
    for row in table.select("tr"):
        cells = row.find_all(["th", "td"], recursive=False)
        data_cells = [c for c in cells if c.name == "td"]
        if not data_cells:
            continue                      # 标题行、月份表头行没有数据单元格
        header = row.find("th", attrs={"scope": "row"})
        if header is None:
            header = row.find("th")
            if header is None:
                continue
        value = re.sub(r"\s+", " ", header.get_text(" ", strip=True)).strip()
        if not value:
            continue
        if re.match(r"^(v\s*t\s*e\s+)?climate\s+data\s+for", value, re.I):
            continue
        if re.match(r"^sources?\s*[:：]", value, re.I):
            continue
        names.append(value)
    return names

snapshots = {
    "Harbin": "Harbin.html",
    "Madison": "Madison__Wisconsin.html",
    "Boston": "Boston.html",
    "Hyderabad": "Hyderabad.html",
    "Los Angeles": "Los_Angeles.html",
}

for city, fname in snapshots.items():
    path = os.path.join(PAGES, fname)
    if not os.path.exists(path):
        print(f"[SKIP] {city} 快照不存在（{path}），跳过行名复核")
        continue
    expected = independent_row_names(open(path, encoding="utf-8", errors="replace").read())
    marker = f"[{city}] 共 {len(expected)} 个行名"
    check(f"{city} 行名数量与 Notebook 一致（{len(expected)}）", marker in ALL)
    missing = [n for n in expected if f"   {expected.index(n) + 1:>2}. {n}" not in ALL]
    check(f"{city} 每个行名都出现在 Notebook 输出中", not missing, str(missing[:3]))

check("Python 页面返回 None", "-> None" in ALL)
check("错误用例抛出异常", ("HTTPError" in ALL) and ("URLError" in ALL))

print()
if failures:
    print(f"{len(failures)} 项未通过：")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
