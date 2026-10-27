# 交付说明

本仓库为《Python数据分析》课程作业交付，由四份任务书 PDF 中的要求逐条完成。

| 目录 | 内容 |
|---|---|
| `EXP01/` | 实验报告01：Python基础与数据处理入门 |
| `HW01/` | 作业1：Data Types, Functions and Conditionals |
| `EXP02/` | 实验报告02：NumPy、SciPy、Matplotlib 与 pandas 数据处理 |
| `HW02/` | 作业2：列表，字典和类 |

## EXP01 实验报告01

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_exp01.ipynb` | 实验1~5 全部 33 个操作任务，已执行、带输出 |
| `student_utils.py` | 实验4第7题要求的模块（`parse_student`） |
| `exp01_data/students.txt` | 实验4第2题的数据文件（含刻意无效记录） |
| `exp01_data/report.txt` | 实验4第5题输出，含 `w` 覆盖与 `a` 追加的对比证据 |
| `exp01_data/students.pkl` | 实验4第6题 pickle 往返验证产物 |

模拟成绩数据（题目给定）：

```python
names = ["Alice", "Bob", "Carol", "David", "Eva", "Frank"]
scores = [85, 58, 92, 76, 60, 89]
```

关键结果：有效记录 6 条、无效记录 3 条（`Grace,abc` 非整数、`Henry,105` 越界、`Incomplete` 字段不足），
有效记录平均分 76.67、及格率 83.33%。

## HW01 作业1

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_hw01.ipynb` | 4 部分共 16 小题，已执行、带输出 |

涵盖：热身在函数（`say_hi` / `goat_pad` / `print_n`）、欧几里得算法（`gcd`）、
近似欧拉数 e（`euler_limit` / `euler_infinite_sum` / `euler_approx` / `print_euler_sum_table`）、
测试整数属性（`is_power_of_2` / `is_power`）。

关键结果：`gcd(2018,2019)=1`、`gcd(1200,300)=300`、`gcd(5040,60)=60`；
`euler_infinite_sum(0)=0`、`(1)=1`、`(4)≈2.667`。

## EXP02 实验报告02

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_exp02.ipynb` | 4 个实验（PDF 编号共 22 项操作任务）全部完成，已执行、带输出、3 张图内嵌；Markdown 只保留大标题，题号/要点/关键结果写在代码注释里 |

| 实验 | 内容 | 关键结果 |
|---|---|---|
| 实验1 | NumPy 数组、dtype/shape/ndim、reshape、索引、掩码、`*` 与 `@` | `reshape` 元素总数必须不变；`a[1]→(4,)`、`a[:,0:3]→(3,3)`、`a[a>6]→(5,)`；`*` 逐元素 vs `@` 矩阵乘 |
| 实验2 | 模拟成绩、抽样、打乱、缺失值、内存表格（种子 42） | n=1000，mean 69.7093、std 9.8816、极差 66.4841；`permutation` 返回新数组、`shuffle` 原地；3 个 nan → `mean` 为 nan、`np.nanmean`=69.7132 |
| 实验3 | SciPy 解方程/求根/优化/t 检验 + Matplotlib 三图 | 方程组解 (2, 3)、残差 1.78e-15；`x²−2=0` 根 ±1.4142135624；`f(x)=x²+x+2` 极小点 (−0.5, 1.75)；t=−8.3166、p=1.44e-14<0.05，拒绝原假设 |
| 实验4 | DataFrame、loc/iloc、apply/agg/rank、groupby/transform/filter、cov/corr | Total/Average 与手算一致（Alice 273/91.00 … Frank 243/81.00）；A 组 Python 均分 87.00、B 组 80.33，阈值 80 时两组都保留（另给阈值 85 演示仅保留 A 组）；cov(Math,English)=62.57>0、corr=0.6535（中等偏强正相关） |

补充：实验2第5题用 `io.StringIO` + `to_csv`/`read_csv` 完成**纯内存 CSV 读写**，未写任何磁盘文件，
该表格变量在实验4 开头直接复用；所有随机过程固定 `SEED = 42`，两次执行结果一致。

## HW02 作业2

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_hw02.ipynb` | 4 部分共 14 小题，已执行、带输出；Markdown 只保留大标题，题号/要点写在代码注释里 |

涵盖：字符串的乐趣（`is_palindrome` / `is_abecedarian` / `remove_vowels`）、
列表的乐趣（`list_reverse` / `is_sorted`）、作为向量的元组（`vec_scalar_mult` / `vec_inner_product` /
`check_valid_mx` / `mx_vec_mult`）、更多向量的乐趣（`Vector` 类：默认值、比较运算符、`dot`、标量与逐元素乘法）。

关键结果：`is_palindrome("T A C O cat")=True`、`remove_vowels("audio")="d"`；
`vec_inner_product((1,2,3),(4,5,6))=32.0`；`mx_vec_mult(((1,2),(3,4),(5,6)),(1,2))=(5,11,17)`；
`Vector(2,(1,2)).dot(Vector(2,(3,4)))=11`、`Vector(2,(2,3))*Vector(2,(4,5))` 元素为 (8, 15)；
维度不同时比较运算符抛异常；`is_sorted` 单次遍历实现（未使用内置排序）。

## 提交说明

- 学号 20244080305，姓名 郭乾威；两份 Notebook 的第一个代码框 `STUDENT_ID` 已按要求替换为 `20244080305`。
- **排版要求（本人确认）**：两份新 Notebook 的 Markdown 只保留**大标题**（H1 文档标题 + H2 各大节标题：
  `字符串的乐趣`/`列表的乐趣`/`作为向量的元组`/`更多向量的乐趣`；`实验1`~`实验4`），
  其余小标题与解释性段落全部去掉；每个操作任务的**题号、要点与关键结果写在对应代码单元的 `#` 注释里**，
  代码单元格保留真实运行输出，题目与代码仍一一对应。
- 两份任务书"提交补充说明"要求：按代码单元从上到下数，在**第 2 个代码单元**加入一行 Python 注释 `# bonjour`。
  HW02 与 EXP02 均满足（HW02 在第 2 个代码单元首行，EXP02 在第 2 个代码单元的固定种子/字体设置单元首行），
  注释保留在最终 `.ipynb` 中。
- EXP02 第 2 个代码单元还承担"固定随机种子 + 中文字体 + inline 绘图"的公共设置职责。

## 排版标准（后续实验/作业沿用）

1. **Markdown 只保留大标题**：H1 文档标题（`# 作业X：…` / `# 实验报告XX：…`）+ 各大节的 H2 标题；
   不使用 `###` 及以下小标题，也不写解释性段落。
2. 每个操作任务的**题号、要点与关键结果写在对应代码单元的 `#` 注释里**，保证"题目 ↔ 代码单元"一一对应。
3. 代码单元保留真实运行输出；提交前**重启内核、从上到下运行全部代码**，`execution_count` 从 1 连续、无 `error`。
4. 任务书要求的 `# bonjour` 注释保留在**第 2 个代码单元**。
5. 图表直接内嵌显示（`image/png`），不另存文件；随机过程固定种子。
6. 生成脚本放在 `_tools/`：`build_*.py`（生成）→ `lean_notebooks.py`（只留大标题，生成脚本自动调用）
   → `run_nb.py`（重启内核执行）→ `lead_verify.py` / `verify_*.py`（独立校验）。

## 运行环境

- **EXP01 / HW01 / HW02**：独立的 Python 3.12 环境 `exp01`（非 base 环境），只依赖标准库与 Jupyter 栈。
- **EXP02**：独立 conda 环境 `exp02`（Python 3.12.16、NumPy 2.5.4、SciPy 1.18.1、Matplotlib 3.11.2、pandas 3.1.0），
  非 base 环境；中文字体使用 `SimHei`，三张图均以 `image/png` 内嵌显示（未存盘）。
- 三份（含本轮两份）Notebook 均在**重启内核后从上到下运行全部代码单元**：EXP02 连跑两遍结果一致
  （种子固定），最终 `.ipynb` 中 `execution_count` 从 1 连续递增、无 `error` 输出。
- 本机沙箱下有两个仅影响**执行过程**的环境设置（已写入 `_tools/run_nb.py` 的默认值，不影响交付内容）：
  `MKL_THREADING_LAYER=SEQUENTIAL`（Intel OpenMP 线程层在受限环境中会导致 BLAS 原生崩溃）、
  `MPLCONFIGDIR`（指向工作区内可写的缓存目录）。在普通机器上直接"重启内核并全部运行"无需这些设置。

## 说明

- 两份原始任务书 PDF（`EXP01.pdf`、`HW01.pdf`、`EXP02.pdf`、`HW02.pdf`）保留在各自目录中，未作修改。
- `_tools/` 为完成过程中的辅助脚本（PDF 取字 `pdf2txt.py` / `pdftext.py`、Notebook 执行 `run_nb.py`、
  生成脚本 `build_*.py`、Markdown 精简 `lean_notebooks.py`、独立校验 `verify_*.py` / `lead_verify.py`、
  离线装包 `wheelinstall.py`），不影响作业内容，可按需忽略或删除；体积较大的本地环境目录已在 `.gitignore` 中排除。
- 复现流水线：`build_hw02.py` / `build_exp02.py`（生成）→ `lean_notebooks.py`（只留大标题、题号写入代码注释，
  已由生成脚本自动调用）→ `run_nb.py`（重启内核执行）→ `lead_verify.py` / `verify_*.py`（独立校验）。
