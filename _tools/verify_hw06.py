# -*- coding: utf-8 -*-
"""Independent checks for HW06 deliverables.

Re-derives every answer from the SQLite files with plain Python / SQL, executes
the notebook's code cells in an isolated namespace to exercise the submitted
functions, and compares with the recorded notebook outputs.

Run:  python _tools/verify_hw06.py
"""
import contextlib
import io
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HW06 = os.path.join(ROOT, "HW06")
NB = os.path.join(HW06, "20244080305_郭乾威_hw06.ipynb")
BIG10_DB = os.path.join(HW06, "big10.db")
CHINOOK_DB = os.path.join(HW06, "Chinook_Sqlite.sqlite")

failures = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))
    if not ok:
        failures.append(name)


# ---------------------------------------------------------------- notebook
with open(NB, encoding="utf-8") as fh:
    nb = json.load(fh)

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
check("代码单元数为 8", len(code_cells) == 8, f"{len(code_cells)}")
counts = [c.get("execution_count") for c in code_cells]
check("execution_count 从 1 连续递增", counts == list(range(1, len(code_cells) + 1)), str(counts))
errors = [o for c in code_cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
check("无 error 输出", not errors, str(len(errors)))

all_text = "".join(
    "".join(o.get("text", "")) for c in code_cells for o in c.get("outputs", [])
    if o.get("output_type") == "stream"
)
check("输出中包含 [Conda 环境] exp03", "[Conda 环境] exp03" in all_text)
first_code = "".join(code_cells[0]["source"])
check("第 1 个代码单元学号为 20244080305", "STUDENT_ID = 20244080305" in first_code)
check("第 2 个代码单元没有 # bonjour（本题无此要求）",
      not any("bonjour" in "".join(c["source"]) for c in code_cells))

# ---------------------------------------------------------------- big10.db
check("big10.db 存在", os.path.isfile(BIG10_DB))
with sqlite3.connect(BIG10_DB) as conn:
    tables = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()]
    cols = [r[1] for r in conn.execute("PRAGMA table_info(t_big10west)").fetchall()]
    rows = conn.execute(
        "SELECT ID, University, City, State, Founded FROM t_big10west ORDER BY ID").fetchall()

check("big10.db 只含用户表 t_big10west", tables == ["t_big10west"], str(tables))
check("t_big10west 五列顺序正确", cols == ["ID", "University", "City", "State", "Founded"], str(cols))

EXPECTED_BIG10 = [
    (101, "伊利诺伊大学", "厄巴纳", "伊利诺伊州", 1867),
    (202, "爱荷华大学", "爱荷华城", "爱荷华州", 1847),
    (303, "明尼苏达大学", "明尼阿波利斯", "明尼苏达州", 1851),
    (404, "内布拉斯加大学", "林肯", "内布拉斯加州", 1869),
    (505, "西北大学", "埃文斯顿", "伊利诺伊州", 1851),
    (606, "普渡大学", "西拉法叶", "印第安纳州", 1869),
    (707, "威斯康星大学", "麦迪逊", "威斯康星州", 1848),
]
check("t_big10west 七行数据与题目一致（威斯康星大学已更正为 1848）",
      rows == EXPECTED_BIG10, str(rows[-1]) if rows else "no rows")

# ---------------------------------------------------------------- Chinook 基础
check("Chinook_Sqlite.sqlite 存在", os.path.isfile(CHINOOK_DB))
with sqlite3.connect(CHINOOK_DB) as conn:
    expected_tables = sorted(r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall())
    albums = conn.execute("SELECT AlbumId, Title FROM Album ORDER BY AlbumId").fetchall()
    tracks = conn.execute(
        "SELECT t.TrackId, t.Name, t.UnitPrice, a.Title "
        "FROM Track AS t JOIN Album AS a ON t.AlbumId = a.AlbumId ORDER BY t.TrackId"
    ).fetchall()
    n_expected = len(expected_tables)

check("独立查询 Chinook 表数量为 11", n_expected == 11, str(n_expected))
check("独立查询表名列表", expected_tables == [
    "Album", "Artist", "Customer", "Employee", "Genre", "Invoice", "InvoiceLine",
    "MediaType", "Playlist", "PlaylistTrack", "Track"], str(expected_tables))

# ---------------------------------------------------------------- 执行代码单元
# 切到 HW06 目录，模拟 Notebook 在当前工作目录下运行（数据库均用相对路径）
ns = {}
os.chdir(HW06)
with contextlib.redirect_stdout(io.StringIO()):
    for cell in code_cells:
        exec(compile("".join(cell["source"]), f"<cell {cell['id']}>", "exec"), ns)

check("n_tables 等于独立查询结果 11", ns.get("n_tables") == n_expected, repr(ns.get("n_tables")))
check("table_names 等于独立查询结果", ns.get("table_names") == expected_tables, repr(ns.get("table_names")))

# ---------------------------------------------------------------- big10_correction
correction = ns.get("big10_correction")
check("big10_correction 是字符串", isinstance(correction, str), type(correction).__name__)
if isinstance(correction, str):
    check("big10_correction 是 UPDATE 语句且把年份改为 1848",
          correction.strip().upper().startswith("UPDATE") and "1848" in correction, correction)
    # 用带错误年份 1849 的内存数据库独立验证该 SQL 的更正效果
    mem = sqlite3.connect(":memory:")
    mem.execute("CREATE TABLE t_big10west (ID INTEGER PRIMARY KEY, University TEXT, "
                "City TEXT, State TEXT, Founded INTEGER)")
    wrong_rows = [list(r) for r in EXPECTED_BIG10]
    wrong_rows[-1][4] = 1849
    mem.executemany("INSERT INTO t_big10west VALUES (?, ?, ?, ?, ?)", wrong_rows)
    cur = mem.execute(correction)
    mem.commit()
    after = mem.execute(
        "SELECT ID, University, City, State, Founded FROM t_big10west ORDER BY ID").fetchall()
    mem.close()
    check("对含 1849 的副本执行 big10_correction 后仅威斯康星大学变为 1848",
          cur.rowcount == 1 and after == EXPECTED_BIG10,
          f"rowcount={cur.rowcount}, last={after[-1] if after else None}")

# ---------------------------------------------------------------- 三个查询函数
list_album_ids_by_letter = ns.get("list_album_ids_by_letter")
list_song_ids_by_album_letter = ns.get("list_song_ids_by_album_letter")
total_cost_by_album_letter = ns.get("total_cost_by_album_letter")
check("三个查询函数都已定义",
      all(callable(f) for f in (list_album_ids_by_letter, list_song_ids_by_album_letter,
                                total_cost_by_album_letter)))

letters = "abcdefghijklmnopqrstuvwxyz"
album_ok = song_ok = cost_ok = True
for ch in letters:
    exp_albums = [aid for aid, title in albums if title[:1].upper() == ch.upper()]
    exp_songs = [tid for tid, _, _, title in tracks if title[:1].upper() == ch.upper()]
    exp_cost = round(sum(price for _, _, price, title in tracks
                         if title[:1].upper() == ch.upper()), 2)
    got_albums = list_album_ids_by_letter(ch)
    got_songs = list_song_ids_by_album_letter(ch)
    got_cost = total_cost_by_album_letter(ch)
    if got_albums != exp_albums or list_album_ids_by_letter(ch.upper()) != exp_albums:
        album_ok = False
        print("   mismatch album", ch, got_albums, exp_albums)
    if got_songs != exp_songs or list_song_ids_by_album_letter(ch.upper()) != exp_songs:
        song_ok = False
        print("   mismatch song", ch, got_songs[:5], exp_songs[:5])
    if abs(got_cost - exp_cost) > 1e-9 or abs(total_cost_by_album_letter(ch.upper()) - exp_cost) > 1e-9:
        cost_ok = False
        print("   mismatch cost", ch, got_cost, exp_cost)

check("list_album_ids_by_letter 对 a-z 及大写字母与独立过滤完全一致", album_ok)
check("list_song_ids_by_album_letter 对 a-z 及大写字母与独立连接过滤完全一致", song_ok)
check("total_cost_by_album_letter 对 a-z 及大写字母与独立累加完全一致", cost_ok)

check("list_album_ids_by_letter('a') 32 张", list_album_ids_by_letter("a") ==
      [aid for aid, title in albums if title[:1].upper() == "A"]
      and len(list_album_ids_by_letter("a")) == 32, str(len(list_album_ids_by_letter("a"))))
check("list_song_ids_by_album_letter('a') 369 首",
      len(list_song_ids_by_album_letter("a")) == 369,
      str(len(list_song_ids_by_album_letter("a"))))
check("total_cost_by_album_letter('a') = 366.31",
      total_cost_by_album_letter("a") == 366.31, repr(total_cost_by_album_letter("a")))
check("'z' 返回 Zooropa 的 10 首歌", list_song_ids_by_album_letter("z") == list(range(3028, 3038)))
check("total_cost_by_album_letter('z') = 9.90", total_cost_by_album_letter("z") == 9.9)

# 通配符按字面处理，空匹配返回空列表 / 0.0
for ch in ["x", "%", "_", "1", ".", "["]:
    exp_albums = [aid for aid, title in albums if title[:1].upper() == ch.upper()]
    exp_songs = [tid for tid, _, _, title in tracks if title[:1].upper() == ch.upper()]
    if not (list_album_ids_by_letter(ch) == exp_albums
            and list_song_ids_by_album_letter(ch) == exp_songs):
        check(f"字符 {ch!r} 的匹配结果正确", False)
        break
else:
    check("通配符 %、_ 与数字/符号按字面字符匹配", True)
check("无匹配字符返回空列表 / 0.0",
      list_album_ids_by_letter("x") == [] and list_song_ids_by_album_letter("x") == []
      and total_cost_by_album_letter("x") == 0.0)

# 异常检查
def raises(func, arg, exc_type):
    try:
        func(arg)
    except exc_type:
        return True
    except Exception:
        return False
    return False

check("非字符串输入抛 TypeError",
      all(raises(f, arg, TypeError) for f in (list_album_ids_by_letter,
          list_song_ids_by_album_letter, total_cost_by_album_letter)
          for arg in (1, None, ["a"], 3.14)))
check("长度不为 1 的字符串抛 ValueError",
      all(raises(f, arg, ValueError) for f in (list_album_ids_by_letter,
          list_song_ids_by_album_letter, total_cost_by_album_letter)
          for arg in ("", "ab", "ABC")))

# ---------------------------------------------------------------- 输出文本
for token in ("n_tables = 11", "table_names = ['Album'", "366.31", "9.90",
              "big10_correction", "1848", "Zooropa"):
    check(f"Notebook 输出包含 {token!r}", token in all_text)

print()
if failures:
    print(f"{len(failures)} CHECK(S) FAILED:")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
