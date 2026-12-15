# -*- coding: utf-8 -*-
"""Independent checks for EXP06 deliverables.

Runs with the exp06 interpreter (needs numba, numba-cuda, opencv, scipy,
matplotlib). Re-executes the notebook's code cells in an isolated namespace,
re-derives the resized images / kernel / convolution with an independent
SciPy reference, and parses the recorded timing table.

Run:  _tools/conda_envs/exp06/Scripts/python.exe _tools/verify_exp06.py
"""
import base64
import contextlib
import io
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP06 = os.path.join(ROOT, "EXP06")
NB = os.path.join(EXP06, "20244080305_郭乾威_exp06.ipynb")

failures = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))
    if not ok:
        failures.append(name)


with open(NB, encoding="utf-8") as fh:
    nb = json.load(fh)

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
check("代码单元数为 6", len(code_cells) == 6, f"{len(code_cells)}")
counts = [c.get("execution_count") for c in code_cells]
check("execution_count 从 1 连续递增", counts == list(range(1, len(code_cells) + 1)), str(counts))
errors = [o for c in code_cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
check("无 error 输出", not errors, str(len(errors)))

stream_texts = []
png_count = 0
png_dims = []
for c in code_cells:
    for o in c.get("outputs", []):
        if o.get("output_type") == "stream":
            stream_texts.append("".join(o.get("text", [])))
        if o.get("output_type") == "display_data" and "image/png" in o.get("data", {}):
            png_count += 1
            raw = base64.b64decode(o["data"]["image/png"])
            if raw[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", raw[16:24])
                png_dims.append((w, h))
all_text = "".join(stream_texts)

check("输出中包含 [Conda 环境] exp06", "[Conda 环境] exp06" in all_text)
check("第 1 个代码单元学号为 20244080305",
      "STUDENT_ID = 20244080305" in "".join(code_cells[0]["source"]))
check("保留显卡信息输出（型号 + 计算能力）",
      "[显卡型号]" in all_text and "NVIDIA GeForce RTX 4060 Laptop GPU" in all_text
      and "sm_89" in all_text)
check("保留 CUDA 版本输出", "[CUDA 版本]" in all_text and "12.9" in all_text
      and "[驱动 CUDA 版本]" in all_text and "13.5" in all_text)
check("共嵌入 4 张 PNG 图（原图、尺寸图、耗时图、卷积结果图）", png_count == 4, str(png_count))
check("PNG 均为合法图像且尺寸合理", len(png_dims) == 4 and all(w > 200 and h > 200 for w, h in png_dims),
      str(png_dims))

# ---------------------------------------------------------------- 执行代码单元
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import cv2
from scipy.ndimage import convolve as scipy_convolve

_orig_show = plt.show
plt.show = lambda *a, **k: None
os.chdir(EXP06)
ns = {}
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        for cell in code_cells:
            src = "".join(cell["source"])
            src = "\n".join(line for line in src.splitlines() if not line.strip().startswith("%"))
            exec(compile(src, f"<cell {cell['id']}>", "exec"), ns)
finally:
    plt.show = _orig_show
    plt.close("all")
rerun_text = buf.getvalue()

check("独立重跑代码单元输出与记录一致（无 error）",
      "PASS：CPU 与 GPU 卷积实现在小图上结果一致" in rerun_text)

# ---------------------------------------------------------------- 图像与尺寸
SIZES = ns.get("SIZES")
original = ns.get("original_gray")
resized = ns.get("resized")
check("至少两种像素尺寸", isinstance(SIZES, list) and len(SIZES) >= 2, str(SIZES))
check("尺寸列表为 8 种且严格递增",
      SIZES == [64, 256, 512, 768, 1024, 1536, 2048, 4096], str(SIZES))
check("原始灰度图为 300×300 float32", original is not None and original.shape == (300, 300)
      and original.dtype == np.float32 and float(original.min()) >= 0.0 and float(original.max()) <= 1.0,
      f"{None if original is None else original.shape}")
check("调整后的图像都来自同一张原图且用 cv2.resize 得到",
      all(resized[s].shape == (s, s) and resized[s].dtype == np.float32
          and np.array_equal(resized[s],
                             cv2.resize(original, (s, s), interpolation=cv2.INTER_LINEAR).astype(np.float32))
          for s in SIZES))

# ---------------------------------------------------------------- 卷积核与实现
expected_kernel = (np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], dtype=np.float32) / 16.0).astype(np.float32)
kernel = ns.get("KERNEL")
check("卷积核等于 1/16·[[1,2,1],[2,4,2],[1,2,1]]",
      kernel is not None and kernel.shape == (3, 3) and kernel.dtype == np.float32
      and np.array_equal(kernel, expected_kernel))
check("卷积核元素之和为 1", abs(float(kernel.sum()) - 1.0) < 1e-6, f"{float(kernel.sum()):.6f}")

conv_cpu = ns.get("convolve2d_cpu")
conv_gpu = ns.get("convolve2d_gpu_full")
check("CPU / GPU 卷积函数均已定义", callable(conv_cpu) and callable(conv_gpu))

test_img = resized[256]
ref = scipy_convolve(test_img, kernel, mode="constant", cval=0.0).astype(np.float32)
cpu_out = conv_cpu(test_img, kernel)
gpu_out = conv_gpu(test_img, kernel)
cpu_ref = float(np.max(np.abs(cpu_out - ref)))
gpu_ref = float(np.max(np.abs(gpu_out - ref)))
cpu_gpu = float(np.max(np.abs(cpu_out - gpu_out)))
check("CPU 实现与 SciPy 参考卷积一致（零填充）", cpu_ref <= 1e-5, f"{cpu_ref:.3e}")
check("GPU 实现与 SciPy 参考卷积一致（零填充）", gpu_ref <= 1e-5, f"{gpu_ref:.3e}")
check("CPU 与 GPU 输出一致", cpu_gpu <= 1e-6, f"{cpu_gpu:.3e}")
check("输出尺寸与输入相同", cpu_out.shape == test_img.shape == gpu_out.shape)

# 边界像素单独核对（左上角只用到 kernel 的右下 2×2 部分，验证零填充）
h, w = test_img.shape
expected_corner = float(
    test_img[0, 0] * kernel[1, 1] + test_img[0, 1] * kernel[1, 2]
    + test_img[1, 0] * kernel[2, 1] + test_img[1, 1] * kernel[2, 2]
)
check("左上角边界像素按零填充计算正确",
      abs(float(cpu_out[0, 0]) - expected_corner) < 1e-6 and abs(float(gpu_out[0, 0]) - expected_corner) < 1e-6,
      f"got {float(cpu_out[0, 0]):.6f} vs {expected_corner:.6f}")

# ---------------------------------------------------------------- 计时口径（源码级）
src_gpu = "".join(code_cells[3]["source"])
src_bench = "".join(code_cells[4]["source"])
check("GPU 计时函数包含图像传入 GPU", "cuda.to_device(img)" in src_gpu)
check("GPU 计时函数包含卷积核传入 GPU", "cuda.to_device(kernel)" in src_gpu)
check("GPU 计时函数包含卷积内核启动", "convolve2d_gpu[grid" in src_gpu)
check("GPU 计时函数包含 cuda.synchronize()", "cuda.synchronize()" in src_gpu)
check("GPU 计时函数包含结果传回 CPU", "copy_to_host()" in src_gpu)
check("计时用 perf_counter 包住完整 GPU 调用",
      "time.perf_counter()" in src_bench and "convolve2d_gpu_full(img, KERNEL)" in src_bench)
check("计时前完成 cv2.resize（计时循环内没有 resize）",
      "cv2.resize" not in src_bench and "resized = {" in "".join(code_cells[2]["source"]))

# ---------------------------------------------------------------- 解析耗时表
row_re = re.compile(
    r"^\s*(\d+)×(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(CPU|GPU)\s+([\deE+.\-]+)\s*$",
    re.M,
)
rows = row_re.findall(all_text)
check("耗时表包含 8 个尺寸的行", len(rows) == 8, str(len(rows)))
table_ok = True
cpu_faster = gpu_faster = 0
for m, n, pixels, cpu_ms, gpu_ms, ratio, faster, max_diff in rows:
    s = int(m)
    cpu_ms, gpu_ms, ratio = float(cpu_ms), float(gpu_ms), float(ratio)
    ok = (int(m) == int(n) and s in SIZES and int(pixels) == s * s
          and abs(ratio - cpu_ms / gpu_ms) < 0.02
          and faster == ("CPU" if cpu_ms < gpu_ms else "GPU")
          and float(max_diff) <= 1e-6)
    table_ok = table_ok and ok
    cpu_faster += faster == "CPU"
    gpu_faster += faster == "GPU"
    print(f"   {s:4d}×{s:<4d} CPU={cpu_ms:8.3f} ms  GPU={gpu_ms:8.3f} ms  {faster}  err={max_diff}")
check("耗时表各列自洽（像素数、加速比、更快者、误差）", table_ok)
check("至少一种尺寸 CPU 更快", cpu_faster >= 1, str(cpu_faster))
check("至少一种尺寸 GPU 更快", gpu_faster >= 1, str(gpu_faster))
check("输出给出速度关系变化区间", "速度关系发生变化的区间" in all_text)
check("所有尺寸 CPU/GPU 结果一致（≤1e-6）", "最大绝对误差均 ≤ 1e-6：True" in all_text)
check("结果展示给出 allclose=True", "np.allclose(CPU, GPU, atol=1e-6) = True" in all_text)
check("给出与 SciPy 参考实现的误差", "与 SciPy 参考实现最大绝对误差" in all_text)

print()
if failures:
    print(f"{len(failures)} CHECK(S) FAILED:")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
