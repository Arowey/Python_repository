# -*- coding: utf-8 -*-
"""Independent checks for HW05 deliverables.

Re-derives every number with plain Python (no shell), then compares with the
files produced by the notebook and with the recorded notebook outputs.

Run:  python _tools/verify_hw05.py
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HW05 = os.path.join(ROOT, "HW05")
NB = os.path.join(HW05, "20244080305_郭乾威_hw05.ipynb")

failures = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))
    if not ok:
        failures.append(name)


def read_lines(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().splitlines()


# ---------------------------------------------------------------- notebook
with open(NB, encoding="utf-8") as fh:
    nb = json.load(fh)

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
check("代码单元数为 16", len(code_cells) == 16, f"{len(code_cells)}")
counts = [c.get("execution_count") for c in code_cells]
check("execution_count 从 1 连续递增", counts == list(range(1, len(code_cells) + 1)), str(counts))

errors = [o for c in code_cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
check("无 error 输出", not errors, str(len(errors)))

second = "".join(code_cells[1]["source"]).splitlines()
check("第 2 个代码单元首行为 # bonjour", second and second[0].strip() == "# bonjour", second[0] if second else "")

all_text = "".join(
    "".join(o.get("text", "")) for c in code_cells for o in c.get("outputs", [])
    if o.get("output_type") == "stream"
)
check("输出中包含 [Conda 环境] exp03", "[Conda 环境] exp03" in all_text)

# ---------------------------------------------------------------- 下载文件
moby_path = os.path.join(HW05, "mobydick.txt")
check("mobydick.txt 存在", os.path.exists(moby_path))
moby = read_lines(moby_path)
check("mobydick.txt 共 22655 行", len(moby) == 22655, str(len(moby)))
check("首行是 Moby Dick 书名", moby[0].startswith("The Project Gutenberg EBook of Moby Dick"))
check("第 842 行是 Call me Ishmael.", moby[841].startswith("Call me Ishmael."))

# ---------------------------------------------------------------- split 默认
x_files = sorted(glob.glob(os.path.join(HW05, "x??")))
check("默认分割产生 23 个分片", len(x_files) == 23, str(len(x_files)))
check("分片名为 xaa … xaw",
      [os.path.basename(p) for p in x_files] == [f"x{chr(97 + i // 26)}{chr(97 + i % 26)}" for i in range(23)])
sizes = [len(read_lines(p)) for p in x_files]
check("前 22 个分片各 1000 行", sizes[:-1] == [1000] * 22, str(sizes[:3]))
check("最后一个分片 655 行", sizes[-1] == 655, str(sizes[-1]))
check("分片行数之和 = 原文件行数", sum(sizes) == len(moby), str(sum(sizes)))
check("按顺序拼接分片可还原原文件", sum((read_lines(p) for p in x_files), []) == moby)

# ---------------------------------------------------------------- split part-
p_files = sorted(glob.glob(os.path.join(HW05, "part-*")))
check("part- 前缀分割产生 23 个文件", len(p_files) == 23, str(len(p_files)))
check("文件名为 part-aa … part-aw",
      [os.path.basename(p) for p in p_files] == [f"part-{chr(97 + i // 26)}{chr(97 + i % 26)}" for i in range(23)])
check("part-* 拼接可还原原文件", sum((read_lines(p) for p in p_files), []) == moby)

# ---------------------------------------------------------------- grep / sed
mount_path = os.path.join(HW05, "mobydick.Lines-with-Mountains.txt")
hills_path = os.path.join(HW05, "mobydick.Lines-with-Hills.txt")
mount_lines = read_lines(mount_path)
hills_lines = read_lines(hills_path)

check("Mountains 文件 6 行", len(mount_lines) == 6, str(len(mount_lines)))
check("每行都含 Mountains", all("Mountains" in line for line in mount_lines))
check("内容等于原文中所有含 Mountains 的行", mount_lines == [ln for ln in moby if "Mountains" in ln])

check("Hills 文件 6 行", len(hills_lines) == 6, str(len(hills_lines)))
check("Hills 文件中不再含 Mountains", not any("Mountains" in line for line in hills_lines))
check("Hills 文件 = Mountains 文件做全量替换",
      hills_lines == [line.replace("Mountains", "Hills") for line in mount_lines])

# ---------------------------------------------------------------- rows / 脚本
rows = [int(x) for x in read_lines(os.path.join(HW05, "rows.txt"))]
check("rows.txt 有 6 个行号", len(rows) == 6, str(rows))
check("行号都在 1..22655 内", all(1 <= n <= len(moby) for n in rows))

script_path = os.path.join(HW05, "file_row_processing.sh")
script = "\n".join(read_lines(script_path))
check("脚本开启 set -euo pipefail", "set -euo pipefail" in script)
check("脚本定义了 input_text", re.search(r"^input_text=mobydick\.txt$", script, re.M) is not None)
check("脚本定义了 rows_file", re.search(r"^rows_file=rows\.txt$", script, re.M) is not None)
check("脚本定义了 output_file", re.search(r"^output_file=post_processing_file\.txt$", script, re.M) is not None)
check("脚本用 sed 提取指定行", 'sed -n "${line_no}p"' in script)
check("脚本统计处理行数", "processed=$((processed + 1))" in script)

# ---------------------------------------------------------------- 结果文件
out_lines = read_lines(os.path.join(HW05, "post_processing_file.txt"))
expected = [f"第 {n} 行: {moby[n - 1]}" for n in rows] + [f"共处理 {len(rows)} 行"]
check("结果文件共 7 行（6 行内容 + 1 行统计）", len(out_lines) == 7, str(len(out_lines)))
check("结果文件内容与原文对应行一致", out_lines == expected,
      next((f"第{i+1}行不符" for i, (a, b) in enumerate(zip(out_lines, expected)) if a != b), ""))
check("最后一行统计为 共处理 6 行", out_lines[-1] == "共处理 6 行", out_lines[-1])

# ---------------------------------------------------------------- 输出中的关键结果
for token in ("共处理 6 行", "Lines with Mountains:", "Lines with Hills:",
              "6 mobydick.Lines-with-Mountains.txt", "23 个文件"):
    check(f"Notebook 输出包含 {token!r}", token in all_text)

# ---------------------------------------------------------------- 错误处理测试
check("Notebook 记录了非法行号的错误", "不是合法的行号" in all_text)
check("Notebook 记录了退出码 1", "[退出码] 1" in all_text)
idx = all_text.find("结果文件内容：")
segment = all_text[idx:idx + 400] if idx >= 0 else ""
check("错误测试写完第 842 行后立即终止（未处理第 1000 行）",
      "第 842 行" in segment and "第 1000 行" not in segment)

print()
if failures:
    print(f"FAILED: {len(failures)} 项未通过 -> {failures}")
    sys.exit(1)
print("ALL CHECKS PASSED")
