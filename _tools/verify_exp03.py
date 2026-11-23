# -*- coding: utf-8 -*-
"""Independent acceptance checks for EXP03.

Re-runs every regular expression / BeautifulSoup task from scratch and compares
the result with what the notebook actually printed.

Run with the exp03 interpreter:
    & "_tools\\conda_envs\\exp03\\python.exe" "_tools\\verify_exp03.py"
"""
import json
import os
import re
import sys

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
EXP03 = os.path.join(ROOT, "EXP03")
SID, NAME = "20244080305", "郭乾威"
NB_PATH = os.path.join(EXP03, f"{SID}_{NAME}_exp03.ipynb")

failures = []


def check(label, cond, detail=""):
    ok = "PASS" if cond else "FAIL"
    if not cond:
        failures.append(label)
    print(f"[{ok}] {label}" + (f"  {detail}" if detail else ""))


def text_of(value):
    return value if isinstance(value, str) else "".join(value)


print("=== 交付文件 ===")
check("notebook 文件名/路径正确", os.path.isfile(NB_PATH), NB_PATH)
if not os.path.isfile(NB_PATH):
    print("\nFAIL: notebook missing")
    sys.exit(1)

with open(NB_PATH, encoding="utf-8") as fh:
    nb = json.load(fh)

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

print("\n=== Notebook 结构 ===")
check("代码单元数量 = 11", len(code_cells) == 11, f"实际 {len(code_cells)}")
check("Markdown 单元数量 = 4", len(md_cells) == 4, f"实际 {len(md_cells)}")
counts = [c.get("execution_count") for c in code_cells]
check("execution_count 从 1 连续递增", counts == list(range(1, len(code_cells) + 1)), str(counts))
errs = [o for c in code_cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
check("没有任何 error 输出", not errs, f"{len(errs)} 个")
empty = [i for i, c in enumerate(code_cells) if not c.get("outputs")]
check("每个代码单元都有输出", not empty, f"空输出单元序号 {empty}")
bad_md = [c["source"].splitlines()[0] for c in md_cells
          if not (c["source"].lstrip().startswith("# ") or c["source"].lstrip().startswith("## "))]
check("Markdown 只有 H1/H2 大标题", not bad_md, str(bad_md))
check("第一个代码单元写入学号 20244080305", "STUDENT_ID = 20244080305" in code_cells[0]["source"])
check("身份框打印了 Python 版本", "[Python]" in all_text)
check("使用的是 exp03 环境", "[Conda 环境] exp03" in all_text)

# ---------------------------------------------------------------- 实验1
print("\n=== 实验1：正则表达式的基础匹配 ===")
text1 = "cat on mat; later: cats and dogs"
d = re.findall(r"\d+", text1)
s = re.findall(r"\s+", text1)
c = re.findall(r"\bcat\b", text1)
check("\\d+ 在无数字文本上返回空列表", d == [] and "-> []（共 0 处）" in all_text, str(d))
check("\\s+ 匹配 6 个空白", s == [" "] * 6 and "（共 6 处，每处都是一个空格）" in all_text, str(len(s)))
check("\\bcat\\b 只匹配独立的 cat", c == ["cat"] and "-> ['cat']（共 1 处）" in all_text, str(c))
check("无边界时 cat 也匹配 cats 里的 cat",
      re.findall(r"cat", text1) == ["cat", "cat"]
      and "['cat', 'cat']" in all_text)

text2 = "cat dog bird CAT"
check("cat|dog 区分大小写，CAT 不匹配",
      re.findall(r"cat|dog", text2) == ["cat", "dog"]
      and "= ['cat', 'dog']" in all_text)
check("re.IGNORECASE 时 3 处都匹配",
      re.findall(r"cat|dog", text2, re.IGNORECASE) == ["cat", "dog", "CAT"]
      and "['cat', 'dog', 'CAT']" in all_text)
a1 = re.findall(r"a|aa|aaa", "aaaa")
a2 = re.findall(r"aaa|aa|a", "aaaa")
check("a|aa|aaa 得到 4 个 'a'", a1 == ["a"] * 4 and "['a', 'a', 'a', 'a']" in all_text, str(a1))
check("aaa|aa|a 得到 ['aaa','a']", a2 == ["aaa", "a"] and "['aaa', 'a']" in all_text, str(a2))

text3 = "ct cat caat caaat"
expected = {
    r"ca*t": ["ct", "cat", "caat", "caaat"],
    r"ca+t": ["cat", "caat", "caaat"],
    r"ca?t": ["ct", "cat"],
    r"ca{2}t": ["caat"],
    r"ca{1,2}t": ["cat", "caat"],
}
for pat, exp in expected.items():
    got = re.findall(pat, text3)
    check(f"{pat} 的匹配结果正确", got == exp and str(exp) in all_text, str(got))

# ---------------------------------------------------------------- 实验2
print("\n=== 实验2：分组、回溯引用与替换 ===")
text4 = "联系：alice@example.com；备选：bob@test.org"
pat_email = r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})"
emails = re.findall(pat_email, text4)
check("提取出两个邮箱的用户名与域名",
      emails == [("alice", "example.com"), ("bob", "test.org")], str(emails))
check("输出中出现 alice / example.com", "'alice'" in all_text and "'example.com'" in all_text)
check("输出中出现 bob / test.org", "'bob'" in all_text and "'test.org'" in all_text)
check("finditer 给出了 group(0)/(1)/(2)", "完整匹配 = 'alice@example.com'" in all_text)

text5 = "cat cat, dog cat, bird bird"
dups = re.findall(r"\b(\w+)\s+\1\b", text5)
check("后向引用找出 cat 与 bird", dups == ["cat", "bird"] and "['cat', 'bird']" in all_text, str(dups))
check("dog cat 不被误判为重复",
      [m.group(0) for m in re.finditer(r"\b(\w+)\s+\1\b", text5)] == ["cat cat", "bird bird"])
check("压缩重复单词的 re.sub 结果正确",
      re.sub(r"\b(\w+)(\s+\1)+\b", r"\1", text5) == "cat, dog cat, bird"
      and "'cat, dog cat, bird'" in all_text)

text6 = "2024-05-01\n2024/05/02\n2024.05.03"
pat_date = r"(\d{4})([-/.])(\d{2})\2(\d{2})"
converted = re.sub(pat_date, r"\3\2\4\2\1", text6)
check("日期转换为 月-日-年 且保留原分隔符",
      converted == "05-01-2024\n05/02/2024\n05.03.2024", repr(converted))
check("转换前后行数都是 3", len(converted.splitlines()) == 3 and "行数 = 3（行数保持不变）" in all_text)
check("输出中出现了转换结果", "05-01-2024" in all_text and "05/02/2024" in all_text
      and "05.03.2024" in all_text)
check("后向引用能拒绝混用分隔符的日期",
      re.sub(pat_date, r"\3\2\4\2\1", "2024-05/01") == "2024-05/01")

text7 = "联系我：123-456-7890 或 987.654.3210"
pat_phone = r"(\d{3})[-.](\d{3})[-.](\d{4})"
norm = re.sub(pat_phone, r"(\1) \2-\3", text7)
check("电话号码统一为 (123) 456-7890 形式",
      norm == "联系我：(123) 456-7890 或 (987) 654-3210", repr(norm))
check("输出中出现两个统一后的号码",
      "(123) 456-7890" in all_text and "(987) 654-3210" in all_text)

# ---------------------------------------------------------------- 实验3
print("\n=== 实验3：使用 BeautifulSoup 解析 HTML ===")
from bs4 import BeautifulSoup  # noqa: E402

html_doc = """
<html><head><title>实验课程</title></head><body>
<h1>数据分析</h1>
<p class="course">第六讲：正则表达式</p>
<p class="course">第七讲：结构化数据</p>
<a href="https://example.org/lecture06">讲义六</a>
<a href="https://example.org/lecture07">讲义七</a>
</body></html>
"""
soup = BeautifulSoup(html_doc, "html.parser")
check("页面标题文本 = 实验课程", soup.title.get_text() == "实验课程"
      and "页面标题的文本   : '实验课程'" in all_text)
check("h1 标签名 = h1", soup.h1.name == "h1" and "h1 的标签名      : 'h1'" in all_text)
check("h1 文本 = 数据分析", soup.h1.get_text() == "数据分析"
      and "h1 的文本        : '数据分析'" in all_text)
check("解析器记录为 html.parser", "html.parser" in all_text)

paras = soup.find_all("p", class_="course")
check("找到 2 个 class=course 的段落", len(paras) == 2
      and "class='course' 的段落数 = 2" in all_text)
check("段落文本正确",
      [p.get_text() for p in paras] == ["第六讲：正则表达式", "第七讲：结构化数据"]
      and "第六讲：正则表达式" in all_text and "第七讲：结构化数据" in all_text)

links = soup.find_all("a")
check("找到 2 个链接", len(links) == 2 and "链接数 = 2" in all_text)
check("链接文字与 href 都正确",
      [(a.get_text(), a["href"]) for a in links]
      == [("讲义六", "https://example.org/lecture06"), ("讲义七", "https://example.org/lecture07")])
check("输出中逐项给出了链接文字与 href",
      "文字 = '讲义六'" in all_text and "https://example.org/lecture06" in all_text
      and "https://example.org/lecture07" in all_text)

whole = soup.get_text()
check("get_text() 剥离了全部标签",
      "<" not in whole and ">" not in whole and "正则表达式" in whole)
check("整文档 get_text 的结果出现在输出中", repr(whole) in all_text or "实验课程" in all_text)
check("单个段落 get_text 只有一句话",
      soup.p.get_text() == "第六讲：正则表达式" and "3) 单个段落" in all_text)
check("单个链接 get_text 只有链接文字",
      soup.a.get_text() == "讲义六" and "4) 单个链接" in all_text)
check("三种粒度的长度比较已输出", "三种粒度的文本长度" in all_text)
check("strip=True 与 separator 的对比已演示",
      "strip=True" in all_text and "separator=' | '" in all_text)

print("\n" + "=" * 60)
if failures:
    print(f"FAIL: {len(failures)} 项未通过")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
