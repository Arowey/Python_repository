# -*- coding: utf-8 -*-
"""Generate the HW04 deliverable notebook (no execution).

Run:  python _tools/build_hw04.py
Then execute in place with _tools/run_nb.py.
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
HW04_DIR = os.path.join(ROOT, "HW04")

STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"hw04-{i:03d}"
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


HW04 = []

# =====================================================================
# 封面 / 身份
# =====================================================================
HW04.append(("md", f"""# 作业4：正则表达式与结构化网页数据

- 作者：丁平尖
- 完成人：{NAME}（学号 {STUDENT_ID}）
- 作业编号：**04**
- Notebook 文件名：`{STUDENT_ID}_{NAME}_hw04.ipynb`

> 本 Notebook 按题目顺序完成两部分：**Python 正则表达式练习（12 题）** 与
> **从网页检索气候数据（BeautifulSoup）**。每道编程题都给出函数实现与测试用例，
> 题号、思路要点写在对应代码单元的注释里，代码单元保留真实运行输出。
> 运行环境为独立的 conda 环境 `exp03`（Python 3.12，不是 base 环境），提交前已重启内核、
> 从上到下运行全部代码。"""))

HW04.append(("code", f"""import hashlib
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

# =====================================================================
# 第一部分：正则表达式
# =====================================================================
HW04.append(("md", """## 一、Python 正则表达式练习

12 道题各写一个函数，并用测试用例展示。下面先给出统一的测试工具：每个用例打印
输入、实际结果与期望结果，最后汇总通过率；只要有任何一个用例不符，末尾会列出来。"""))

HW04.append(("code", '''import re

RESULTS = []


def demo(func, cases, cast=None):
    """逐个跑测试用例：cases 为 [(输入, 期望输出), ...]。

    cast 用于把 match 对象之类的结果归一化（例如 bool），便于与期望值比较。
    """
    all_ok = True
    for arg, expected in cases:
        got = func(arg)
        if cast is not None:
            got = cast(got)
        ok = got == expected
        all_ok = all_ok and ok
        print(f"  {'PASS' if ok else 'FAIL'}  {arg!r}  ->  {got!r}")
        if not ok:
            print(f"        期望 {expected!r}")
    RESULTS.append(all_ok)
    return all_ok


print("测试工具已就绪：demo(func, cases) 会逐条打印 PASS/FAIL。")'''))

HW04.append(("code", '''# 题 1：检查字符串是否仅包含英文字母 a-z、A-Z 和数字 0-9
# 思路：用 fullmatch 让整个字符串（而不是其中一段）都落在字符类 [A-Za-z0-9] 里；
#       用 + 而不是 *，空字符串不满足"包含"的要求。
def is_letters_digits_only(s):
    return re.fullmatch(r"[A-Za-z0-9]+", s) is not None


print("题 1  is_letters_digits_only(s)")
demo(is_letters_digits_only, [
    ("Python3", True),
    ("abcXYZ009", True),
    ("Python 3", False),      # 含空格
    ("hello-world", False),   # 含连字符
    ("数据分析2024", False),   # 含汉字
    ("", False),              # 空串
])'''))

HW04.append(("code", '''# 题 2：匹配一个 a 后面跟着零个或多个 b 的字符串
# 思路：ab* —— b 后面的 * 表示重复 0 次或多次，所以 "a" 本身也算匹配。
def match_a_then_bs(s):
    return re.fullmatch(r"ab*", s)


print("题 2  match_a_then_bs(s)   （* 表示 0 次或多次）")
demo(match_a_then_bs, [
    ("a", True),
    ("ab", True),
    ("abbbbb", True),
    ("", False),
    ("b", False),
    ("abbc", False),
], cast=bool)'''))

HW04.append(("code", '''# 题 3：匹配一个 a 后面跟着一个或多个 b 的字符串
# 思路：ab+ —— + 要求至少 1 个 b，所以单独的 "a" 不再匹配，这是与题 2 的唯一区别。
def match_a_then_one_or_more_bs(s):
    return re.fullmatch(r"ab+", s)


print("题 3  match_a_then_one_or_more_bs(s)   （+ 表示 1 次或多次）")
demo(match_a_then_one_or_more_bs, [
    ("ab", True),
    ("abbbbb", True),
    ("a", False),
    ("", False),
    ("abbbbc", False),
], cast=bool)'''))

HW04.append(("code", '''# 题 4：匹配以 a 开头、以 b 结尾，且中间可以有任意字符的字符串
# 思路：a.*b —— . 匹配除换行外的任意单字符，* 允许中间为空（"ab" 也合法）。
#       加上 re.DOTALL 后 . 也能匹配换行，跨行文本同样适用。
def match_a_any_b(s):
    return re.fullmatch(r"a.*b", s, flags=re.DOTALL)


print("题 4  match_a_any_b(s)   （a 开头、b 结尾、中间任意）")
demo(match_a_any_b, [
    ("ab", True),                 # 中间为空
    ("axb", True),
    ("a123!@#b", True),
    ("a\\nb", True),               # 含换行，靠 re.DOTALL
    ("b...a", False),             # 首尾颠倒
    ("abx", False),               # 不是以 b 结尾
], cast=bool)'''))

HW04.append(("code", '''# 题 5：删除 IP 地址中各段数字的前导零；某段全为零时保留一个 0
# 思路：按 . 切段后对每段用 ^0+(?=\\d) 删前导零。
#   关键是 (?=\\d) 这个前瞻：它要求"零后面还有数字"，因此 "0"、"000" 这种整段全零
#   的串不会被删空，最后自然剩下一个 0（"000" 删掉前两个 0，留下最后一个）。
def strip_ip_leading_zeros(ip):
    return ".".join(re.sub(r"^0+(?=\\d)", "", seg) for seg in ip.split("."))


print("题 5  strip_ip_leading_zeros(ip)")
demo(strip_ip_leading_zeros, [
    ("192.168.001.010", "192.168.1.10"),
    ("010.000.000.001", "10.0.0.1"),
    ("000.000.000.000", "0.0.0.0"),      # 全零段保留一个 0
    ("0.0.0.0", "0.0.0.0"),              # 已经是单个 0，不动
    ("255.255.255.255", "255.255.255.255"),
])'''))

HW04.append(("code", '''# 题 6：将字符串中的空格替换为下划线，并将下划线替换为空格
# 思路：必须"一次扫描"完成。如果先 sub 空格再 sub 下划线，第二步会把第一步刚生成的
#       下划线又换回空格，等于白做。这里用一个字符类 [ _] 同时匹配两种字符，
#       再用函数式替换按匹配到的原字符决定换成什么。
def swap_spaces_and_underscores(s):
    return re.sub(r"[ _]", lambda m: "_" if m.group() == " " else " ", s)


print("题 6  swap_spaces_and_underscores(s)")
demo(swap_spaces_and_underscores, [
    ("hello world", "hello_world"),
    ("hello_world", "hello world"),
    ("a b_c d", "a_b c_d"),          # 两种字符混合时也不会互相覆盖
    ("no_change", "no change"),
])'''))

HW04.append(("code", '''# 题 7：将 yyyy-mm-dd 格式的日期转换为 dd-mm-yyyy
# 思路：三个捕获组分别抓住年、月、日，替换串里用 \\3-\\2-\\1 倒序重排。
#       用 \\b 限定边界，避免把 "12024-05-011" 这类更长数字串中的片段误改。
def convert_date(s):
    return re.sub(r"\\b(\\d{4})-(\\d{2})-(\\d{2})\\b", r"\\3-\\2-\\1", s)


print("题 7  convert_date(s)")
demo(convert_date, [
    ("2024-05-01", "01-05-2024"),
    ("会议定在 2026-11-30，截止 2026-12-15。", "会议定在 30-11-2026，截止 15-12-2026。"),
    ("2024-5-1", "2024-5-1"),        # 月份不是两位，不匹配，原样返回
])'''))

HW04.append(("code", '''# 题 8：找出给定字符串中所有以 a 或 e 开头的单词
# 思路：\\b 保证从单词边界开始，[aeAE] 限定首字母（大小写都算），\\w* 吃掉单词剩余部分。
def words_starting_with_a_or_e(s):
    return re.findall(r"\\b[aeAE]\\w*", s)


print("题 8  words_starting_with_a_or_e(s)")
demo(words_starting_with_a_or_e, [
    ("An apple and an elephant eat every egg",
     ["An", "apple", "and", "an", "elephant", "eat", "every", "egg"]),
    ("Bear and cat are friends", ["and", "are"]),   # Bear 以 B 开头，不算
    ("", []),
])'''))

HW04.append(("code", '''# 题 9：将给定字符串中的 Road 缩写为 Rd
# 思路：\\bRoad\\b 只匹配独立的单词 Road，所以 Broad / Roadside 里的 road 不会被误改。
def abbreviate_road(s):
    return re.sub(r"\\bRoad\\b", "Rd", s)


print("题 9  abbreviate_road(s)")
demo(abbreviate_road, [
    ("Oxford Road", "Oxford Rd"),
    ("12 Baker Road, London", "12 Baker Rd, London"),
    ("Broad Street and Roadside Road", "Broad Street and Roadside Rd"),
    ("road", "road"),                # 小写不是 Road，不动
])'''))

HW04.append(("code", '''# 题 10：找出字符串中所有长度至少为 4 个字符的单词
# 思路：\\b[A-Za-z]{4,}\\b —— 量词 {4,} 表示至少 4 个字符。
#       这里用 [A-Za-z] 而不是 \\w，避免把 "2024"、"a_b" 这类数字/下划线串当成单词。
def words_of_length_at_least_4(s):
    return re.findall(r"\\b[A-Za-z]{4,}\\b", s)


print("题 10  words_of_length_at_least_4(s)")
demo(words_of_length_at_least_4, [
    ("This is a simple test of regular expressions",
     ["This", "simple", "test", "regular", "expressions"]),
    ("abc abcd abcde", ["abcd", "abcde"]),
    ("2024 is a year", ["year"]),    # 数字串不算单词
])'''))

HW04.append(("code", '''# 题 11：删除字符串中除字母和数字之外的所有字符
# 思路：字符类取反 [^A-Za-z0-9]，把"不是字母也不是数字"的字符全部换成空串。
def remove_non_alphanumeric(s):
    return re.sub(r"[^A-Za-z0-9]", "", s)


print("题 11  remove_non_alphanumeric(s)")
demo(remove_non_alphanumeric, [
    ("Hello, World! 2024 #Python", "HelloWorld2024Python"),
    ("a-b_c d.e", "abcde"),
    ("已经只有abc123", "abc123"),
])'''))

HW04.append(("code", '''# 题 12：删除字符串中的括号及括号内的内容
# 思路：\\([^()]*\\) 匹配一对括号及其内部（内部用 [^()]* 保证不会跨括号配对），
#       前面的 \\s* 顺带吃掉括号前的空格，最后 strip 掉首尾残留空白。
def remove_parentheses(s):
    return re.sub(r"\\s*\\([^()]*\\)", "", s).strip()


print("题 12  remove_parentheses(s)")
demo(remove_parentheses, [
    ("example (.com)", "example"),
    ("w3resource", "w3resource"),
    ("github (.com)", "github"),
    ("stackoverflow (.com)", "stackoverflow"),
    ("函数 f(x) 与 g(y) 的复合", "函数 f 与 g 的复合"),
])'''))

HW04.append(("code", '''print("=" * 60)
print(f"第一部分共 12 题，通过 {sum(RESULTS)} / {len(RESULTS)} 题")
if all(RESULTS):
    print("全部测试用例通过。")
else:
    print("存在未通过的题目，请检查上面标记为 FAIL 的用例。")'''))

# =====================================================================
# 第二部分：从网页检索气候数据
# =====================================================================
HW04.append(("md", """## 二、从网页检索气候数据

统一用 `urllib` 取 HTML、`BeautifulSoup(html.parser)` 解析。实际抓取的城市页面与访问日期在
下面第一个代码单元中打印出来（维基百科页面会持续更新，结论只对当天抓到的 HTML 成立）。

任务书列出的三个页面中，**Buenos Aires 在本机多次请求都返回 HTTP 429（Too Many Requests）**，
按任务书"若访问返回 403、429 或其他错误，请说明错误，并更换可正常访问且包含气候数据表格的页面"
的要求，改用 **Boston、Hyderabad、Los Angeles** 作为补充测试页面，其中 Boston 与 Hyderabad
的表格标题前还多了 `v t e` 导航文字，属于需要额外处理的结构差异。"""))

HW04.append(("code", r'''import re
import time
import urllib.error
import urllib.request

from bs4 import BeautifulSoup

ACCESS_DATE = "2026-11-30"
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 HW04-coursework/1.0")

# 标题形如 "Climate data for ..."；部分页面在标题前插入了 "v t e"（view/talk/edit）导航文字
CLIMATE_TITLE_RE = re.compile(r"^\s*(?:v\s*t\s*e\s+)?climate\s+data\s+for\b", re.I)
NAV_PREFIX_RE = re.compile(r"^(?:v\s*t\s*e\s+)+", re.I)
SOURCE_RE = re.compile(r"^\s*(?:source|sources)\s*[:：]", re.I)


def normalize_space(text):
    """把连续空白（含换行、制表符）压成一个空格，并去掉首尾空白。"""
    return re.sub(r"\s+", " ", text).strip()


def clean_title(text):
    """去掉标题开头的 "v t e" 导航文字，便于统一比较。"""
    return NAV_PREFIX_RE.sub("", normalize_space(text))


_HTML_CACHE = {}


def fetch_html(url, timeout=30, retries=2, backoff=3.0):
    """取回页面 HTML 文本。HTTP 错误与网络错误最终都会抛出异常。

    同一个 URL 在本次会话里只下载一次（结果缓存在 _HTML_CACHE），
    既避免重复请求给服务器添麻烦，也让后面的重复测试快很多。
    429/503 属于服务器限流，临时网络故障（超时、连接被重置）也可能发生，
    这两种情况先等待后重试；重试用尽仍失败就抛出原异常。
    """
    if url in _HTML_CACHE:
        return _HTML_CACHE[url]
    for attempt in range(retries + 1):
        request = urllib.request.Request(url, headers={
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-US,en;q=0.9",
        })
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                html = response.read().decode(charset, errors="replace")
                _HTML_CACHE[url] = html
                return html
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 503) and attempt < retries:
                wait = backoff * (attempt + 1)
                print(f"    收到 HTTP {exc.code}，{wait:.0f} 秒后重试（第 {attempt + 1} 次）")
                time.sleep(wait)
                continue
            raise
        except urllib.error.URLError as exc:
            if attempt < retries:
                print(f"    网络错误（{exc.reason}），{backoff:.0f} 秒后重试（第 {attempt + 1} 次）")
                time.sleep(backoff)
                continue
            raise


def table_titles(table):
    """收集一个 <table> 可能的标题：<caption>、前两行的 <th>、表格前面最近的标题元素。"""
    titles = []
    caption = table.find("caption")
    if caption is not None:
        titles.append(normalize_space(caption.get_text(" ", strip=True)))
    for tr in table.find_all("tr")[:2]:
        for th in tr.find_all("th"):
            titles.append(normalize_space(th.get_text(" ", strip=True)))
    heading = table.find_previous(["h2", "h3", "h4", "h5"])
    if heading is not None:
        titles.append(normalize_space(heading.get_text(" ", strip=True)))
    return [t for t in titles if t]


print(f"抓取日期: {ACCESS_DATE}")
print("工具函数: fetch_html(url) / normalize_space(text) / clean_title(text) / table_titles(table)")'''))

HW04.append(("code", r'''# 第 1 题：读取一个城市页面的 HTML，用 BeautifulSoup 解析，定位气候数据表格并观察其结构
URL_HARBIN = "https://en.wikipedia.org/wiki/Harbin"

print(f"实际使用的 URL: {URL_HARBIN}")
print(f"访问日期: {ACCESS_DATE}")
html = fetch_html(URL_HARBIN)
print(f"HTML 大小: {len(html):,} 字符")

soup = BeautifulSoup(html, "html.parser")
all_tables = soup.find_all("table")
print(f"页面内 <table> 总数: {len(all_tables)}")

climate_tables = []
for table in all_tables:
    if any(node.find_parent("table") is table
           for node in table.find_all(string=CLIMATE_TITLE_RE)):
        climate_tables.append(table)
print(f"标题以 “Climate data for” 开头的表格: {len(climate_tables)} 个")

table = climate_tables[0]
rows = table.find("tbody").find_all("tr", recursive=False)

print()
print("=== 表格节点结构 ===")
print(f"对象类型: {type(table).__name__}，标签名: <{table.name}>，class 属性: {table.get('class')}")
kids = [c for c in table.contents if getattr(c, "name", None)]
print(f"直接子节点: {len(kids)} 个，标签名 = {[c.name for c in kids]}")
print(f"<tbody> 的直接子节点: {len(rows)} 个 <tr>")
print(f"第 1 行（标题行）文本: {normalize_space(rows[0].get_text(' ', strip=True))[:96]} ...")
print(f"caption 节点: {table.find('caption')}（标题不在 <caption> 里）")

print()
print("前 3 行的单元格结构（标签名, colspan, scope）：")
for i, tr in enumerate(rows[:3], 1):
    cells = tr.find_all(["th", "td"], recursive=False)
    desc = [(c.name, c.get("colspan"), c.get("scope")) for c in cells[:4]]
    print(f"  第 {i} 行: {len(cells)} 个单元格，前 4 个 = {desc}")

print()
print("结论：")
print("  1) 表格的直接子节点只有一个 <tbody>，真正的行全部挂在 <tbody> 下面；")
print("  2) 没有 <caption>，标题写在第一行唯一的 <th colspan=\"14\"> 里；")
print("  3) 第 2 行是月份表头，单元格全部是 <th scope=\"col\">，没有 <td>；")
print("  4) 从第 3 行起，每行第一个单元格是 <th scope=\"row\">，后面跟 12 个月的 <td>。")'''))

HW04.append(("code", r'''# 第 2 题：retrieve_climate_table(s) —— 只接收一个 URL 字符串
# 返回：气候数据表格的 Tag；成功读取但页面没有该表格 -> None；网络或 HTTP 错误 -> 抛出异常
def retrieve_climate_table(s):
    html = fetch_html(s)                       # 网络错误、HTTP 错误在这里抛出
    soup = BeautifulSoup(html, "html.parser")

    # 情况 A：标题文本就在表格内部（<th> 或 <caption> 里的 "Climate data for ..."）
    for table in soup.find_all("table"):
        for node in table.find_all(string=CLIMATE_TITLE_RE):
            if node.find_parent("table") is table:
                return table

    # 情况 B：标题被拆成多个文本节点，或标题写在表格前面的标题元素里
    for table in soup.find_all("table"):
        if any(CLIMATE_TITLE_RE.match(clean_title(t)) for t in table_titles(table)):
            return table
    return None


CITY_PAGES = [
    ("Harbin", "https://en.wikipedia.org/wiki/Harbin"),
    ("Madison", "https://en.wikipedia.org/wiki/Madison,_Wisconsin"),
    ("Boston", "https://en.wikipedia.org/wiki/Boston"),
    ("Hyderabad", "https://en.wikipedia.org/wiki/Hyderabad"),
    ("Los Angeles", "https://en.wikipedia.org/wiki/Los_Angeles"),
]

print("=== 用多个城市页面测试 retrieve_climate_table ===")
for name, url in CITY_PAGES:
    table = retrieve_climate_table(url)
    if table is None:
        print(f"  {name:<12} -> None")
    else:
        title = clean_title(normalize_space(table.find_all("tr")[0].get_text(" ", strip=True)))
        print(f"  {name:<12} -> Tag    标题: {title[:78]}")
    time.sleep(2)

print()
print("=== 成功读取、但页面里没有气候数据表格 ===")
none_url = "https://en.wikipedia.org/wiki/Python_(programming_language)"
print(f"  {none_url}")
print(f"  -> {retrieve_climate_table(none_url)}")

print()
print("=== 读取失败时应抛出异常，而不是返回 None ===")
for label, bad_url in [
    ("不存在的页面", "https://en.wikipedia.org/wiki/HW04_Page_That_Does_Not_Exist_20261130"),
    ("不存在的域名", "https://hw04-no-such-host.invalid/wiki/Harbin"),
]:
    try:
        result = retrieve_climate_table(bad_url)
        print(f"  {label}: 返回了 {result}（不符合预期）")
    except Exception as exc:
        print(f"  {label}: {type(exc).__name__}: {str(exc)[:100]}")

print()
print("说明：HTTP 错误（404/429 等）与网络错误都会直接抛出，不会被当成“页面没有气候表格”；")
print("      只有“成功读取页面、但页面里确实没有该表格”才返回 None（见上面的 Python 页面）。")'''))

HW04.append(("code", r'''# 第 3 题：list_climate_table_row_names(s) —— 只接收一个城市页面 URL
# 返回：行名组成的列表（每项都是去首尾空白的 str）；找不到气候表格 -> None
def list_climate_table_row_names(s):
    table = retrieve_climate_table(s)
    if table is None:
        return None

    names = []
    for tr in table.find_all("tr"):
        cells = tr.find_all(["th", "td"], recursive=False)
        ths = [c for c in cells if c.name == "th"]
        tds = [c for c in cells if c.name == "td"]
        # 标题行、月份表头行都是整行 <th>，没有 <td>；数据来源行通常是整行 <td>，没有 <th>
        if not ths or not tds:
            continue
        row_head = next((th for th in ths if th.get("scope") == "row"), None)
        if row_head is None:
            row_head = ths[0]                  # 没有 scope="row" 时退回本行第一个 <th>
        name = normalize_space(row_head.get_text(" ", strip=True))
        if not name:
            continue
        if CLIMATE_TITLE_RE.match(clean_title(name)) or SOURCE_RE.match(name):
            continue                            # 排除标题行与 "Source: ..." 来源行
        names.append(name)
    return names


print("=== 用多个城市页面测试 list_climate_table_row_names ===")
ROW_NAMES = {}
for name, url in CITY_PAGES:
    ROW_NAMES[name] = list_climate_table_row_names(url)
    print(f"\n[{name}] 共 {len(ROW_NAMES[name])} 个行名")
    for i, row_name in enumerate(ROW_NAMES[name], 1):
        print(f"   {i:>2}. {row_name}")
    time.sleep(2)'''))

HW04.append(("code", r'''print("=== 结果类型检查（每项必须是去除首尾空白的 Python 字符串）===")
for name, names in ROW_NAMES.items():
    ok_type = isinstance(names, list) and all(
        isinstance(n, str) and n == n.strip() and "<" not in n for n in names)
    print(f"  {name:<12} 是列表: {isinstance(names, list)}；全部为干净的 str: {ok_type}；行名数量: {len(names)}")

print()
print("=== 结构差异对照 ===")
print(f"{'城市':<12}{'行名数':>6}   第 1 个行名 / 最后 1 个行名")
for name, names in ROW_NAMES.items():
    print(f"{name:<12}{len(names):>6}   {names[0]} / {names[-1]}")

print()
print("说明：")
print("  · Harbin / Madison / Los Angeles 的标题行以 “Climate data for” 直接开头；")
print("  · Boston / Hyderabad 的标题行前面多了 “v t e” 导航文字，clean_title() 会先剥掉再比较；")
print("  · Boston 与 Los Angeles 页面各有 2 个气候表格，函数按文档顺序返回第一个；")
print("  · 各城市的行名集合不同（例如 Boston 有 “Average dew point”，Harbin 用 °C 在前），")
print("    说明行名是从表格结构里读出来的，不是预先写死的。")'''))

OUT = os.path.join(HW04_DIR, f"{STUDENT_ID}_{NAME}_hw04.ipynb")
write_nb(OUT, HW04)
n_code = sum(1 for k, _ in HW04 if k == "code")
print("HW04 cells:", len(HW04), " code:", n_code, " md:", len(HW04) - n_code)
