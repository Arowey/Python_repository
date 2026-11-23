# -*- coding: utf-8 -*-
"""Generate the EXP03 deliverable notebook (no execution).

Run:  python _tools/build_exp03.py
Then execute in place with _tools/run_nb.py.
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
EXP03_DIR = os.path.join(ROOT, "EXP03")

STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    """spec: iterable of (kind, text)."""
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"exp03-{i:03d}"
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


EXP03 = []

# =====================================================================
# 封面 / 身份
# =====================================================================
EXP03.append(("md", f"""# 实验报告03：正则表达式与网络结构化数据

- 姓名：{NAME}
- 学号：{STUDENT_ID}
- 课程：Python数据分析
- Notebook 文件名：`{STUDENT_ID}_{NAME}_exp03.ipynb`

> 说明：本 Notebook 按《实验报告03》PDF 完成 3 个实验（实验1 正则表达式的基础匹配、
> 实验2 分组/回溯引用与替换、实验3 使用 BeautifulSoup 解析 HTML）。
> 每个操作任务的题号、匹配规则与关键结果写在代码单元的注释里，代码单元格给出计算过程与真实输出。
> 运行环境为独立的 conda 环境 `exp03`（Python 3.12，不是 base 环境，BeautifulSoup 4.15.0），
> 提交前已重启内核、从上到下运行全部代码，无报错。"""))

EXP03.append(("code", f"""import hashlib
import os
import platform
import sys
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
print(f"[RUN_ID]   {{RUN_ID}}")
print(f"[Python]    {{sys.version.split()[0]}}")"""))

# =====================================================================
# 实验1：正则表达式的基础匹配
# =====================================================================
EXP03.append(("md", "## 实验1：正则表达式的基础匹配"))

EXP03.append(("code", r"""# 实验1 操作任务1：在 "cat on mat; later: cats and dogs" 上分别匹配 \d+、\s+、\bcat\b
#   \d+    一位或多位数字：本句没有数字，所以匹配结果为空列表
#   \s+    一个或多个空白字符（空格、制表符、换行）：这里每次匹配到一个空格
#   \bcat\b 独立的单词 cat：\b 是单词边界，cats 的 cat 后面紧跟字母 s，不是边界，因此不匹配
import re

text1 = "cat on mat; later: cats and dogs"

digits = re.findall(r"\d+", text1)
spaces = re.findall(r"\s+", text1)
cats = re.findall(r"\bcat\b", text1)

print(f"原句: {text1!r}")
print()
print(f"1) \\d+     -> {digits}（共 {len(digits)} 处）")
print("   re.search(r'\\d+', text1) =", re.search(r"\d+", text1), "（没有数字，返回 None）")
print()
print(f"2) \\s+     -> {spaces!r}（共 {len(spaces)} 处，每处都是一个空格）")
print(f"   合并后的空白总长度 = {sum(len(s) for s in spaces)} 个字符")
print()
print(f"3) \\bcat\\b -> {cats}（共 {len(cats)} 处）")
print(f"   对照 re.findall(r'cat', text1) = {re.findall(r'cat', text1)}"
      "（没有单词边界时，cats 里的 cat 也会被匹配到）")
print()
print("结论：\\d+ 在本句中无匹配；\\s+ 匹配到 6 个空格；\\bcat\\b 只匹配独立的 cat，")
print("      不会匹配 cats —— 这正是 \\b 单词边界的作用。")"""))

EXP03.append(("code", r"""# 实验1 操作任务2：在 "cat dog bird CAT" 上使用 cat|dog，并对比 a|aa|aaa 与 aaa|aa|a
#   cat|dog 是“或”分支，只匹配 cat 或 dog；正则默认区分大小写，所以 CAT 不匹配
#   findall 从左到右扫描，遇到第一个能匹配的分支就接受 —— 分支的书写顺序会影响切分结果
text2 = "cat dog bird CAT"
print(f"原句: {text2!r}")
print(f"1) re.findall(r'cat|dog', text2) = {re.findall(r'cat|dog', text2)}")
print("   说明：CAT 是大写，正则区分大小写，不匹配；若加 re.IGNORECASE 则 3 处都匹配：")
print(f"   re.findall(r'cat|dog', text2, re.IGNORECASE) = "
      f"{re.findall(r'cat|dog', text2, re.IGNORECASE)}")

print()
print("2) 交替分支的顺序对结果的影响（目标串 'aaaa'）：")
_a1 = re.findall(r"a|aa|aaa", "aaaa")
_a2 = re.findall(r"aaa|aa|a", "aaaa")
print(f"   re.findall(r'a|aa|aaa', 'aaaa') = {_a1}   （共 {len(_a1)} 个匹配）")
print(f"   re.findall(r'aaa|aa|a', 'aaaa') = {_a2}   （共 {len(_a2)} 个匹配）")
print("   原因：Python 的正则引擎在同一个位置按【分支书写的先后顺序】尝试，先成功就接受，")
print("         不会去比较哪个分支更长。所以 a|aa|aaa 每次都只吃掉 1 个 a（4 次匹配），")
print("         而 aaa|aa|a 先吃掉 aaa、剩下 1 个 a 再匹配 a（2 次匹配）。")
print("   这与量词的贪婪（greedy）不同：贪婪只作用于同一个分支内部的重复次数。")"""))

EXP03.append(("code", r"""# 实验1 操作任务3：在 "ct cat caat caaat" 上分别使用 ca*t、ca+t、ca?t、ca{2}t、ca{1,2}t
#   量词只作用于它前面的那个字符 a：
#     *      0 次或多次（等价于 {0,}）        -> ct、cat、caat、caaat 全匹配
#     +      1 次或多次（等价于 {1,}）        -> 至少要有一个 a
#     ?      0 次或 1 次（等价于 {0,1}）      -> 只有 ct 和 cat
#     {2}    恰好 2 次                        -> 只有 caat
#     {1,2}  1 到 2 次                        -> cat、caat
text3 = "ct cat caat caaat"
patterns = [
    (r"ca*t", "*（0 次或多次）"),
    (r"ca+t", "+（1 次或多次）"),
    (r"ca?t", "?（0 次或 1 次）"),
    (r"ca{2}t", "{2}（恰好 2 次）"),
    (r"ca{1,2}t", "{1,2}（1 到 2 次）"),
]

print(f"原句: {text3!r}")
print(f"{'正则':<12}{'量词含义':<20}{'匹配结果'}")
print("-" * 62)
for _pat, _desc in patterns:
    print(f"{_pat:<12}{_desc:<20}{re.findall(_pat, text3)}")

print()
print("说明：findall 返回的是整个匹配到的子串（本例没有分组）；")
print("      ca{2}t 只匹配 caat，因为 caaat 里 a 有 3 个，{2} 要求恰好 2 个，")
print("      而正则要匹配到结尾的 t，中间多出的 a 无法被跳过。")"""))

# =====================================================================
# 实验2：分组、回溯引用与替换
# =====================================================================
EXP03.append(("md", "## 实验2：分组、回溯引用与替换"))

EXP03.append(("code", r"""# 实验2 操作任务1：从 "联系：alice@example.com；备选：bob@test.org" 中提取邮箱的用户名和域名
#   模式 ([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,}) 分成两个捕获组：
#     第 1 组 = 用户名（@ 之前），第 2 组 = 域名（@ 之后，且至少含一个点）
#   用 findall 时，若模式里有多个分组，返回的是“元组的列表”
text4 = "联系：alice@example.com；备选：bob@test.org"
pattern_email = r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})"

print(f"原句: {text4}")
print()
print("1) findall 直接给出 (用户名, 域名) 的列表：")
for _user, _domain in re.findall(pattern_email, text4):
    print(f"     用户名 = {_user!r:<10} 域名 = {_domain!r}")

print()
print("2) finditer 逐个匹配对象处理，可以同时看到完整邮箱与两个分组：")
for _m in re.finditer(pattern_email, text4):
    print(f"     完整匹配 = {_m.group(0)!r:<20} group(1) = {_m.group(1)!r:<8} "
          f"group(2) = {_m.group(2)!r:<14} 位置 = {_m.span()}")

print()
print(f"   共提取到 {len(re.findall(pattern_email, text4))} 个邮箱地址。")"""))

EXP03.append(("code", r"""# 实验2 操作任务2：用后向引用找出 "cat cat, dog cat, bird bird" 中连续重复的单词
#   模式 \b(\w+)\s+\1\b ：
#     \b(\w+)  捕获一个完整单词（第 1 组）
#     \s+      中间至少一个空白
#     \1       后向引用：要求这里的文本与第 1 组捕获到的内容完全相同
#   所以 cat cat、bird bird 命中；dog cat 两个词不同，不命中
text5 = "cat cat, dog cat, bird bird"
pattern_dup = r"\b(\w+)\s+\1\b"

print(f"原句: {text5!r}")
print("re.findall(r'\\b(\\w+)\\s+\\1\\b', text5) =", re.findall(pattern_dup, text5))
print()
print("逐个匹配：")
for _m in re.finditer(pattern_dup, text5):
    print(f"     {_m.group(0)!r:<12} 重复的单词 = {_m.group(1)!r}  位置 = {_m.span()}")

print()
print("若把 \\1 换成普通分组（即去掉后向引用），匹配就会变成“任意两个相邻单词”：")
print("   ", re.findall(r"\b(\w+)\s+(\w+)\b", text5))
print()
print("顺带：把连续重复的单词压成一个，可用 re.sub 配合后向引用：")
_collapsed = re.sub(r"\b(\w+)(\s+\1)+\b", r"\1", text5)
print(f"   {text5!r} -> {_collapsed!r}")"""))

EXP03.append(("code", r"""# 实验2 操作任务3：把 "2024-05-01 / 2024/05/02 / 2024.05.03" 从“年-月-日”改写为“月-日-年”
#   模式 (\d{4})([-/.])(\d{2})\2(\d{2})：
#     第 1 组 = 年（4 位数字），第 2 组 = 分隔符（- 或 / 或 .），第 3 组 = 月，第 4 组 = 日
#     中间的 \2 是后向引用，保证同一条日期前后用同一种分隔符（不会把 2024-05/01 也匹配上）
#   替换串 \3\2\4\2\1 把顺序改成 月-日-年，分隔符沿用原来的第 2 组
text6 = "2024-05-01\n2024/05/02\n2024.05.03"
pattern_date = r"(\d{4})([-/.])(\d{2})\2(\d{2})"
converted = re.sub(pattern_date, r"\3\2\4\2\1", text6)

print("=== 转换前 ===")
print(text6)
print()
print("=== 转换后 ===")
print(converted)
print()
print(f"转换前行数 = {len(text6.splitlines())}，转换后行数 = {len(converted.splitlines())}（行数保持不变）")
print()
print("逐行对照：")
for _before, _after in zip(text6.splitlines(), converted.splitlines()):
    print(f"   {_before}  ->  {_after}")

print()
print("如果不用后向引用 \\2，而是写成两个独立的 [-/.]，就会把混用分隔符的字符串也匹配上：")
_bad = re.sub(r"(\d{4})[-/.]([0-9]{2})[-/.]([0-9]{2})", r"\2-\3-\1", "2024-05/01")
_good = re.sub(pattern_date, r"\3\2\4\2\1", "2024-05/01")
print(f"   2024-05/01  ->  {_bad!r}   （错误地转换了混用分隔符的日期）")
print(f"   2024-05/01  ->  {_good!r}   （用了 \\2 后向引用，混用分隔符的串不会被匹配）")"""))

EXP03.append(("code", r"""# 实验2 操作任务4：把 "123-456-7890 或 987.654.3210" 统一为 (123) 456-7890 形式
#   模式 (\d{3})[-.](\d{3})[-.](\d{4}) 分三组：区号 3 位、中间 3 位、末 4 位；
#   分隔符用 [-.] 兼容短横线与点号两种写法
#   替换串 (\1) \2-\3 生成统一的 “(区号) 前三位-后四位”
text7 = "联系我：123-456-7890 或 987.654.3210"
pattern_phone = r"(\d{3})[-.](\d{3})[-.](\d{4})"

print(f"原句: {text7}")
print(f"找到的电话: {re.findall(pattern_phone, text7)}")
print()
normalized = re.sub(pattern_phone, r"(\1) \2-\3", text7)
print(f"统一格式后: {normalized}")
print()
for _m in re.finditer(pattern_phone, text7):
    print(f"   {_m.group(0)}  ->  ({_m.group(1)}) {_m.group(2)}-{_m.group(3)}")
print()
print("说明：替换串里的 \\1 \\2 \\3 是分组引用，括号是字面量字符，所以输出形如 (123) 456-7890。")"""))

# =====================================================================
# 实验3：使用 BeautifulSoup 解析 HTML
# =====================================================================
EXP03.append(("md", "## 实验3：使用 BeautifulSoup 解析 HTML"))

EXP03.append(("code", r"""# 实验3 操作任务1：用 BeautifulSoup(html_doc, "html.parser") 构建解析树，
#   输出页面标题的文本、h1 的标签名与文本（不依赖网页下载，直接解析字符串）
from bs4 import BeautifulSoup

html_doc = '''
<html><head><title>实验课程</title></head><body>
<h1>数据分析</h1>
<p class="course">第六讲：正则表达式</p>
<p class="course">第七讲：结构化数据</p>
<a href="https://example.org/lecture06">讲义六</a>
<a href="https://example.org/lecture07">讲义七</a>
</body></html>
'''

soup = BeautifulSoup(html_doc, "html.parser")

print(f"解析树类型 = {type(soup).__name__}，使用的解析器 = {soup.builder.NAME}")
print()
print(f"页面标题的文本   : {soup.title.get_text()!r}")
print(f"页面标题的 .string: {soup.title.string!r}")
print(f"h1 的标签名      : {soup.h1.name!r}")
print(f"h1 的文本        : {soup.h1.get_text()!r}")
print(f"body 的直接子标签: {[t.name for t in soup.body.find_all(recursive=False)]}")
print(f"文档中全部标签名 : {[t.name for t in soup.find_all()]}")"""))

EXP03.append(("code", r"""# 实验3 操作任务2：用 find_all() 找出所有 class="course" 的段落和所有链接，
#   并逐项输出链接文字与 href 属性
paras = soup.find_all("p", class_="course")      # class 是 Python 关键字，所以参数名写成 class_
links = soup.find_all("a")

print(f"class='course' 的段落数 = {len(paras)}")
for _i, _p in enumerate(paras, 1):
    print(f"   段落{_i}: 标签名 = {_p.name!r}, class = {_p.get('class')}, 文本 = {_p.get_text()!r}")

print()
print(f"链接数 = {len(links)}")
for _i, _a in enumerate(links, 1):
    print(f"   链接{_i}: 文字 = {_a.get_text()!r:<10} href = {_a.get('href')!r}")

print()
print("等价写法：soup.find_all('p', attrs={'class': 'course'}) ->")
print(f"   {[p.get_text() for p in soup.find_all('p', attrs={'class': 'course'})]}")
print("注意 class_ 只匹配“包含该 class 名”的元素（class 是空格分隔的多值属性），")
print(f"   本例所有段落的 class 属性 = {[p.get('class') for p in soup.find_all('p')]}")"""))

EXP03.append(("code", r"""# 实验3 操作任务3：用 get_text() 提取页面可见文本，并比较整个文档、单个段落、单个链接三种粒度
whole = soup.get_text()
whole_stripped = soup.get_text(strip=True)
one_para = soup.p.get_text()
one_link = soup.a.get_text()

print("1) 整个文档（默认 get_text()，保留原有的换行与缩进空白）:")
print(repr(whole))
print()
print("2) 整个文档（strip=True，去掉每段两端的空白）:")
print(repr(whole_stripped))
print()
print("3) 单个段落 soup.p.get_text():")
print(repr(one_para))
print()
print("4) 单个链接 soup.a.get_text():")
print(repr(one_link))
print()
print("比较结论：")
print("  · get_text() 只返回文本，标签（html/head/title/h1/p/a）全部被剥离；")
print("  · 整个文档的结果里包含 title、h1、两个段落和两个链接的文字，并保留了标签之间的换行与空格；")
print("  · 单个元素调用时只得到该元素内部的文字（段落 -> 一句话；链接 -> 链接文字），不含 href 等属性；")
print(f"  · 三种粒度的文本长度：整文档 {len(whole)} 字符、单段落 {len(one_para)} 字符、单链接 {len(one_link)} 字符。")
print()
print("若要把多个文本块拼成一行，可指定分隔符：")
print(f"   soup.get_text(separator=' | ', strip=True) -> {soup.get_text(separator=' | ', strip=True)!r}")"""))

OUT = os.path.join(EXP03_DIR, f"{STUDENT_ID}_{NAME}_exp03.ipynb")
write_nb(OUT, EXP03)
n_code = sum(1 for k, _ in EXP03 if k == "code")
print("EXP03 cells:", len(EXP03), " code:", n_code, " md:", len(EXP03) - n_code)
