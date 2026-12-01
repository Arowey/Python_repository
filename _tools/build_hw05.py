# -*- coding: utf-8 -*-
"""Generate the HW05 deliverable notebook (no execution).

Run:  python _tools/build_hw05.py
Then execute in place with _tools/run_nb.py.
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
HW05_DIR = os.path.join(ROOT, "HW05")

STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"hw05-{i:03d}"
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


HW05 = []

# =====================================================================
# 封面
# =====================================================================
HW05.append(("md", f"""# 作业5：UNIX/Linux 命令与文件处理

- 作者：丁平尖
- 完成人：{NAME}（学号 {STUDENT_ID}）
- 作业编号：**05**
- Notebook 文件名：`{STUDENT_ID}_{NAME}_hw05.ipynb`

> 本 Notebook 按题目顺序完成三部分：**文件分割与统计**、**自动化文本处理操作**、
> **文件行处理**。所有 Shell 命令都通过 Python 的 `subprocess` 模块调用 POSIX shell
> 执行，每个代码单元保留真实运行输出。
> 运行环境为独立的 conda 环境 `exp03`（Python 3.12，不是 base 环境）；本机为 Windows，
> 任务书要求的 UNIX/Linux 环境由 **Git Bash** 提供（GNU coreutils + wget），
> 提交前已重启内核、从上到下运行全部代码。"""))

# =====================================================================
# 第 1 个代码单元：任务书给定的身份信息模板
# =====================================================================
HW05.append(("code", """import hashlib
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
# 第 2 个代码单元：必须包含 # bonjour，并准备 shell 执行环境
# =====================================================================
HW05.append(("code", '''# bonjour
import os
import shutil
import subprocess
import sys
from pathlib import Path

# 任务书要求使用 subprocess 运行 Shell 命令与脚本，且要在 UNIX/Linux 环境中完成。
# 这里解析出实际使用的 POSIX shell：Linux 上就是 /bin/bash；
# Windows 上用 Git Bash（可用环境变量 HW05_SHELL 指定路径）。
SHELL = os.environ.get("HW05_SHELL") or shutil.which("bash") or "/bin/bash"
WORKDIR = Path.cwd()
print(f"[Python]   {sys.version.split()[0]}  ({sys.executable})")
print(f"[Shell]    {SHELL}")
print(f"[工作目录] {WORKDIR}")


def run_shell(command, check=True, timeout=300):
    """用 subprocess 在 POSIX shell 中执行一条命令，回显命令、输出与退出码。"""
    print(f"$ {command}")
    proc = subprocess.run(
        [SHELL, "-c", command],
        cwd=WORKDIR,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        timeout=timeout,
    )
    if proc.stdout.strip():
        print(proc.stdout.rstrip())
    if proc.stderr.strip():
        print(f"[stderr] {proc.stderr.rstrip()}")
    print(f"[退出码] {proc.returncode}")
    if check and proc.returncode != 0:
        raise RuntimeError(f"命令执行失败（退出码 {proc.returncode}）：{command}")
    return proc'''))

# =====================================================================
# 一、文件分割与统计
# =====================================================================
HW05.append(("md", """## 一、文件分割与统计

用 `wget` 下载 Moby Dick 全文并保存为 `mobydick.txt`，再用 `split` 按默认方式（每片 1000 行、
前缀 `x`）与自定义前缀 `part-` 各分割一次，最后用 `wc -l` 统计原文件与各分片的行数。"""))

HW05.append(("code", '''# 1. 使用 wget 从网络下载 Moby Dick 的纯文本，保存为 mobydick.txt
#    任务书给出的地址是 GitHub 的 blob 页面（网页包装），wget 直接取只会拿到 HTML，
#    因此改用同一文件的 raw 内容地址；若 raw 域名不可达，再退回 GitHub Contents API
#    的 raw 媒体类型——返回的仍是原始文本，与 raw 地址是同一个文件（同一 SHA）。
URL_PDF = "https://github.com/KDDing/KDDing.github.io/blob/main/books/data_analysis_slides/moby.txt"
URL_RAW = "https://raw.githubusercontent.com/KDDing/KDDing.github.io/main/books/data_analysis_slides/moby.txt"
URL_API = "https://api.github.com/repos/KDDing/KDDing.github.io/contents/books/data_analysis_slides/moby.txt"

print(f"任务书地址: {URL_PDF}")
print(f"raw 地址  : {URL_RAW}")
print()

download_cmd = (
    f'if wget -q -O mobydick.txt "{URL_RAW}"; then echo "已从 raw 地址下载"; '
    f'else echo "raw 地址不可达，改用 GitHub Contents API 的 raw 媒体类型"; '
    f'wget -q -O mobydick.txt --header="Accept: application/vnd.github.raw" "{URL_API}"; fi'
)
run_shell(download_cmd)
run_shell("ls -l mobydick.txt && wc -c mobydick.txt && head -2 mobydick.txt")'''))

HW05.append(("code", '''# 2. 按默认方式分割：每个小文件 1000 行，文件名前缀依次为 xaa、xab、xac ……
run_shell("rm -f x??")          # 先清掉上次运行留下的分片，保证结果可重复
run_shell("split mobydick.txt")
run_shell("ls -l x*")'''))

HW05.append(("code", '''# 3. 用 wc -l 统计原文件与各分片的行数
run_shell("wc -l mobydick.txt")
run_shell("wc -l x*")'''))

HW05.append(("code", '''# 4. 再次分割原文件，把输出文件前缀设为 part-，然后列出所有 part-* 文件
run_shell("rm -f part-*")
run_shell("split mobydick.txt part-")
run_shell("ls -l part-*")'''))

# =====================================================================
# 二、自动化文本处理操作
# =====================================================================
HW05.append(("md", """## 二、自动化文本处理操作

用 `grep` 抽取含 `Mountains` 的行，用 `sed` 把这些行里的 `Mountains` 全部替换成 `Hills`，
中间用 `echo` 打印标题、`cat` 展示内容。"""))

HW05.append(("code", '''# 1. grep 找出 mobydick.txt 中所有包含 Mountains 的行，保存到 mobydick.Lines-with-Mountains.txt
run_shell('grep "Mountains" mobydick.txt > mobydick.Lines-with-Mountains.txt')
run_shell("wc -l mobydick.Lines-with-Mountains.txt")'''))

HW05.append(("code", '''# 2. 用 echo 打印标题，再用 cat 显示文件内容
run_shell('echo "Lines with Mountains:"')
run_shell("cat mobydick.Lines-with-Mountains.txt")'''))

HW05.append(("code", '''# 3. 用 sed 把上一步文件中出现的所有 Mountains 替换为 Hills，结果保存到 mobydick.Lines-with-Hills.txt
run_shell("sed 's/Mountains/Hills/g' mobydick.Lines-with-Mountains.txt > mobydick.Lines-with-Hills.txt")
run_shell("wc -l mobydick.Lines-with-Hills.txt")
run_shell("echo -n '替换后仍含 Mountains 的行数: '; grep -c Mountains mobydick.Lines-with-Hills.txt || true")'''))

HW05.append(("code", '''# 4. 用 echo 打印标题，再用 cat 显示替换后的文件内容
run_shell('echo "Lines with Hills:"')
run_shell("cat mobydick.Lines-with-Hills.txt")'''))

# =====================================================================
# 三、文件行处理
# =====================================================================
HW05.append(("md", """## 三、文件行处理

新建 Shell 脚本 `file_row_processing.sh`：从 `rows.txt` 读取行号，从 `mobydick.txt` 提取对应行
并显示，同时统计处理行数，结果写入 `post_processing_file.txt`。脚本开头用 `set -euo pipefail`
开启错误处理，任一命令返回非零退出码就立即终止。"""))

HW05.append(("code", '''# 3. 准备 rows.txt：写入若干行号（每个行号一行）
#    选取的行各有代表性：第 1、2 行是书名与作者，第 168 行是含 Mountains 的章节标题，
#    第 842 行是名句 "Call me Ishmael."，第 1000 行取正文中部，第 22653 行接近文件末尾。
rows = [1, 2, 168, 842, 1000, 22653]

with open("rows.txt", "w", encoding="utf-8", newline="\\n") as fh:
    fh.write("\\n".join(str(n) for n in rows) + "\\n")

run_shell("cat rows.txt")'''))

HW05.append(("code", '''# 1./2. 新建 file_row_processing.sh：
#        set -euo pipefail 开启错误处理（任一命令非零退出即终止）；
#        定义并使用 input_text / rows_file / output_file 三个变量。
SCRIPT = r\'\'\'#!/usr/bin/env bash
# 从 rows.txt 读取行号，从 mobydick.txt 提取对应行并显示，同时统计处理行数，
# 结果写入 post_processing_file.txt
set -euo pipefail

input_text=mobydick.txt
rows_file=rows.txt
output_file=post_processing_file.txt

# 结果文件先清空，避免上次运行的残留内容混进来
: > "$output_file"

processed=0
while IFS= read -r line_no || [ -n "$line_no" ]; do
    if [ -z "$line_no" ]; then
        continue
    fi
    case "$line_no" in
        *[!0-9]*)
            echo "错误：'$line_no' 不是合法的行号" >&2
            exit 1
            ;;
    esac
    content=$(sed -n "${line_no}p" "$input_text")
    printf '第 %s 行: %s\\n' "$line_no" "$content" | tee -a "$output_file"
    processed=$((processed + 1))
done < "$rows_file"

printf '共处理 %d 行\\n' "$processed" | tee -a "$output_file"
\'\'\'

with open("file_row_processing.sh", "w", encoding="utf-8", newline="\\n") as fh:
    fh.write(SCRIPT)

run_shell("chmod +x file_row_processing.sh")
run_shell("cat -n file_row_processing.sh")'''))

HW05.append(("code", '''# 3. 用 subprocess 运行 file_row_processing.sh，显示脚本输出
#    （run_shell 内部就是 subprocess.run([SHELL, "-c", ...])）
result = run_shell("bash file_row_processing.sh")
assert result.returncode == 0'''))

HW05.append(("code", '''# 检查结果文件的内容与处理行数
run_shell("wc -l post_processing_file.txt")
run_shell("cat post_processing_file.txt")

# 用 Python 独立复核：逐行核对结果文件里的内容是否等于 mobydick.txt 的对应行
with open("mobydick.txt", encoding="utf-8") as fh:
    text_lines = fh.read().splitlines()
expected = [f"第 {no} 行: {text_lines[no - 1]}" for no in rows]
expected.append(f"共处理 {len(rows)} 行")

with open("post_processing_file.txt", encoding="utf-8") as fh:
    actual = fh.read().splitlines()

print(f"rows.txt 中的行号数: {len(rows)}")
print(f"结果文件行数: {len(actual)}（{len(rows)} 行内容 + 1 行统计）")
print("逐行比对:", "一致" if actual == expected else "不一致")
assert actual == expected'''))

HW05.append(("code", '''# 错误处理测试：rows_invalid.txt 的第 2 行是非法行号，
# 脚本应当写完第 1 行后立即终止，不会继续处理后面的 1000 行
with open("rows_invalid.txt", "w", encoding="utf-8", newline="\\n") as fh:
    fh.write("842\\nabc\\n1000\\n")

demo = (
    SCRIPT.replace("rows_file=rows.txt", "rows_file=rows_invalid.txt")
          .replace("output_file=post_processing_file.txt", "output_file=_invalid_demo_output.txt")
)
with open("_invalid_demo.sh", "w", encoding="utf-8", newline="\\n") as fh:
    fh.write(demo)

run_shell("bash _invalid_demo.sh", check=False)
print()
run_shell("echo '结果文件内容：'; cat _invalid_demo_output.txt", check=False)
run_shell("rm -f rows_invalid.txt _invalid_demo.sh _invalid_demo_output.txt")'''))

# =====================================================================
# 四、结果汇总
# =====================================================================
HW05.append(("md", """## 四、结果汇总

汇总各部分产物，并校验两次分割产生的分片行数之和都等于原文件行数。"""))

HW05.append(("code", '''import glob


def count_lines(path):
    with open(path, encoding="utf-8") as fh:
        return sum(1 for _ in fh)


split_files = sorted(glob.glob("x??"))
part_files = sorted(glob.glob("part-*"))
total = count_lines("mobydick.txt")

print(f"原文件 mobydick.txt：{total} 行")
print(f"默认分割：{len(split_files)} 个文件（{split_files[0]} … {split_files[-1]}），"
      f"合计 {sum(count_lines(f) for f in split_files)} 行")
print(f"前缀 part- 分割：{len(part_files)} 个文件（{part_files[0]} … {part_files[-1]}），"
      f"合计 {sum(count_lines(f) for f in part_files)} 行")
print(f"mobydick.Lines-with-Mountains.txt：{count_lines('mobydick.Lines-with-Mountains.txt')} 行")
print(f"mobydick.Lines-with-Hills.txt：{count_lines('mobydick.Lines-with-Hills.txt')} 行")
print(f"post_processing_file.txt：{count_lines('post_processing_file.txt')} 行"
      f"（{len(rows)} 行内容 + 1 行统计）")

assert sum(count_lines(f) for f in split_files) == total
assert sum(count_lines(f) for f in part_files) == total
print()
print("校验：两种分割方式的分片行数之和都等于原文件行数 ✓")'''))

write_nb(os.path.join(HW05_DIR, f"{STUDENT_ID}_{NAME}_hw05.ipynb"), HW05)
