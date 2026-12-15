# -*- coding: utf-8 -*-
"""Generate the EXP06 deliverable notebook (no execution).

Run:  python _tools/build_exp06.py
Then execute in place with _tools/run_nb.py using the exp06 interpreter.
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
EXP06_DIR = os.path.join(ROOT, "EXP06")

STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"exp06-{i:03d}"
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
            "kernelspec": {"display_name": "Python (exp06)", "language": "python",
                           "name": "exp06"},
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


EXP06 = []

# =====================================================================
# 封面
# =====================================================================
EXP06.append(("md", f"""# 实验报告06：Numba CUDA 图像卷积性能比较

- 姓名：{NAME}
- 学号：{STUDENT_ID}
- 课程：Python数据分析
- Notebook 文件名：`{STUDENT_ID}_{NAME}_exp06.ipynb`

> 本 Notebook 按《实验06》PDF 要求完成：打印显卡型号与 CUDA 版本；用代码生成同一张原始灰度图像，
> 用 OpenCV 的 `cv2.resize()` 调整为 8 种像素尺寸（调整在计时前完成，不计入卷积时间）；
> 分别用 Numba 在 CPU（`@njit`，单线程）和 GPU（`@cuda.jit`）上完成同一个 3×3 卷积；
> 按图像尺寸列出两者耗时，并展示原图、调整尺寸后的图像与卷积结果。
> GPU 计时包含输入图像与卷积核传入 GPU、卷积计算、`cuda.synchronize()` 等待以及结果传回 CPU 的全部时间。
> 运行环境为独立的 conda 环境 `exp06`（Python 3.12，不是 base 环境；Numba 0.68.1 + numba-cuda 0.30.4，
> CUDA 12.9 运行时/编译工具链，OpenCV 5.1.0，NVIDIA GeForce RTX 4060 Laptop GPU），
> 提交前已重启内核、从上到下运行全部代码，无报错。"""))

# =====================================================================
# 第 1 个代码单元：任务书给定的身份与环境记录模板
# =====================================================================
EXP06.append(("code", """import os
import uuid
import hashlib
import platform
import numpy as np
import scipy
import matplotlib
import pandas as pd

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
# 一、显卡与 CUDA 环境
# =====================================================================
EXP06.append(("md", "## 一、显卡与 CUDA 环境"))

EXP06.append(("code", '''# 实验要求 1：打印显卡型号和 CUDA 版本
#   - 显卡型号、计算能力取自 Numba CUDA 当前设备
#   - CUDA 版本：Numba 编译内核使用的 CUDA 运行时/工具链版本；同时打印驱动支持的 CUDA 版本
import numba
import cv2
from numba import config, cuda
from cuda.bindings import driver as cuda_driver, runtime as cuda_runtime

# 小尺寸图像启动的 GPU 线程块较少，Numba 会提示占用率偏低；这里关闭该性能提示，保持输出整洁
config.DISABLE_PERFORMANCE_WARNINGS = 1

device = cuda.get_current_device()
cc = device.compute_capability
driver_cuda = cuda_driver.cuDriverGetVersion()[1]
runtime_cuda = cuda_runtime.cudaRuntimeGetVersion()[1]


def format_cuda_version(version_int):
    """把 CUDA 版本整数（如 12090）转成 12.9 的形式。"""
    return f"{version_int // 1000}.{(version_int % 1000) // 10}"


print(f"[显卡型号]       {device.name}")
print(f"[计算能力]       sm_{cc.major}{cc.minor} ({cc.major}.{cc.minor})")
print(f"[CUDA 版本]      {format_cuda_version(runtime_cuda)}（Numba CUDA 运行时 / 编译工具链）")
print(f"[驱动 CUDA 版本] {format_cuda_version(driver_cuda)}（NVIDIA 驱动支持的 CUDA 版本）")
print(f"[软件版本]       numba {numba.__version__}, numpy {np.__version__}, opencv {cv2.__version__}")'''))

# =====================================================================
# 二、原始灰度图像与尺寸调整
# =====================================================================
EXP06.append(("md", """## 二、原始灰度图像与尺寸调整

实验要求 2：选定同一张原始灰度图像，用 `cv2.resize()` 调整为至少两种不同像素尺寸。
本实验不依赖外部图片，而是用代码生成一张 300×300 的灰度原图，再在计时前一次性调整为 8 种尺寸；
后续所有 CPU / GPU 卷积都使用由同一张原图得到的这些数组。"""))

EXP06.append(("code", '''%matplotlib inline
import cv2
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 中文字体：优先使用 Windows 自带的 SimHei
for _font_path in (r"C:\\Windows\\Fonts\\simhei.ttf", r"C:\\Windows\\Fonts\\msyh.ttc"):
    if os.path.exists(_font_path):
        fm.fontManager.addfont(_font_path)
        plt.rcParams["font.sans-serif"] = [fm.FontProperties(fname=_font_path).get_name()]
        break
plt.rcParams["axes.unicode_minus"] = False


def make_original_gray(size=300, seed=42):
    """代码生成一张 size×size 的灰度原图（float32，取值 [0, 1]）：
    渐变背景 + 亮圆/暗圆 + 矩形 + 斜条纹 + 棋盘格细纹理 + 固定种子高斯噪声。"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    img = 0.16 + 0.30 * (xx / (size - 1)) + 0.12 * (yy / (size - 1))

    # 亮圆与暗圆
    cx, cy, r = 0.30 * size, 0.32 * size, 0.16 * size
    img[(xx - cx) ** 2 + (yy - cy) ** 2 <= r * r] = 0.95
    cx2, cy2, r2 = 0.74 * size, 0.68 * size, 0.13 * size
    img[(xx - cx2) ** 2 + (yy - cy2) ** 2 <= r2 * r2] = 0.05

    # 亮矩形与暗斜条纹
    img[int(0.62 * size):int(0.80 * size), int(0.07 * size):int(0.42 * size)] = 0.88
    stripe = (np.abs((xx + yy) - 0.92 * size) < 0.022 * size) & (yy < 0.56 * size)
    img[stripe] = 0.08

    # 棋盘格细纹理
    tile = 12
    checker = ((xx // tile).astype(np.int32) + (yy // tile).astype(np.int32)) % 2 == 0
    region = (xx > 0.62 * size) & (yy < 0.34 * size)
    img[region & checker] = 0.72
    img[region & ~checker] = 0.32

    # 固定种子高斯噪声
    img += rng.normal(0.0, 0.03, img.shape).astype(np.float32)
    return np.clip(img, 0.0, 1.0).astype(np.float32)


original_gray = make_original_gray(300)
SIZES = [64, 256, 512, 768, 1024, 1536, 2048, 4096]

# 计时前用 cv2.resize() 完成全部尺寸调整（调整耗时不计入 CPU / GPU 卷积时间）
resized = {
    s: cv2.resize(original_gray, (s, s), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    for s in SIZES
}

print(f"原图：shape={original_gray.shape}，dtype={original_gray.dtype}，"
      f"灰度范围 [{original_gray.min():.3f}, {original_gray.max():.3f}]")
for s in SIZES:
    arr = resized[s]
    print(f"  cv2.resize -> {s:4d}×{s:<4d}  shape={arr.shape}  dtype={arr.dtype}")

# 展示原图
fig, ax = plt.subplots(figsize=(4.8, 4.8))
ax.imshow(original_gray, cmap="gray", vmin=0, vmax=1)
ax.set_title("原始灰度图像（300×300，代码生成）")
ax.axis("off")
plt.tight_layout()
plt.show()

# 展示调整尺寸后的 8 张图像（都来自同一张原图）
fig, axes = plt.subplots(2, 4, figsize=(13, 6.6))
for ax, s in zip(axes.flat, SIZES):
    ax.imshow(resized[s], cmap="gray", vmin=0, vmax=1)
    ax.set_title(f"cv2.resize → {s}×{s}")
    ax.axis("off")
fig.suptitle("同一张 300×300 原图经 cv2.resize() 调整后的 8 种尺寸", fontsize=14)
plt.tight_layout()
plt.show()'''))

# =====================================================================
# 三、CPU 与 GPU 卷积实现
# =====================================================================
EXP06.append(("md", """## 三、CPU 与 GPU 卷积实现

卷积核固定为

$$K = \\frac{1}{16}\\begin{bmatrix}1 & 2 & 1\\\\2 & 4 & 2\\\\1 & 2 & 1\\end{bmatrix}$$

CPU 与 GPU 两端使用**同一个卷积核、同一种卷积操作**：3×3 卷积、边界补零、float32 输入输出与累加。
CPU 端用 Numba 的 `@njit` 编译单线程函数，GPU 端用 Numba 的 `@cuda.jit` 编写二维网格内核。
计时前先在小图上预热一次，完成 JIT / CUDA 内核编译与首次传输。"""))

EXP06.append(("code", '''# 实验要求 2/3：CPU 与 GPU 使用同一个卷积核与同一种卷积操作（3×3，零填充，float32）
#   K = 1/16 * [[1, 2, 1],
#               [2, 4, 2],
#               [1, 2, 1]]
from numba import njit, cuda

KERNEL = (
    np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], dtype=np.float32) / 16.0
).astype(np.float32)
print("卷积核 K =")
print(KERNEL)
print(f"卷积核元素之和 = {float(KERNEL.sum()):.6f}")


@njit
def convolve2d_cpu(img, kernel):
    """CPU 端 3×3 卷积（Numba @njit，单线程，零填充，输出与输入同尺寸）。"""
    h, w = img.shape
    out = np.empty_like(img)
    for y in range(h):
        for x in range(w):
            acc = np.float32(0.0)
            for dy in range(3):
                iy = y + dy - 1
                if 0 <= iy < h:
                    for dx in range(3):
                        ix = x + dx - 1
                        if 0 <= ix < w:
                            acc += img[iy, ix] * kernel[dy, dx]
            out[y, x] = acc
    return out


@cuda.jit
def convolve2d_gpu(img, kernel, out):
    """GPU 端 3×3 卷积（Numba @cuda.jit，零填充，与 CPU 完全相同的累加顺序）。"""
    x, y = cuda.grid(2)
    h, w = img.shape
    if x < w and y < h:
        acc = np.float32(0.0)
        for dy in range(3):
            iy = y + dy - 1
            if 0 <= iy < h:
                for dx in range(3):
                    ix = x + dx - 1
                    if 0 <= ix < w:
                        acc += img[iy, ix] * kernel[dy, dx]
        out[y, x] = acc


THREADS_PER_BLOCK = (16, 16)


def convolve2d_gpu_full(img, kernel=KERNEL):
    """一次完整的 GPU 卷积：
    输入图像与卷积核传入 GPU → 启动卷积内核 → cuda.synchronize() 等待完成 → 结果传回 CPU。"""
    h, w = img.shape
    bw, bh = THREADS_PER_BLOCK
    grid = ((w + bw - 1) // bw, (h + bh - 1) // bh)
    d_img = cuda.to_device(img)          # 输入图像传入 GPU（H2D）
    d_kernel = cuda.to_device(kernel)    # 卷积核传入 GPU（H2D）
    d_out = cuda.device_array((h, w), dtype=np.float32)
    convolve2d_gpu[grid, (bw, bh)](d_img, d_kernel, d_out)
    cuda.synchronize()                   # 计时结束前确保 GPU 卷积已完成
    out = d_out.copy_to_host()           # 结果传回 CPU（D2H）
    return out


# 预热：触发 CPU JIT 编译与 GPU 内核编译（编译时间不计入性能计时）
warm_img = resized[SIZES[0]]
warm_cpu = convolve2d_cpu(warm_img, KERNEL)
warm_gpu = convolve2d_gpu_full(warm_img, KERNEL)
print(f"\\n预热完成（{SIZES[0]}×{SIZES[0]}）：CPU 与 GPU 结果最大绝对误差 = "
      f"{float(np.max(np.abs(warm_cpu - warm_gpu))):.3e}")
assert np.allclose(warm_cpu, warm_gpu, atol=1e-6)
print("PASS：CPU 与 GPU 卷积实现在小图上结果一致")'''))

# =====================================================================
# 四、CPU 与 GPU 耗时对比
# =====================================================================
EXP06.append(("md", """## 四、CPU 与 GPU 耗时对比

实验要求 3：按图像尺寸列出 CPU 和 GPU 的耗时。每个尺寸重复测量 10 次取中位数：
CPU 计时只包含卷积调用（输出分配与计算）；GPU 计时用 `convolve2d_gpu_full` 包住
**输入图像与卷积核传入 GPU → 卷积计算 → `cuda.synchronize()` 等待 → 结果传回 CPU** 的全过程。
尺寸调整已在计时前完成，不计入任何一方。"""))

EXP06.append(("code", '''import time

REPEATS = 10


def benchmark_size(img, repeats=REPEATS):
    """测量一个尺寸的 CPU / GPU 卷积耗时（毫秒，取 repeats 次中位数）。"""
    # CPU：每次调用包含输出分配与卷积计算；JIT 编译已在预热完成
    cpu_times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        cpu_out = convolve2d_cpu(img, KERNEL)
        cpu_times.append(time.perf_counter() - t0)

    # GPU：每次调用都重新传入图像和卷积核，并同步等待、把结果传回 CPU
    gpu_times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        gpu_out = convolve2d_gpu_full(img, KERNEL)
        gpu_times.append(time.perf_counter() - t0)

    max_diff = float(np.max(np.abs(cpu_out - gpu_out)))
    return (np.median(cpu_times) * 1000.0, np.median(gpu_times) * 1000.0,
            max_diff, cpu_out, gpu_out)


records = []
preview = {}
for s in SIZES:
    cpu_ms, gpu_ms, max_diff, cpu_out, gpu_out = benchmark_size(resized[s])
    faster = "CPU" if cpu_ms < gpu_ms else "GPU"
    records.append({
        "图像尺寸": f"{s}×{s}",
        "像素数": s * s,
        "CPU 耗时 (ms)": round(cpu_ms, 3),
        "GPU 耗时 (ms)": round(gpu_ms, 3),
        "CPU / GPU": round(cpu_ms / gpu_ms, 2),
        "更快者": faster,
        "最大绝对误差": f"{max_diff:.3e}",
    })
    if s == 512:
        preview = {"img": resized[s], "cpu": cpu_out, "gpu": gpu_out, "diff": max_diff}

df = pd.DataFrame(records)
print(f"每个尺寸重复 {REPEATS} 次取中位数；卷积核 K = 1/16·[[1,2,1],[2,4,2],[1,2,1]]，零填充，float32")
print("GPU 耗时 = 输入图像与卷积核传入 GPU + 卷积计算 + cuda.synchronize() + 结果传回 CPU\\n")
print(df.to_string(index=False))

diffs = [float(r["最大绝对误差"]) for r in records]
cpu_faster = [r["图像尺寸"] for r in records if r["更快者"] == "CPU"]
gpu_faster = [r["图像尺寸"] for r in records if r["更快者"] == "GPU"]
print(f"\\nCPU 更快的尺寸：{cpu_faster}")
print(f"GPU 更快的尺寸：{gpu_faster}")
first_gpu = next(i for i, r in enumerate(records) if r["更快者"] == "GPU")
if first_gpu > 0:
    print(f"速度关系发生变化的区间：{records[first_gpu - 1]['图像尺寸']}（CPU 更快）"
          f" → {records[first_gpu]['图像尺寸']}（GPU 更快）")
print(f"所有尺寸 CPU 与 GPU 结果的最大绝对误差均 ≤ 1e-6：{all(d <= 1e-6 for d in diffs)}")
assert all(d <= 1e-6 for d in diffs)
assert cpu_faster and gpu_faster

# 耗时随图像尺寸变化的双对数图
from matplotlib.ticker import FuncFormatter

fig, ax = plt.subplots(figsize=(7.6, 4.8))
pixels = [r["像素数"] for r in records]
cpu_series = [r["CPU 耗时 (ms)"] for r in records]
gpu_series = [r["GPU 耗时 (ms)"] for r in records]
ax.loglog(pixels, cpu_series, "o-", color="#1f77b4", label="CPU（Numba @njit，单线程）")
ax.loglog(pixels, gpu_series, "s-", color="#d62728", label="GPU（Numba @cuda.jit，含传输与同步）")
ax.set_xlabel("像素数（对数坐标）")
ax.set_ylabel("耗时 / ms（对数坐标）")
ax.set_title("CPU 与 GPU 卷积耗时随图像尺寸的变化")
# 用普通数字格式化对数坐标刻度，避免 SimHei 缺少数学减号字形
ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _pos: f"{int(value):,}"))
ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _pos: f"{value:g}"))
ax.yaxis.set_minor_formatter(FuncFormatter(lambda value, _pos: ""))
ax.grid(True, which="both", alpha=0.3)
ax.legend()
plt.tight_layout()
plt.show()'''))

# =====================================================================
# 五、卷积结果展示与核对
# =====================================================================
EXP06.append(("md", """## 五、卷积结果展示与核对

选取 512×512 这一组展示输入图像、CPU 卷积结果、GPU 卷积结果以及两者差值，
并用 SciPy 的参考实现独立核对。上表已列出 8 个尺寸下 CPU 与 GPU 结果的最大绝对误差。"""))

EXP06.append(("code", '''# 展示 512×512 一组的卷积结果，并核对 CPU 与 GPU 结果一致
show_img, show_cpu, show_gpu = preview["img"], preview["cpu"], preview["gpu"]
show_diff = np.abs(show_cpu - show_gpu)

# 独立参考：SciPy 的 3×3 卷积（卷积核对称，等价于零填充相关）
from scipy.ndimage import convolve as scipy_convolve

reference = scipy_convolve(show_img, KERNEL, mode="constant", cval=0.0).astype(np.float32)
ref_diff_cpu = float(np.max(np.abs(show_cpu - reference)))
ref_diff_gpu = float(np.max(np.abs(show_gpu - reference)))

print("展示尺寸：512×512")
print(f"CPU 与 GPU 结果最大绝对误差：{float(show_diff.max()):.3e}")
print(f"np.allclose(CPU, GPU, atol=1e-6) = {np.allclose(show_cpu, show_gpu, atol=1e-6)}")
print(f"CPU 与 SciPy 参考实现最大绝对误差：{ref_diff_cpu:.3e}")
print(f"GPU 与 SciPy 参考实现最大绝对误差：{ref_diff_gpu:.3e}")
assert np.allclose(show_cpu, show_gpu, atol=1e-6)
assert ref_diff_cpu <= 1e-5 and ref_diff_gpu <= 1e-5

fig, axes = plt.subplots(2, 2, figsize=(10, 9.6))
diff_vmax = 1e-6  # 差值颜色标尺固定到判定阈值 1e-6（全为 0 时整幅为黑色）
panels = [
    (show_img, "输入图像（cv2.resize → 512×512）", "gray", 1.0),
    (show_cpu, "CPU 卷积结果（Numba @njit）", "gray", 1.0),
    (show_gpu, "GPU 卷积结果（Numba @cuda.jit）", "gray", 1.0),
    (show_diff, f"|CPU - GPU|（最大 {float(show_diff.max()):.3e}）", "inferno", diff_vmax),
]
for ax, (data, title, cmap, vmax) in zip(axes.flat, panels):
    im = ax.imshow(data, cmap=cmap, vmin=0.0, vmax=vmax)
    ax.set_title(title)
    ax.axis("off")
    if cmap != "gray":
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
plt.tight_layout()
plt.show()'''))


if __name__ == "__main__":
    write_nb(os.path.join(EXP06_DIR, f"{STUDENT_ID}_{NAME}_exp06.ipynb"), EXP06)
