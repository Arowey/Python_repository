# -*- coding: utf-8 -*-
"""Independent acceptance checks for the HW02 deliverable.

The checks do NOT trust the notebook's own test output: they re-read the saved
.ipynb and re-execute its code in a fresh namespace, then run a separate test
battery written from scratch (including independent reference implementations).
Console output is ASCII-only so it stays readable in the Windows terminal.
"""
import io
import json
import os
import re
import sys
from contextlib import redirect_stdout

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
NB = os.path.join(ROOT, "HW02", "20244080305_郭乾威_hw02.ipynb")
SID, NAME = "20244080305", "郭乾威"

failures = []


def check(label, cond, detail=""):
    ok = "PASS" if cond else "FAIL"
    if not cond:
        failures.append(label)
    line = f"[{ok}] {label}"
    if detail:
        line += "  " + detail
    print(line)


def expect_raises(label, func, exc_type):
    """The callable must raise exc_type (and nothing else)."""
    try:
        func()
    except exc_type:
        check(label, True)
        return
    except Exception as exc:  # noqa: BLE001
        check(label, False, f"wrong exception {type(exc).__name__}")
        return
    check(label, False, "no exception raised")


def cell_text(cell):
    src = cell["source"]
    return src if isinstance(src, str) else "\n".join(src)


def stream_text(cell):
    parts = []
    for out in cell.get("outputs", []):
        if out.get("output_type") == "stream":
            t = out.get("text", "")
            parts.append(t if isinstance(t, str) else "".join(t))
        elif out.get("output_type") == "execute_result":
            data = out.get("data", {})
            t = data.get("text/plain", "")
            parts.append(t if isinstance(t, str) else "".join(t))
    return "".join(parts)


print("=" * 72)
print("HW02 acceptance checks")
print("=" * 72)

# ------------------------------------------------------------------ files
print("\n=== 1. files ===")
check("deliverable path is HW02/20244080305_郭乾威_hw02.ipynb", os.path.isfile(NB), NB)
check("HW02/HW02.pdf untouched (exists)",
      os.path.isfile(os.path.join(ROOT, "HW02", "HW02.pdf")))
check("HW01 deliverable still exists",
      os.path.isfile(os.path.join(ROOT, "HW01", "20244080305_郭乾威_hw01.ipynb")))

with open(NB, encoding="utf-8") as fh:
    raw = fh.read()
nb = json.loads(raw)

# ------------------------------------------------------------- structure
print("\n=== 2. notebook structure ===")
md_cells = [c for c in nb["cells"] if c["cell_type"] == "markdown"]
code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
check("nbformat is 4.5", nb.get("nbformat") == 4 and nb.get("nbformat_minor") == 5,
      f'{nb.get("nbformat")}.{nb.get("nbformat_minor")}')
check("kernelspec name is exp01", nb["metadata"]["kernelspec"]["name"] == "exp01")
check("kernelspec display is Python (exp01)",
      nb["metadata"]["kernelspec"]["display_name"] == "Python (exp01)")
check("markdown cells are only the big headings", len(md_cells) == 5, f"{len(md_cells)} md cells")
check("has code cells", len(code_cells) == 16, f"{len(code_cells)} code cells")

counts = [c.get("execution_count") for c in code_cells]
check("all code cells have integer execution_count",
      all(isinstance(x, int) for x in counts))
check("execution_count is 1..N contiguous", counts == list(range(1, len(code_cells) + 1)),
      str(counts))

no_output = [i for i, c in enumerate(code_cells) if not c.get("outputs")]
check("every code cell has outputs", not no_output, f"empty indexes={no_output}")

blank_output = []
for i, c in enumerate(code_cells):
    if not stream_text(c).strip():
        blank_output.append(i)
check("every code cell emits non-empty text output", not blank_output,
      f"blank indexes={blank_output}")

errors = [(i, o.get("ename"), o.get("evalue"))
          for i, c in enumerate(code_cells)
          for o in c.get("outputs", []) if o.get("output_type") == "error"]
check("no error outputs", not errors, str(errors[:3]))

# ------------------------------------------------------------------ identity
print("\n=== 3. identity cell (code cell #1) ===")
identity_src = cell_text(code_cells[0])
check("first code cell sets STUDENT_ID = 20244080305",
      "STUDENT_ID = 20244080305" in identity_src)
check("first code cell keeps PDF imports",
      all(tok in identity_src for tok in ("import hashlib", "import os",
                                          "import platform", "import uuid")))
check("no template id 20190010 anywhere in notebook", "20190010" not in raw)
identity_out = stream_text(code_cells[0])
check("identity output shows [Conda 环境] exp01", "[Conda 环境] exp01" in identity_out,
      ascii(identity_out[:80]))
check("identity output shows student id", "20244080305" in identity_out)
check("identity output shows [机器指纹]",
      "[机器指纹]" in identity_out and "55af646a44854256" in identity_out)
check("identity output shows [RUN_ID] 20244080305-<fp>",
      "[RUN_ID]   20244080305-" in identity_out)

# --------------------------------------------------------- bonjour comment
print("\n=== 4. submission note: # bonjour in 2nd code cell ===")
second_src = cell_text(code_cells[1])
lines = second_src.splitlines()
check("2nd code cell has a standalone line '# bonjour'",
      any(ln.strip() == "# bonjour" for ln in lines))
check("'# bonjour' is the first line of 2nd code cell",
      bool(lines) and lines[0].strip() == "# bonjour", ascii(lines[0] if lines else ""))
check("1st code cell does NOT contain '# bonjour'", "# bonjour" not in identity_src)
check("2nd code cell defines is_palindrome", "def is_palindrome(" in second_src)

# ---------------------------------------------------------- markdown content
# 交付格式（本人确认）：Markdown 只保留大标题；题目编号/要点/关键结果写在代码注释里。
print("\n=== 5. markdown = big headings only; task map lives in code comments ===")
md_all = "\n".join(cell_text(c) for c in md_cells)
md_titles = [next((ln.strip() for ln in cell_text(c).splitlines() if ln.strip()), "")
             for c in md_cells]
check("markdown cells are only H1/H2 big headings",
      all(t.startswith("# ") or t.startswith("## ") for t in md_titles), str(md_titles))
check("no '###' sub-heading left in markdown", "###" not in md_all)
code_all = "\n".join(cell_text(c) for c in code_cells)
for needle, label in (
        ("## 字符串的乐趣", "strings section"),
        ("## 列表的乐趣", "lists section"),
        ("## 作为向量的元组", "tuple vectors section"),
        ("## 更多向量的乐趣", "Vector section"),
        ("# 字符串的乐趣 1：is_palindrome", "is_palindrome task comment"),
        ("# 字符串的乐趣 2：is_abecedarian", "is_abecedarian task comment"),
        ("# 字符串的乐趣 3：remove_vowels", "remove_vowels task comment"),
        ("# 列表的乐趣 1：list_reverse", "list_reverse task comment"),
        ("# 列表的乐趣 2：is_sorted", "is_sorted task comment (single pass)"),
        ("# 作为向量的元组 1：vec_scalar_mult", "vec_scalar_mult task comment"),
        ("# 作为向量的元组 2：vec_inner_product", "vec_inner_product task comment"),
        ("# 作为向量的元组 3：check_valid_mx", "check_valid_mx task comment"),
        ("# 作为向量的元组 4：mx_vec_mult", "mx_vec_mult task comment"),
        ("# 更多向量的乐趣 1：", "Vector.__init__ task comment"),
        ("# 更多向量的乐趣 2：", "class-vs-instance attribute answer comment"),
        ("# 更多向量的乐趣 3：", "comparison operators task comment"),
        ("# 更多向量的乐趣 4：", "Vector.dot task comment"),
        ("# 更多向量的乐趣 5：", "multiplication task comment"),
):
    pool = md_all if needle.startswith("## ") else code_all
    check(f"mentions: {label}", needle in pool)
check("class-vs-instance answer says 实例属性", "实例属性" in code_all)
check("lexicographic comparison explained in code", "字典序" in code_all)

# ------------------------------------------------- execute notebook code
print("\n=== 6. re-execute all notebook code in a fresh namespace ===")
os.environ.setdefault("CONDA_DEFAULT_ENV", "exp01")
ns = {"__name__": "__main__"}
exec_ok = True
for i, cell in enumerate(code_cells):
    src = cell_text(cell)
    try:
        with redirect_stdout(io.StringIO()):
            exec(compile(src, f"<hw02 cell {i + 1}>", "exec"), ns)
    except Exception as exc:  # noqa: BLE001
        exec_ok = False
        check(f"re-execution of code cell {i + 1}", False, repr(exc))
        break
check("all 16 code cells re-execute cleanly", exec_ok)
if not exec_ok:
    print("\nFATAL: cannot continue independent checks")
    sys.exit(1)


def fn(name):
    return ns[name]


# ----------------------------------------------------- reference functions
def ref_palindrome(s):
    clean = "".join(ch.lower() for ch in s if ch.isalnum())
    return clean == clean[::-1]


def ref_abecedarian(s):
    letters = [ch.lower() for ch in s if ch != " "]
    return all(letters[i] <= letters[i + 1] for i in range(len(letters) - 1))


def ref_remove_vowels(s):
    return "".join(ch for ch in s if ch not in "aeiouAEIOU")


def ref_list_reverse(lst):
    return list(reversed(lst))


def ref_is_sorted(seq):
    items = list(seq)
    return items == sorted(items)


def ref_scalar_mult(t, s):
    return tuple(x * s for x in t)


def ref_inner(u, v):
    return float(sum(a * b for a, b in zip(u, v)))


def ref_valid_mx(mx):
    if not isinstance(mx, tuple) or len(mx) == 0:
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
            if not (isinstance(x, (int, float)) and not isinstance(x, bool)):
                return False
    return True


def ref_mx_vec_mult(mx, v):
    return tuple(sum(a * b for a, b in zip(row, v)) for row in mx)


# ------------------------------------------------------------- strings
print("\n=== 7. string functions ===")
pal_true = ["level", "kayak", "pop", "tacocat", "T A C O cat",
            "rats live on no evil star", "Was it a car or a cat I saw?",
            "A man, a plan, a canal: Panama", "12321", "a", "", "  ",
            "T A C O C A T", "No 'x' in Nixon"]
pal_false = ["hello", "tacocats", "ab", "dog", "abc abc", "Was it a car"]
for s in pal_true:
    check(f"is_palindrome({s!r}) is True", fn("is_palindrome")(s) is True)
for s in pal_false:
    check(f"is_palindrome({s!r}) is False", fn("is_palindrome")(s) is False)
mismatch = [s for s in pal_true + pal_false if fn("is_palindrome")(s) != ref_palindrome(s)]
check("is_palindrome matches independent reference",
      not mismatch, ascii(mismatch[:3]))
check("is_palindrome('T A C O cat') is True",
      fn("is_palindrome")("T A C O cat") is True)
check("is_palindrome('rats live on no evil star') is True",
      fn("is_palindrome")("rats live on no evil star") is True)

abe_true = ["adder", "beet", "abcd efgh xyz", "aabbcc", "a", "", "ABC", "a b c"]
abe_false = ["dog", "cat", "ab cd ef gh xyz a", "ba", "xyz a"]
for s in abe_true:
    check(f"is_abecedarian({s!r}) is True", fn("is_abecedarian")(s) is True)
for s in abe_false:
    check(f"is_abecedarian({s!r}) is False", fn("is_abecedarian")(s) is False)
mismatch = [s for s in abe_true + abe_false
            if fn("is_abecedarian")(s) != ref_abecedarian(s)]
check("is_abecedarian matches independent reference", not mismatch, ascii(mismatch[:3]))

vowel_cases = [("cat", "ct"), ("audio", "d"), ("aeiou", ""), ("AEIOU", ""),
               ("rhythm", "rhythm"), ("Python 数据分析", "Pythn 数据分析"),
               ("GOAT", "GT"), ("", ""), ("abracadabra", "brcdbr")]
for s, expected in vowel_cases:
    got = fn("remove_vowels")(s)
    check(f"remove_vowels({s!r}) == {expected!r}", got == expected, ascii(got))
mismatch = [s for s, _ in vowel_cases if fn("remove_vowels")(s) != ref_remove_vowels(s)]
check("remove_vowels matches independent reference", not mismatch, ascii(mismatch[:3]))
check("remove_vowels('audio') == 'd'", fn("remove_vowels")("audio") == "d")

# --------------------------------------------------------------- lists
print("\n=== 8. list functions ===")
reverse_cases = [([1, 2, 3], [3, 2, 1]), ([], []), ([1], [1]),
                 (["a", "b", "c"], ["c", "b", "a"]),
                 ([[1, 2], [3, 4]], [[3, 4], [1, 2]])]
for lst, expected in reverse_cases:
    got = fn("list_reverse")(lst)
    check(f"list_reverse({lst!r}) == {expected!r}", got == expected, ascii(got))
    check(f"list_reverse({lst!r}) returns a new list", got is not lst)
mismatch = [lst for lst, _ in reverse_cases
            if fn("list_reverse")(lst) != ref_list_reverse(lst)]
check("list_reverse matches independent reference", not mismatch, ascii(mismatch[:2]))
for bad in ((1, 2, 3), "abc", 123, None, {"a": 1}, range(3), 3.5):
    expect_raises(f"list_reverse({bad!r}) raises TypeError",
                  lambda b=bad: fn("list_reverse")(b), TypeError)
src_ok = [1, 2, 3]
result = fn("list_reverse")(src_ok)
check("list_reverse does not mutate its argument", src_ok == [1, 2, 3])

sorted_cases = [([1, 2, 2, 3], True), ([1, 2, 3], True), ([2, 1], False),
                ([1, 3, 2], False), ([], True), ([5], True),
                ([1.0, 1.5, 2], True), ((1, 2, 3), True), ((3, 1, 2), False),
                ("abc", True), ("acb", False), (range(5), True)]
for seq, expected in sorted_cases:
    got = fn("is_sorted")(seq)
    check(f"is_sorted({seq!r}) is {expected}", got is expected, ascii(got))
mismatch = [seq for seq, _ in sorted_cases if fn("is_sorted")(seq) != ref_is_sorted(seq)]
check("is_sorted matches independent reference", not mismatch, ascii(mismatch[:2]))


class TrackingSeq:
    """A sequence that counts __len__ / __getitem__ calls."""

    def __init__(self, values):
        self._v = list(values)
        self.len_calls = 0
        self.get_calls = 0

    def __len__(self):
        self.len_calls += 1
        return len(self._v)

    def __getitem__(self, i):
        self.get_calls += 1
        return self._v[i]


tracked = TrackingSeq(list(range(100)))
tracked_ok = fn("is_sorted")(tracked) is True
check("is_sorted works on a generic indexable sequence", tracked_ok)
check("is_sorted calls len() once (single traversal)",
      tracked.len_calls == 1, f"len_calls={tracked.len_calls}")
check("is_sorted reads each adjacent pair once (<= 2*(n-1) item reads)",
      tracked.get_calls <= 2 * (len(tracked._v) - 1),
      f"get_calls={tracked.get_calls}")

is_sorted_src = cell_text(code_cells[5])  # 6th code cell is is_sorted
# NB: plain substring "sorted(" would match the is_sorted(...) calls in the tests.
builtin_sort = re.compile(r"(?<![A-Za-z0-9_.])sorted\(")
check("is_sorted source does not use built-in sorting",
      not builtin_sort.search(is_sorted_src) and ".sort(" not in is_sorted_src)
check("is_sorted is implemented as one compare-adjacent loop",
      "for i in range(1, len(seq))" in is_sorted_src
      and "seq[i - 1] > seq[i]" in is_sorted_src)
all_code = "\n".join(cell_text(c) for c in code_cells)
check("no built-in sorted() call anywhere in notebook code",
      not builtin_sort.search(all_code))
check("no list.sort() call anywhere in notebook code", ".sort(" not in all_code)

# ------------------------------------------------------ tuple vectors
print("\n=== 9. tuple vector functions ===")
scalar_cases = [((1, 2, 3), 2, (2, 4, 6)), ((1, 2, 3), 0, (0, 0, 0)),
                ((1.0, 2.5), 0.5, (0.5, 1.25)), ((1,), -1, (-1,)),
                ((), 5, ()), ((1, 2), 2.5, (2.5, 5.0)), ((-1, 2), -3, (3, -6))]
for t, s, expected in scalar_cases:
    got = fn("vec_scalar_mult")(t, s)
    check(f"vec_scalar_mult({t!r}, {s!r}) == {expected!r}", got == expected, ascii(got))
    check(f"vec_scalar_mult({t!r}, {s!r}) returns tuple", isinstance(got, tuple))
mismatch = [t for t, s, _ in scalar_cases
            if fn("vec_scalar_mult")(t, s) != ref_scalar_mult(t, s)]
check("vec_scalar_mult matches independent reference", not mismatch, ascii(mismatch[:2]))
for bad_call in ((("x", 2),), (((1, 2), "x"),), (([1, 2], 2),),
                 (((1, "a"), 2),), (((1, 2), None),), (((1, 2), True),)):
    args = bad_call[0]
    expect_raises(f"vec_scalar_mult{args!r} raises TypeError",
                  lambda a=args: fn("vec_scalar_mult")(*a), TypeError)

inner_cases = [((1, 2, 3), (4, 5, 6), 32.0), ((1.0, 2.0), (3.0, 4.0), 11.0),
               ((1, 0), (0, 1), 0.0), ((1, 2), (-1, 1), 1.0), ((), (), 0.0),
               ((2, -3, 4), (0.5, 2, -1), 2 * 0.5 + (-3) * 2 + 4 * -1)]
for u, v, expected in inner_cases:
    got = fn("vec_inner_product")(u, v)
    check(f"vec_inner_product({u!r}, {v!r}) == {expected!r}",
          got == expected, ascii(got))
check("vec_inner_product returns float",
      isinstance(fn("vec_inner_product")((1, 2, 3), (4, 5, 6)), float))
mismatch = [u for u, v, _ in inner_cases
            if fn("vec_inner_product")(u, v) != ref_inner(u, v)]
check("vec_inner_product matches independent reference", not mismatch, ascii(mismatch[:2]))
expect_raises("vec_inner_product([1, 2], (3, 4)) raises TypeError",
              lambda: fn("vec_inner_product")([1, 2], (3, 4)), TypeError)
expect_raises("vec_inner_product((1, 2), [3, 4]) raises TypeError",
              lambda: fn("vec_inner_product")((1, 2), [3, 4]), TypeError)
expect_raises("vec_inner_product((1, 2), (1, 2, 3)) raises ValueError",
              lambda: fn("vec_inner_product")((1, 2), (1, 2, 3)), ValueError)

valid_mx = [((1, 2), (3, 4)), ((1, 2),), ((1.5, 2.0),),
            ((1, 2), (3, 4), (5, 6)), ((), ())]
invalid_mx = [[1, 2], ((1, 2), [3, 4]), ((1, 2), (3,)), ((1, "a"), (2, 3)),
              (1, 2), (), None, 5, "abc", ((), (1, 2)), ((1, 2), (3, 4), 5),
              {"a": 1}, range(3)]
for mx in valid_mx:
    got = fn("check_valid_mx")(mx)
    check(f"check_valid_mx({mx!r}) is True", got is True, ascii(got))
for mx in invalid_mx:
    got = fn("check_valid_mx")(mx)
    check(f"check_valid_mx({mx!r}) is False", got is False, ascii(got))
mismatch = [mx for mx in valid_mx + invalid_mx
            if fn("check_valid_mx")(mx) != ref_valid_mx(mx)]
check("check_valid_mx matches independent reference", not mismatch, ascii(mismatch[:2]))
raised = []
for mx in invalid_mx + list(valid_mx):
    try:
        fn("check_valid_mx")(mx)
    except Exception:  # noqa: BLE001
        raised.append(mx)
check("check_valid_mx never raises on any tested input", not raised, ascii(raised[:2]))

mx_vec_cases = [(((1, 2), (3, 4)), (1, 1), (3, 7)),
                (((1, 2, 3), (4, 5, 6)), (1, 1, 1), (6, 15)),
                (((1, 2), (3, 4), (5, 6)), (2, 3), (8, 18, 28)),
                (((1.0, 0.0), (0.0, 1.0)), (5, 7), (5.0, 7.0)),
                (((2,),), (3,), (6,))]
for mx, v, expected in mx_vec_cases:
    got = fn("mx_vec_mult")(mx, v)
    check(f"mx_vec_mult({mx!r}, {v!r}) == {expected!r}", got == expected, ascii(got))
mismatch = [mx for mx, v, _ in mx_vec_cases
            if fn("mx_vec_mult")(mx, v) != ref_mx_vec_mult(mx, v)]
check("mx_vec_mult matches independent reference", not mismatch, ascii(mismatch[:2]))
expect_raises("mx_vec_mult([(1, 2), (3, 4)], (1, 1)) raises TypeError",
              lambda: fn("mx_vec_mult")([(1, 2), (3, 4)], (1, 1)), TypeError)
expect_raises("mx_vec_mult(((1, 2), (3,)), (1, 1)) raises TypeError",
              lambda: fn("mx_vec_mult")(((1, 2), (3,)), (1, 1)), TypeError)
expect_raises("mx_vec_mult((), ()) raises TypeError",
              lambda: fn("mx_vec_mult")((), ()), TypeError)
expect_raises("mx_vec_mult(((1, 2), (3, 4)), [1, 1]) raises TypeError",
              lambda: fn("mx_vec_mult")(((1, 2), (3, 4)), [1, 1]), TypeError)
expect_raises("mx_vec_mult(((1, 2), (3, 4)), (1, 2, 3)) raises ValueError",
              lambda: fn("mx_vec_mult")(((1, 2), (3, 4)), (1, 2, 3)), ValueError)

# ------------------------------------------------------------- Vector
print("\n=== 10. Vector class ===")
Vector = fn("Vector")
v = Vector(2, (1, 2))
check("Vector(2, (1, 2)).dim == 2", v.dim == 2)
check("Vector(2, (1, 2)).elements == (1, 2)", v.elements == (1, 2))
check("Vector(2) defaults to zero vector", Vector(2).elements == (0, 0))
check("Vector(0) is a 0-dim vector", Vector(0).dim == 0 and Vector(0).elements == ())
check("Vector(3) defaults to (0, 0, 0)", Vector(3).elements == (0, 0, 0))
check("Vector accepts a list of elements", Vector(2, [1, 2]).elements == (1, 2))
check("Vector accepts floats", Vector(2, (1.5, 2.5)).elements == (1.5, 2.5))

expect_raises("Vector(-1) raises", lambda: Vector(-1), Exception)
expect_raises("Vector(2.0) raises TypeError", lambda: Vector(2.0), TypeError)
expect_raises("Vector('2') raises TypeError", lambda: Vector("2"), TypeError)
expect_raises("Vector(2, (1, 2, 3)) raises", lambda: Vector(2, (1, 2, 3)), Exception)
expect_raises("Vector(2, (1,)) raises", lambda: Vector(2, (1,)), Exception)
expect_raises("Vector(2, 'ab') raises", lambda: Vector(2, "ab"), Exception)
expect_raises("Vector(2, (1, 'a')) raises", lambda: Vector(2, (1, "a")), Exception)
try:
    Vector(-1)
except ValueError:
    check("Vector(-1) raises ValueError", True)
except Exception as exc:  # noqa: BLE001
    check("Vector(-1) raises ValueError", False, type(exc).__name__)
try:
    Vector(2, (1, 2, 3))
except ValueError:
    check("Vector(2, (1, 2, 3)) raises ValueError", True)
except Exception as exc:  # noqa: BLE001
    check("Vector(2, (1, 2, 3)) raises ValueError", False, type(exc).__name__)

check("dim is an instance attribute of Vector",
      "dim" in vars(v) and "dim" not in vars(Vector))
check("elements is an instance attribute of Vector",
      "elements" in vars(v) and "elements" not in vars(Vector))
raw = [5, 6]
v_copy = Vector(2, raw)
raw[0] = 999
check("Vector copies incoming element list (no aliasing)",
      v_copy.elements == (5, 6))

a, b = Vector(2, (2, 4)), Vector(2, (2, 5))
check("(2, 4) < (2, 5)", (a < b) is True)
check("(2, 4) <= (2, 5)", (a <= b) is True)
check("(2, 4) > (2, 5)", (a > b) is False)
check("(2, 4) >= (2, 5)", (a >= b) is False)
check("(2, 4) == (2, 4)", (a == Vector(2, (2, 4))) is True)
check("(1, 9) < (2, 0) lexicographically", (Vector(2, (1, 9)) < Vector(2, (2, 0))) is True)
check("(1, 2, 3) < (1, 2, 4) lexicographically",
      (Vector(3, (1, 2, 3)) < Vector(3, (1, 2, 4))) is True)
for label, op in (("==", lambda x, y: x == y), ("<", lambda x, y: x < y),
                  ("<=", lambda x, y: x <= y), (">", lambda x, y: x > y),
                  (">=", lambda x, y: x >= y)):
    expect_raises(f"Vector(2, ...) {label} Vector(3, ...) raises ValueError",
                  lambda o=op: o(Vector(2, (1, 2)), Vector(3, (1, 2, 3))), ValueError)
check("Vector(2, (1, 2)) == 5 is False (NotImplemented convention)",
      (Vector(2, (1, 2)) == 5) is False)

check("Vector(2, (1, 2)).dot(Vector(2, (3, 4))) == 11", v.dot(Vector(2, (3, 4))) == 11)
check("Vector(3, (1, 2, 3)).dot(Vector(3, (4, 5, 6))) == 32",
      Vector(3, (1, 2, 3)).dot(Vector(3, (4, 5, 6))) == 32)
expect_raises("dot(tuple) raises TypeError", lambda: v.dot((3, 4)), TypeError)
expect_raises("dot(different dim) raises ValueError",
              lambda: v.dot(Vector(3, (1, 2, 3))), ValueError)

left = 2 * v
right = v * 2
check("2 * v is a Vector", isinstance(left, Vector))
check("2 * v elements == (2, 4)", left.elements == (2, 4))
check("v * 2 elements == (2, 4)", right.elements == (2, 4))
check("2.5 * v elements == (2.5, 5.0)", (2.5 * v).elements == (2.5, 5.0))
w = Vector(2, (3, 4))
prod = v * w
check("v * w is a new Vector", isinstance(prod, Vector) and prod is not v and prod is not w)
check("v * w elements == (3, 8)", prod.elements == (3, 8))
check("Vector(2, (2, 3)) * Vector(2, (4, 5)) elements == (8, 15)",
      (Vector(2, (2, 3)) * Vector(2, (4, 5))).elements == (8, 15))
check("multiplication does not mutate operands",
      v.elements == (1, 2) and w.elements == (3, 4))
expect_raises("v * Vector(3, ...) raises ValueError",
              lambda: v * Vector(3, (1, 2, 3)), ValueError)
expect_raises("v * (1, 2) raises TypeError", lambda: v * (1, 2), TypeError)
expect_raises("v * 'x' raises TypeError", lambda: v * "x", TypeError)
expect_raises("'x' * v raises TypeError", lambda: "x" * v, TypeError)

# ------------------------------------------------- notebook output evidence
print("\n=== 11. saved output evidence (real execution) ===")
all_out = "".join(stream_text(c) for c in code_cells)
check("stdout shows identity markers",
      "[Conda 环境] exp01" in all_out and "[RUN_ID]   20244080305-" in all_out)
check("stdout shows palindrome results",
      "T A C O cat" in all_out and "rats live on no evil star" in all_out)
check("stdout shows abecedarian results", "abcd efgh xyz" in all_out)
check("stdout shows remove_vowels results", "'audio'" in all_out or "audio" in all_out)
check("stdout shows list_reverse results",
      "[3, 2, 1]" in all_out and "原列表保持不变" in all_out)
check("stdout shows single-pass statement", "只遍历序列一次" in all_out)
check("stdout shows inner product 32.0", "32.0" in all_out)
check("stdout shows mx_vec_mult hand check", "1*2 + 2*3 = 8" in all_out)
check("stdout shows Vector default", "(0, 0)" in all_out)
check("stdout shows dot == 11", "a.dot(b) = 11" in all_out)
check("stdout dot float case is internally consistent (3.0 expected 3.0)",
      "3.0 期望 3.0" in all_out)
check("stdout shows v * w == Vector(2, (3, 8))", "Vector(2, (3, 8))" in all_out)
check("stdout shows 2 * v == Vector(2, (2, 4))", "Vector(2, (2, 4))" in all_out)
check("stdout shows all-cases-pass lines", all_out.count("全部用例通过: True") >= 4,
      f"count={all_out.count('全部用例通过: True')}")
check("stdout shows check_valid_mx valid/invalid summaries",
      "所有有效用例均为 True: True" in all_out
      and "所有无效用例均为 False: True" in all_out)
check("stdout shows count of 16 executed cells", len(code_cells) == 16)

# ---------------------------------------------------------------- summary
print("\n" + "=" * 72)
if failures:
    print(f"RESULT: FAIL - {len(failures)} check(s) failed")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("RESULT: PASS - all checks passed")
