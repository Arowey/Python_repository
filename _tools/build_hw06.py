# -*- coding: utf-8 -*-
"""Generate the HW06 deliverable notebook (no execution).

Run:  python _tools/build_hw06.py
Then execute in place with _tools/run_nb.py.
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
HW06_DIR = os.path.join(ROOT, "HW06")

STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"hw06-{i:03d}"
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


HW06 = []

# =====================================================================
# 封面
# =====================================================================
HW06.append(("md", f"""# 作业6：SQL 数据库

- 作者：丁平尖
- 完成人：{NAME}（学号 {STUDENT_ID}）
- 作业编号：**06**
- Notebook 文件名：`{STUDENT_ID}_{NAME}_hw06.ipynb`

> 本 Notebook 按题目顺序完成两部分：**热身：sqlite3**（Big 10 联盟西部分区大学信息表）
> 与 **关系型数据库与 SQL**（Chinook SQLite 数据库）。每道编程题都给出实现与测试用例，
> 题号、思路要点写在对应代码单元的注释里，代码单元保留真实运行输出。
> 引用数据库文件时均使用当前工作目录下的相对路径（`big10.db`、`Chinook_Sqlite.sqlite`）。
> 运行环境为独立的 conda 环境 `exp03`（Python 3.12，不是 base 环境），提交前已重启内核、
> 从上到下运行全部代码。"""))

# =====================================================================
# 第 1 个代码单元：任务书给定的身份信息模板
# =====================================================================
HW06.append(("code", """import hashlib
import os
import platform
import uuid

# 修改为自己的学号
STUDENT_ID = 20244080305
CONDA_ENV = os.environ.get("CONDA_DEFAULT_ENV")
print(f"[Conda 环境] {CONDA_ENV}")
MACHINE_FP = hashlib.sha256(
    f"{platform.node()}|{platform.machine()}|{platform.system()}|{uuid.getnode()}".encode()
).hexdigest()[:16]
RUN_ID = f"{STUDENT_ID}-{MACHINE_FP}"
print(f"[学号]       {STUDENT_ID}")
print(f"[机器指纹] {MACHINE_FP}")
print(f"[RUN_ID]   {RUN_ID}")"""))

# =====================================================================
# 热身：sqlite3
# =====================================================================
HW06.append(("md", "## 热身：sqlite3"))

HW06.append(("code", '''# 热身 1：使用 sqlite3 创建数据库文件 big10.db，包含表 t_big10west
#   - 五列：ID、University、City、State、Founded
#   - 七行：与题目表格中的 Big 10 西部分区七所大学一一对应
#   - 使用相对路径；重复运行 Notebook 时先删表再重建，保证结果一致
import sqlite3

DB_PATH = "big10.db"
BIG10_ROWS = [
    (101, "伊利诺伊大学", "厄巴纳", "伊利诺伊州", 1867),
    (202, "爱荷华大学", "爱荷华城", "爱荷华州", 1847),
    (303, "明尼苏达大学", "明尼阿波利斯", "明尼苏达州", 1851),
    (404, "内布拉斯加大学", "林肯", "内布拉斯加州", 1869),
    (505, "西北大学", "埃文斯顿", "伊利诺伊州", 1851),
    (606, "普渡大学", "西拉法叶", "印第安纳州", 1869),
    (707, "威斯康星大学", "麦迪逊", "威斯康星州", 1849),
]

with sqlite3.connect(DB_PATH) as conn:
    conn.execute("DROP TABLE IF EXISTS t_big10west")
    conn.execute(
        """
        CREATE TABLE t_big10west (
            ID         INTEGER PRIMARY KEY,
            University TEXT    NOT NULL,
            City       TEXT    NOT NULL,
            State      TEXT    NOT NULL,
            Founded    INTEGER NOT NULL
        )
        """
    )
    conn.executemany(
        "INSERT INTO t_big10west (ID, University, City, State, Founded) "
        "VALUES (?, ?, ?, ?, ?)",
        BIG10_ROWS,
    )
    conn.commit()

# 测试用例：检查表结构、行数与七行数据
with sqlite3.connect(DB_PATH) as conn:
    user_tables = [
        row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
        ).fetchall()
    ]
    columns = conn.execute("PRAGMA table_info(t_big10west)").fetchall()
    rows = conn.execute(
        "SELECT ID, University, City, State, Founded FROM t_big10west ORDER BY ID"
    ).fetchall()

print(f"数据库文件：{DB_PATH}")
print("数据库中的用户表：", user_tables)
print("表 t_big10west 的列：", [c[1] for c in columns])
print(f"共 {len(rows)} 行：")
for row in rows:
    print("  ", row)

assert user_tables == ["t_big10west"]           # 不计 SQLite 自动生成的元信息表
assert [c[1] for c in columns] == ["ID", "University", "City", "State", "Founded"]
assert rows == BIG10_ROWS and len(rows) == 7
print("PASS：big10.db / t_big10west 创建成功（5 列 7 行）")'''))

HW06.append(("code", '''# 热身 2：表中威斯康星大学的成立年份应为 1848（原表误写为 1849）
#   把用于更正对应记录的 SQL 命令保存到字符串变量 big10_correction 中，再执行它检查
big10_correction = (
    "UPDATE t_big10west SET Founded = 1848 "
    "WHERE University = '威斯康星大学' AND Founded = 1849"
)
print("big10_correction =", repr(big10_correction))

# 执行更正命令并核对结果
with sqlite3.connect(DB_PATH) as conn:
    cur = conn.execute(big10_correction)
    conn.commit()
    affected = cur.rowcount
    corrected = conn.execute(
        "SELECT ID, University, City, State, Founded FROM t_big10west "
        "WHERE University = '威斯康星大学'"
    ).fetchall()
    still_1849 = conn.execute(
        "SELECT COUNT(*) FROM t_big10west WHERE Founded = 1849"
    ).fetchone()[0]

print("受影响行数：", affected)
print("更正后的威斯康星大学记录：", corrected)
print("表中仍为 1849 年的记录数：", still_1849)
assert isinstance(big10_correction, str)
assert affected == 1 and still_1849 == 0
assert corrected == [(707, "威斯康星大学", "麦迪逊", "威斯康星州", 1848)]
print("PASS：big10_correction 已把威斯康星大学的 Founded 由 1849 更正为 1848")'''))

# =====================================================================
# 关系型数据库与 SQL
# =====================================================================
HW06.append(("md", """## 关系型数据库与 SQL

本题使用 Python 内置的 `sqlite3` 包与 Chinook SQLite 数据库交互。数据库文件
`Chinook_Sqlite.sqlite` 已放在当前工作目录（与 Notebook 同目录），Notebook 中全部用相对路径访问。"""))

HW06.append(("code", '''# 关系型数据库 1：加载数据库，查询其中有多少个表格，保存到变量 n_tables
# 关系型数据库 2：通过 sqlite3 查询表格名称，保存为字符串列表 table_names（不是手写）
import sqlite3
from pathlib import Path

CHINOOK_PATH = "Chinook_Sqlite.sqlite"
assert Path(CHINOOK_PATH).is_file(), f"当前目录下缺少 {CHINOOK_PATH}"


def connect_chinook():
    """连接当前工作目录下的 Chinook 数据库（调用方用 with 关闭连接）。"""
    return sqlite3.connect(CHINOOK_PATH)


with connect_chinook() as conn:
    # 排除 sqlite_% 开头的 SQLite 内部元信息表，只统计用户表
    n_tables = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    ).fetchone()[0]
    table_names = [
        row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
    ]

print(f"数据库文件：{CHINOOK_PATH}（{Path(CHINOOK_PATH).stat().st_size} 字节）")
print("n_tables =", n_tables)
print("table_names =", table_names)

# 测试用例：类型正确、数量一致，并且每一张表都能实际查询行数
assert isinstance(n_tables, int) and n_tables == 11
assert isinstance(table_names, list) and all(isinstance(name, str) for name in table_names)
assert len(table_names) == n_tables
with connect_chinook() as conn:
    for name in table_names:
        cnt = conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        print(f"  {name:<14s} {cnt:>5d} 行")
print("PASS：n_tables 与 table_names 均由 sqlite3 查询得到，11 张表均可访问")'''))

HW06.append(("code", '''# 关系型数据库 3：编写函数 list_album_ids_by_letter(letter)
#   - letter 是长度为 1 的字符串；查找 Album.Title 以该字符开头的专辑，返回 AlbumId 列表
#   - 忽略大小写（a 与 A 结果相同）；按 AlbumId 升序返回
#   - 用 SUBSTR(Title, 1, 1) 取首字符比较，而不是 LIKE，避免 % 和 _ 被当成通配符
#   - 输入检查：非字符串抛 TypeError，长度不为 1 抛 ValueError


def validate_letter(letter):
    """检查 letter 必须是长度为 1 的字符串，否则抛出适当的异常。"""
    if not isinstance(letter, str):
        raise TypeError(f"letter 必须是长度为 1 的字符串，收到 {type(letter).__name__}")
    if len(letter) != 1:
        raise ValueError(f"letter 的长度必须为 1，收到长度 {len(letter)}：{letter!r}")
    return letter


def check_raises(func, arg, exc_type):
    """测试工具：调用 func(arg) 应当抛出 exc_type，打印 PASS/FAIL。"""
    try:
        func(arg)
    except exc_type as exc:
        print(f"  PASS  {func.__name__}({arg!r}) 抛出 {type(exc).__name__}: {exc}")
        return True
    except Exception as exc:
        print(f"  FAIL  {func.__name__}({arg!r}) 抛出 {type(exc).__name__}，"
              f"期望 {exc_type.__name__}")
        return False
    print(f"  FAIL  {func.__name__}({arg!r}) 未抛出异常，期望 {exc_type.__name__}")
    return False


def list_album_ids_by_letter(letter):
    """返回 Album.Title 以 letter 开头的专辑 AlbumId 列表（忽略大小写）。"""
    validate_letter(letter)
    with connect_chinook() as conn:
        rows = conn.execute(
            """
            SELECT AlbumId
            FROM Album
            WHERE UPPER(SUBSTR(Title, 1, 1)) = UPPER(?)
            ORDER BY AlbumId
            """,
            (letter,),
        ).fetchall()
    return [row[0] for row in rows]


print("测试 1：忽略大小写，a 与 A 返回相同的 AlbumId 列表")
a_albums = list_album_ids_by_letter("a")
A_albums = list_album_ids_by_letter("A")
print(f"  'a' 共 {len(a_albums)} 张专辑，前 8 个 AlbumId：{a_albums[:8]}")
print(f"  'A' 共 {len(A_albums)} 张专辑，与 'a' 相同：{a_albums == A_albums}")
assert a_albums == A_albums and len(a_albums) > 0

print("测试 2：与 Python 端逐条过滤 Album 表的结果一致")
with connect_chinook() as conn:
    all_albums = conn.execute("SELECT AlbumId, Title FROM Album ORDER BY AlbumId").fetchall()
expected_a = [aid for aid, title in all_albums if title[:1].upper() == "A"]
assert a_albums == expected_a
print(f"  独立过滤得到 {len(expected_a)} 张，与函数结果一致")

print("测试 3：没有对应专辑的字符返回空列表（% 与 _ 按字面字符处理，不当作通配符）")
for ch in ["x", "%", "_", "1"]:
    got = list_album_ids_by_letter(ch)
    print(f"  list_album_ids_by_letter({ch!r}) -> {got}")
    assert got == []

print("测试 4：非法输入抛出适当异常")
assert check_raises(list_album_ids_by_letter, 1, TypeError)
assert check_raises(list_album_ids_by_letter, None, TypeError)
assert check_raises(list_album_ids_by_letter, ["a"], TypeError)
assert check_raises(list_album_ids_by_letter, "", ValueError)
assert check_raises(list_album_ids_by_letter, "ab", ValueError)
print("PASS：list_album_ids_by_letter 全部测试通过")'''))

HW06.append(("code", '''# 关系型数据库 4：编写函数 list_song_ids_by_album_letter(letter)
#   - 查找所属专辑标题（Album.Title）以 letter 开头的歌曲，返回 Track.TrackId 列表
#   - 匹配的是专辑标题而不是歌曲标题：通过 Track.AlbumId = Album.AlbumId 连接两张表
#   - 忽略大小写，输入检查与上一题相同；按 TrackId 升序返回


def list_song_ids_by_album_letter(letter):
    """返回所属专辑标题以 letter 开头的歌曲 TrackId 列表（忽略大小写）。"""
    validate_letter(letter)
    with connect_chinook() as conn:
        rows = conn.execute(
            """
            SELECT t.TrackId
            FROM Track AS t
            JOIN Album AS a ON t.AlbumId = a.AlbumId
            WHERE UPPER(SUBSTR(a.Title, 1, 1)) = UPPER(?)
            ORDER BY t.TrackId
            """,
            (letter,),
        ).fetchall()
    return [row[0] for row in rows]


print("测试 1：忽略大小写，a 与 A 返回相同的 TrackId 列表")
a_songs = list_song_ids_by_album_letter("a")
A_songs = list_song_ids_by_album_letter("A")
print(f"  'a' 共 {len(a_songs)} 首歌，前 8 个 TrackId：{a_songs[:8]}")
print(f"  'A' 共 {len(A_songs)} 首歌，与 'a' 相同：{a_songs == A_songs}")
assert a_songs == A_songs and len(a_songs) > 0
assert len(a_songs) == len(set(a_songs))

print("测试 2：与 Python 端连接两表后逐条过滤的结果一致")
with connect_chinook() as conn:
    all_tracks = conn.execute(
        "SELECT t.TrackId, a.Title FROM Track AS t "
        "JOIN Album AS a ON t.AlbumId = a.AlbumId ORDER BY t.TrackId"
    ).fetchall()
expected_songs = [tid for tid, title in all_tracks if title[:1].upper() == "A"]
assert a_songs == expected_songs
print(f"  独立连接过滤得到 {len(expected_songs)} 首，与函数结果一致")

print("测试 3：匹配的是专辑标题而不是歌曲标题（'z' -> 专辑 Zooropa 的 10 首歌）")
z_songs = list_song_ids_by_album_letter("z")
with connect_chinook() as conn:
    z_rows = conn.execute(
        "SELECT t.TrackId, t.Name, a.Title FROM Track AS t "
        "JOIN Album AS a ON t.AlbumId = a.AlbumId "
        "WHERE UPPER(SUBSTR(a.Title, 1, 1)) = 'Z' ORDER BY t.TrackId"
    ).fetchall()
print("  Zooropa 专辑歌曲：", [(tid, name) for tid, name, _ in z_rows])
print("  返回的 TrackId：", z_songs)
assert z_songs == [row[0] for row in z_rows]
assert any(not name.upper().startswith("Z") for _, name, _ in z_rows)  # 歌名不以 Z 开头也被选中
assert z_songs == list(range(3028, 3038))

print("测试 4：没有对应专辑的字符返回空列表")
for ch in ["x", "%", "_"]:
    assert list_song_ids_by_album_letter(ch) == []
print("  'x' / '%' / '_' -> []")

print("测试 5：非法输入抛出适当异常")
assert check_raises(list_song_ids_by_album_letter, 1, TypeError)
assert check_raises(list_song_ids_by_album_letter, None, TypeError)
assert check_raises(list_song_ids_by_album_letter, "", ValueError)
assert check_raises(list_song_ids_by_album_letter, "ab", ValueError)
print("PASS：list_song_ids_by_album_letter 全部测试通过")'''))

HW06.append(("code", '''# 关系型数据库 5：编写函数 total_cost_by_album_letter(letter)
#   - 查找所属专辑标题（Album.Title）以 letter 开头的所有歌曲
#   - 把这些歌曲的 Track.UnitPrice 相加，返回购买这些歌曲各一首的总成本
#   - 不是按专辑数量或专辑价格计算；忽略大小写，并进行与上两题相同的输入检查


def total_cost_by_album_letter(letter):
    """返回所属专辑标题以 letter 开头的全部歌曲各买一首的总成本（保留 2 位小数）。"""
    validate_letter(letter)
    with connect_chinook() as conn:
        total = conn.execute(
            """
            SELECT COALESCE(SUM(t.UnitPrice), 0)
            FROM Track AS t
            JOIN Album AS a ON t.AlbumId = a.AlbumId
            WHERE UPPER(SUBSTR(a.Title, 1, 1)) = UPPER(?)
            """,
            (letter,),
        ).fetchone()[0]
    return round(float(total), 2)


print("测试 1：忽略大小写，a 与 A 的总成本相同")
a_cost = total_cost_by_album_letter("a")
A_cost = total_cost_by_album_letter("A")
print(f"  total_cost_by_album_letter('a') = {a_cost:.2f}")
print(f"  total_cost_by_album_letter('A') = {A_cost:.2f}")
assert a_cost == A_cost

print("测试 2：与逐首累加 Track.UnitPrice 的结果一致")
with connect_chinook() as conn:
    price_rows = conn.execute(
        "SELECT t.UnitPrice, a.Title FROM Track AS t "
        "JOIN Album AS a ON t.AlbumId = a.AlbumId ORDER BY t.TrackId"
    ).fetchall()
expected_cost = round(
    sum(price for price, title in price_rows if title[:1].upper() == "A"), 2
)
a_count = sum(1 for _, title in price_rows if title[:1].upper() == "A")
assert abs(a_cost - expected_cost) < 1e-9
print(f"  独立累加 {a_count} 首歌的 UnitPrice 得到 {expected_cost:.2f}，与函数结果一致")

print("测试 3：Zooropa 专辑（10 首 × 0.99 = 9.90）")
z_cost = total_cost_by_album_letter("z")
print(f"  total_cost_by_album_letter('z') = {z_cost:.2f}")
assert z_cost == 9.9

print("测试 4：没有对应专辑的字符返回 0.0")
for ch in ["x", "%", "_"]:
    assert total_cost_by_album_letter(ch) == 0.0
print("  'x' / '%' / '_' -> 0.0")

print("测试 5：非法输入抛出适当异常")
assert check_raises(total_cost_by_album_letter, 1, TypeError)
assert check_raises(total_cost_by_album_letter, None, TypeError)
assert check_raises(total_cost_by_album_letter, ["a"], TypeError)
assert check_raises(total_cost_by_album_letter, "", ValueError)
assert check_raises(total_cost_by_album_letter, "ab", ValueError)
print("PASS：total_cost_by_album_letter 全部测试通过")'''))

# =====================================================================
# 结果汇总
# =====================================================================
HW06.append(("md", "## 结果汇总"))

HW06.append(("code", '''# 汇总全部结果，并再次核对数据库文件与关键变量
print("=" * 64)
print("HW06 结果汇总")
print("=" * 64)

with sqlite3.connect(DB_PATH) as conn:
    user_tables = [
        row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
        ).fetchall()
    ]
    big10_rows = conn.execute(
        "SELECT ID, University, City, State, Founded FROM t_big10west ORDER BY ID"
    ).fetchall()

print(f"big10.db 中的用户表：{user_tables}")
for row in big10_rows:
    print("  ", row)
print(f"更正 SQL：{big10_correction}")
print()
print(f"Chinook 表格数量 n_tables = {n_tables}")
print(f"Chinook 表格名称 table_names = {table_names}")
print(f"首字母 'a'：{len(list_album_ids_by_letter('a'))} 张专辑，"
      f"{len(list_song_ids_by_album_letter('a'))} 首歌，"
      f"总成本 {total_cost_by_album_letter('a'):.2f}")
print(f"首字母 'z'：{len(list_album_ids_by_letter('z'))} 张专辑，"
      f"{len(list_song_ids_by_album_letter('z'))} 首歌，"
      f"总成本 {total_cost_by_album_letter('z'):.2f}")

assert user_tables == ["t_big10west"]
assert big10_rows[-1] == (707, "威斯康星大学", "麦迪逊", "威斯康星州", 1848)
assert n_tables == 11 and len(table_names) == 11
print("PASS：全部结果汇总校验通过")'''))


if __name__ == "__main__":
    write_nb(os.path.join(HW06_DIR, f"{STUDENT_ID}_{NAME}_hw06.ipynb"), HW06)
