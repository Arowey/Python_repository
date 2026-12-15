# 交付说明

本仓库为《Python数据分析》课程作业交付，由十一份任务书 PDF 中的要求逐条完成。

| 目录 | 内容 |
|---|---|
| `EXP01/` | 实验报告01：Python基础与数据处理入门 |
| `HW01/` | 作业1：Data Types, Functions and Conditionals |
| `EXP02/` | 实验报告02：NumPy、SciPy、Matplotlib 与 pandas 数据处理 |
| `HW02/` | 作业2：列表，字典和类 |
| `EXP03/` | 实验报告03：正则表达式与网络结构化数据 |
| `HW03/` | 作业3：NumPy、Matplotlib 与 pandas（半圆定律、生命游戏、Iris） |
| `HW04/` | 作业4：正则表达式与结构化网页数据（12 道正则题 + 维基气候表格抓取） |
| `HW05/` | 作业5：UNIX/Linux 命令与文件处理（wget/split/wc/grep/sed 与 Shell 脚本） |
| `EXP06/` | 实验报告06：Numba CUDA 图像卷积性能比较（CPU `@njit` vs GPU `@cuda.jit`） |
| `HW06/` | 作业6：SQL 数据库（sqlite3 Big 10 热身 + Chinook 数据库查询函数） |
| `HW07/` | 作业7：图数据库（Northwind 数据导入 Neo4j，Cypher 建模与 5 道图查询） |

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

## EXP03 实验报告03

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_exp03.ipynb` | 3 个实验（PDF 编号共 10 项操作任务）全部完成，已执行、带输出；Markdown 只保留大标题，题号/匹配规则/关键结果写在代码注释里 |

| 实验 | 内容 | 关键结果 |
|---|---|---|
| 实验1 | 基础匹配：`\d+` / `\s+` / `\bcat\b`、`cat|dog`、交替分支顺序、5 种量词 | 无数字 → `\d+` 返回 `[]`；`\s+` 匹配 6 个空格；`\bcat\b` 只命中独立的 `cat`（`cats` 不命中）；`a|aa|aaa`→`['a','a','a','a']`，`aaa|aa|a`→`['aaa','a']`；`ca*t` 全匹配、`ca+t` 少 `ct`、`ca?t` 只 `ct`/`cat`、`ca{2}t` 只 `caat`、`ca{1,2}t` 只 `cat`/`caat` |
| 实验2 | 分组、回溯引用与替换 | 邮箱 `('alice','example.com')`、`('bob','test.org')`；`\b(\w+)\s+\1\b` 找出 `cat`、`bird`（`dog cat` 不命中）；`2024-05-01`→`05-01-2024`（3 行不变，分隔符沿用原字符）；电话统一为 `(123) 456-7890`、`(987) 654-3210` |
| 实验3 | BeautifulSoup 解析本地 HTML 字符串 | 标题「实验课程」；`h1` 标签名 `'h1'`、文本「数据分析」；2 个 `class="course"` 段落；2 个链接（讲义六/讲义七 + `href`）；`get_text()` 三种粒度对比（整文档 40 字符 / 单段落 9 字符 / 单链接 3 字符） |

## HW03 作业3

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_hw03.ipynb` | 3 部分共 12 项操作任务，已执行、带输出、3 张图内嵌；Markdown 只保留大标题，题号/要点/关键结果写在代码注释里 |
| `iris_corrected.csv` | 任务书第 3 部分第 4 题要求随作业提交的更正后数据（150 行 × 8 列） |

| 部分 | 内容 | 关键结果 |
|---|---|---|
| 围绕半圆定律 | `wigner_density` / `generate_wigner` / `get_spectrum` + 四个纵向子图（n=100/200/500/1000）+ KS 检验（可选任务） | `f(0)=1/π=0.3183`、`f(±2)=0`、数值积分 ≈1；Wigner 矩阵元素方差 1/n（n=500 实测 0.00199）、特征值落在 [-2,2] 且方差 ≈1；KS 统计量 D：0.0189 → 0.0125 → 0.0060 → 0.0032，**n≈500 时半圆密度已能较好拟合** |
| Conway 的生命游戏 | `is_valid_board` / `gol_step`（`np.roll` 实现环绕边界）/ `draw_gol_board` | blinker 周期 2、block 静物；滑翔机 4 步后整体平移 (1,1) 且始终 5 个活细胞；跨上下/左右边界的 blinker 仍正常翻转；非法输入抛 `TypeError`/`ValueError`；活细胞黑、死细胞白、无刻度无网格 |
| 使用 pandas DataFrame | 读 `Iris.csv`、改正第 35/38 行、新增 `Petal.Ratio`/`Sepal.Ratio`、保存 `iris_corrected.csv`、按 Species 一次聚合 5 个统计量 | 150 个数据点、6 列（`Id` 为编号、4 个测量列为 float64、`Species` 为字符串）、3 种花卉各 50 条；第 35 行改为 4.9/3.1/1.5/**0.2**、第 38 行改为 4.9/**3.6**/**1.4**/0.1；分组表 3 行 × 10 列（setosa 的 `Petal.Ratio` 均值 6.908，远大于 versicolor 3.243 与 virginica 2.781） |

说明：`Iris.csv` 的类别标签是完整写法 `Iris-setosa`，任务书正文写作 `setosa`；改正行时保留数据集原有标签，
避免多出第 4 个分组（已在 Notebook 注释中说明）。

## HW04 作业4

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_hw04.ipynb` | 2 部分共 15 项任务（12 道正则题 + 3 道抓取题），已执行、带输出；Markdown 只保留大标题，题号/思路写在代码注释里 |
| `_tools/verify_hw04.py` | 独立校验：换一种写法重算 12 道正则题，并用本地保存的 HTML 快照重新解析行名 |

| 部分 | 内容 | 关键结果 |
|---|---|---|
| Python 正则表达式练习 | 12 个函数：字符集校验、`ab*` / `ab+` / `a.*b`、IP 前导零、空格↔下划线、日期重排、a/e 开头单词、Road→Rd、≥4 字符单词、去非字母数字、去括号 | 12 题共 46 个用例全部 PASS；`192.168.001.010`→`192.168.1.10`、`000.000.000.000`→`0.0.0.0`；`a b_c d`→`a_b c_d`（一次扫描，避免两次替换互相覆盖）；`Broad Street and Roadside Road`→`Broad Street and Roadside Rd`（`\b` 保证 `Broad` 不被误改） |
| 从网页检索气候数据 | `fetch_html` + `retrieve_climate_table(s)` + `list_climate_table_row_names(s)`，在 Harbin / Madison / Boston / Hyderabad / Los Angeles 上测试 | 表格标题写在首个 `<th colspan="14">` 里、没有 `<caption>`，直接子节点只有 `<tbody>`，月份表头行全是 `<th scope="col">`；5 个城市分别得到 14 / 15 / 16 / 13 / 12 个行名；Python 页面返回 `None`；不存在的页面抛 `HTTPError`（实测 429）、不存在的域名抛 `URLError` |

说明：Buenos Aires 页面在本机多次请求都返回 **HTTP 429**，按任务书"若访问返回 403、429 或其他错误，
请说明错误，并更换可正常访问且包含气候数据表格的页面"的要求，改用 Boston / Hyderabad / Los Angeles
作为补充测试页面；其中 Boston、Hyderabad 的标题行前面多了 `v t e` 导航文字，属于需要额外处理的结构差异。

## HW05 作业5

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_hw05.ipynb` | 3 部分共 11 项任务，已执行、带输出；16 个代码单元，`execution_count` 1–16 连续 |
| `file_row_processing.sh` | 任务书要求新建的 Shell 脚本（Notebook 生成，入库便于直接查看） |
| `rows.txt` | 待处理的行号清单：1、2、168、842、1000、22653 |
| `post_processing_file.txt` | 脚本输出：6 行提取内容 + 1 行统计 |
| `mobydick.Lines-with-Mountains.txt` / `mobydick.Lines-with-Hills.txt` | `grep` 抽取结果与 `sed` 替换结果（各 6 行） |
| `_tools/verify_hw05.py` | 独立校验：用纯 Python 重算行数、拼接还原原文、核对替换与提取结果 |

| 部分 | 内容 | 关键结果 |
|---|---|---|
| 文件分割与统计 | `wget` 下载 `mobydick.txt`；`split` 默认分割；`wc -l` 统计；`split mobydick.txt part-` 再分割并列出 | 原文 **22655 行 / 1254132 字节**；默认分割得 `xaa`…`xaw` 共 **23** 个分片（前 22 个各 1000 行、最后一个 655 行）；`part-` 前缀同样 23 个文件；两种分片按序拼接都能完整还原原文 |
| 自动化文本处理操作 | `grep "Mountains"` 存文件；`echo` + `cat` 展示；`sed 's/Mountains/Hills/g'` 替换后再展示 | 含 `Mountains` 的 **6 行**，替换后同样 6 行且不再含 `Mountains`；如 `...in Stone; in Mountains; in Stars.` → `...in Stone; in Hills; in Stars.` |
| 文件行处理 | 新建 `file_row_processing.sh`（`set -euo pipefail` + `input_text`/`rows_file`/`output_file`），用 `subprocess` 运行 | 6 个行号全部提取并写入结果文件，末行 `共处理 6 行`；用 Python 逐行复核与原文一致；另用非法行号 `abc` 验证脚本写完第 1 行后立即以退出码 1 终止 |

说明：任务书给的下载地址是 GitHub 的 **blob 页面**（网页包装），`wget` 直接取只会拿到 HTML，
因此改用同一文件的 raw 内容地址；本机 `raw.githubusercontent.com` 被阻断时，代码自动退回
GitHub Contents API 的 raw 媒体类型（同一个文件，1254132 字节一致）。

## EXP06 实验报告06

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_exp06.ipynb` | 实验06 全部要求，已执行、带输出；6 个代码单元，`execution_count` 1–6 连续；4 张图以 `image/png` 内嵌 |
| `_tools/verify_exp06.py` | 独立校验：重跑代码单元、用 SciPy 参考卷积复核 CPU/GPU 结果、解析耗时表并核对计时口径 |

| 部分 | 内容 | 关键结果 |
|---|---|---|
| 显卡与 CUDA 环境 | 用 Numba CUDA 设备与 CUDA Python 绑定打印显卡型号、计算能力、CUDA 运行时/驱动版本 | **NVIDIA GeForce RTX 4060 Laptop GPU**（`sm_89`）；CUDA 运行时/编译工具链 **12.9**，驱动支持 **13.5**；Numba 0.68.1 + numba-cuda 0.30.4 + OpenCV 5.1.0 |
| 原始灰度图像与尺寸调整 | 代码生成一张 300×300 灰度原图（渐变 + 圆/矩形/斜条纹/棋盘格 + 固定种子噪声），计时前用 `cv2.resize()` 调整为 8 种尺寸 | 原图 `(300, 300) float32`，范围 `[0, 1]`；8 种尺寸：64、256、512、768、1024、1536、2048、4096（均来自同一张原图，调整不计入卷积计时） |
| CPU / GPU 卷积 | 固定卷积核 `K = 1/16·[[1,2,1],[2,4,2],[1,2,1]]`；CPU 用 Numba `@njit` 单线程，GPU 用 Numba `@cuda.jit` 二维网格（16×16 线程块），同为 3×3 零填充 float32 | 预热后 64×64 上 CPU 与 GPU 结果最大绝对误差 **0.000e+00**；与 SciPy 参考实现误差 **1.192e-07**（float32 舍入） |
| 耗时对比（10 次中位数） | 按图像尺寸列出 CPU 与 GPU 耗时；GPU 计时包含图像与卷积核传入 GPU、卷积计算、`cuda.synchronize()` 以及结果传回 CPU | 64×64：CPU 0.010 ms / GPU 0.712 ms；512×512：CPU 0.869 ms / GPU 1.683 ms；768×768：CPU 1.620 ms / GPU 1.988 ms；**1024×1024：CPU 2.949 ms / GPU 2.537 ms**；4096×4096：CPU 46.325 ms / GPU 25.650 ms。**CPU 更快：64~768；GPU 更快：1024~4096**，速度关系变化区间为 768×768 → 1024×1024 |

说明：本机没有安装完整 CUDA Toolkit，`exp06` 环境通过 pip 安装 `numba-cuda[cu12]`（含
`nvidia-cuda-nvcc-cu12` / `nvidia-cuda-nvrtc-cu12` / `nvidia-cuda-runtime-cu12` 12.9 组件），
Numba 编译 GPU 内核时自动使用这些 CUDA 组件，无需单独安装 CUDA Toolkit。图像全部由代码生成，
不依赖外部图片；4 张图（原图、8 种尺寸对比、耗时双对数图、512×512 卷积结果与差值）均内嵌在 Notebook 中。

## HW06 作业6

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_hw06.ipynb` | 2 部分共 7 项任务，已执行、带输出；8 个代码单元，`execution_count` 1–8 连续 |
| `big10.db` | 热身题 1 由 `sqlite3` 创建的数据库：只含用户表 `t_big10west`（5 列 7 行，威斯康星大学已更正为 1848） |
| `Chinook_Sqlite.sqlite` | 任务书指定的 Chinook SQLite 数据库（1,007,616 字节，放在当前工作目录供相对路径访问） |
| `_tools/verify_hw06.py` | 独立校验：核对数据库表结构/数据，隔离执行 Notebook 代码单元，用独立 SQL/Python 重算三个查询函数并检查异常 |

| 部分 | 内容 | 关键结果 |
|---|---|---|
| 热身：sqlite3 | 创建 `big10.db` 与 `t_big10west`（ID、University、City、State、Founded，7 行）；把更正威斯康星大学年份的 SQL 存入 `big10_correction` 并执行 | 用户表只有 `t_big10west`；7 行与题目表格一致；`big10_correction = "UPDATE t_big10west SET Founded = 1848 WHERE University = '威斯康星大学' AND Founded = 1849"`，执行后威斯康星大学 Founded 由 1849 变为 **1848** |
| 关系型数据库与 SQL | 查询表格数量 `n_tables` 与表名列表 `table_names`；实现 `list_album_ids_by_letter`、`list_song_ids_by_album_letter`、`total_cost_by_album_letter` 并写测试用例 | `n_tables = 11`，`table_names = ['Album', 'Artist', 'Customer', 'Employee', 'Genre', 'Invoice', 'InvoiceLine', 'MediaType', 'Playlist', 'PlaylistTrack', 'Track']`；首字母 `a`/`A`：**32 张专辑、369 首歌、总成本 366.31**；`z`：专辑 Zooropa 的 **10 首歌（TrackId 3028–3037）、总成本 9.90**（歌名不以 Z 开头也按专辑标题匹配）；非字符串抛 `TypeError`、长度不为 1 抛 `ValueError` |

说明：三个查询都用 `UPPER(SUBSTR(Title, 1, 1)) = UPPER(?)` 按首字符比较，而不是 `LIKE`，
因此 `%`、`_` 会被当作字面字符（返回空列表 / 0.0），不会被当成 SQL 通配符；`Track` 与 `Album`
通过 `Track.AlbumId = Album.AlbumId` 连接。每个函数都附带正常、大小写、边界、空匹配与异常输入测试。

## HW07 作业7

| 文件 | 说明 |
|---|---|
| `20244080305_郭乾威_hw07.ipynb` | 4 个图数据建模任务 + 5 道 Cypher 查询，已执行、带输出；13 个代码单元，`execution_count` 1–13 连续 |
| `data/products.csv`、`categories.csv`、`suppliers.csv`、`customers.csv`、`orders.csv`、`order-details.csv` | 任务书指定的 6 个 Northwind CSV，启动 Neo4j 容器时挂载为 `import` 目录 |
| `_tools/verify_hw07.py` | 独立校验：核对 Notebook 结构，逐字段比对图数据库与 CSV，用纯 Python 重算 5 道查询并与 Cypher 结果比对 |

| 部分 | 内容 | 关键结果 |
|---|---|---|
| 加载产品、类别与供应商节点 | `LOAD CSV WITH HEADERS` 读取 3 个 CSV；`toInteger`/`toFloat`/布尔表达式设置字段类型，字符串 `"NULL"` 转为 `null`；为 `productID`、`categoryID`、`supplierID` 建索引 | Product **77**、Category **8**、Supplier **29**；`unitPrice` 为 FLOAT、`unitsInStock` 为 INTEGER、`discontinued` 为 BOOLEAN；3 个 RANGE 索引创建成功 |
| 外键转换为图关系 | `Product -[:PART_OF]-> Category`、`Supplier -[:SUPPLIES]-> Product` | `PART_OF` **77** 条、`SUPPLIES` **77** 条，端点与 `products.csv` 的 `categoryID`/`supplierID` 逐条一致 |
| 加载客户与订单数据 | 加载 Customer / Order 节点并建索引；`orderDate` 等转 `datetime`，`freight` 转浮点；建立 `Customer -[:PURCHASED]-> Order` | Customer **91**、Order **830**、`PURCHASED` **830**；`orderDate` 为 ZONED DATETIME，21 个未发货订单 `shippedDate` 为 `null` |
| 订单明细建模为关系 | `order-details.csv` 建模为 `Order -[r:ORDERS]-> Product`，关系属性 `quantity`、`unitPrice`、`discount` | `ORDERS` **2155** 条，`quantity` 合计 **51317**；无重复 `(orderID, productID)` 组合，每个订单都有明细 |
| 查询 1：每个供应商提供的产品类别（去重） | 沿 `SUPPLIES → PART_OF` 遍历，`DISTINCT` 去重后 `collect` | **29** 个供应商；如 Exotic Liquids 供应 Beverages、Condiments；G'day 供应 Grains/Cereals、Meat/Poultry、Produce；Pavlova 与 Plutzer 各供应 5 个类别 |
| 查询 2：提供“Produce”类别产品的供应商 | 按 `Category {categoryName: 'Produce'}` 过滤后反向查找 | **5** 家：G'day、Grandma Kelly's Homestead、Mayumi's、Plutzer Lebensmittelgroßmärkte AG、Tokyo Traders |
| 查询 3：购买过“Produce”产品的客户及总购买量 | 沿 `PURCHASED → ORDERS → PART_OF` 匹配 Produce 产品，按客户 `sum(r.quantity)` | **63** 位客户；前三：Ernst Handel **353**、QUICK-Stop **242**、Save-a-lot Markets **152** |
| 查询 4：销售数量最多的前 5 个产品 | 按产品 `sum(r.quantity)` 降序取前 5 | Camembert Pierrot **1577**、Raclette Courdavault **1496**、Gorgonzola Telino **1397**、Gnocchi di nonna Alice **1263**、Pavlova **1158** |
| 查询 5：每位客户购买过的不同产品类别数量（降序） | 按客户 `count(DISTINCT cat.categoryName)` 降序 | **89** 位有订单客户；36 位买齐 8 类，21 位 7 类；FISSA 与 Paris spécialités 无订单（0 类）未出现在结果中 |

说明：任务书给出的 CSV 链接为 `http://data.neo4j.com/northwind/*.csv`，本机网络无法直连该域名，
因此从 Neo4j 官方示例仓库 `neo4j-graph-examples/northwind` 的 `import/` 目录下载同名文件（同为官方
Northwind 示例数据，77 个产品、8 个类别、29 个供应商、91 个客户、830 张订单、2155 条明细），保存在
`HW07/data/` 供容器挂载。Neo4j 使用 Docker 镜像 `neo4j:5-community`（Kernel 5.26.35 Community），
启动命令与连接参数写在 Notebook 封面；Notebook 通过 `neo4j` Python 驱动连接 `bolt://localhost:7687`。

## 提交说明

- 学号 20244080305，姓名 郭乾威；各 Notebook 的第一个代码框 `STUDENT_ID` 已按要求替换为 `20244080305`。
- **排版要求（本人确认）**：Markdown 只保留**大标题**（H1 文档标题 + H2 各大节标题，
  HW03 为 `围绕半圆定律`/`Conway 的生命游戏`/`使用 pandas DataFrame`，
  EXP03 为 `实验1`~`实验3`），其余小标题与解释性段落全部去掉；
  每个操作任务的**题号、要点与关键结果写在对应代码单元的 `#` 注释里**，
  代码单元格保留真实运行输出，题目与代码仍一一对应。
- HW02/EXP02/HW05 三份任务书的"提交补充说明"要求：按代码单元从上到下数，在**第 2 个代码单元**加入一行
  Python 注释 `# bonjour`。三份均满足（均在该单元首行），注释保留在最终 `.ipynb` 中。
  **HW03、EXP03、HW04 的任务书没有这一条要求**，因此这三份 Notebook 未加该注释。
- EXP02 第 2 个代码单元还承担"固定随机种子 + 中文字体 + inline 绘图"的公共设置职责；
  HW03 的第 3 个代码单元承担同样的职责（固定种子 42、`SimHei` 字体、库版本自检）。
- HW03 除 Notebook 外还需提交 `iris_corrected.csv`（任务书第 3 部分第 4 题），已放在 `HW03/` 目录下；
  EXP03 任务书只要求提交 `学号_姓名_exp03.ipynb`。
- HW04 任务书只要求改学号，**没有** `# bonjour` 要求。第二部分会联网抓取维基百科页面，
  页面内容与表格结构会随更新变化，Notebook 中已注明实际 URL 与访问日期（2026-11-30）。
- HW05 要求"在 UNIX/Linux 环境中完成，Windows 用 WSL"。本机 WSL 不可用，改用 **Git Bash**
  （GNU coreutils 8.32 + GNU Wget 1.25.0）作为 POSIX 环境；Notebook 里所有命令都经
  `subprocess.run([SHELL, "-c", ...])` 执行，`SHELL` 在 Linux 上自动取 `/bin/bash`，
  在 Windows 上由环境变量 `HW05_SHELL` 指定 Git Bash 路径。
- HW06 与 EXP06 的任务书都只要求改学号，**没有** `# bonjour` 要求；两份 Notebook 均未加该注释。
  HW06 引用数据库文件时使用相对路径 `big10.db` 与 `Chinook_Sqlite.sqlite`，因此两份数据库文件
  与 Notebook 放在同一目录（`HW06/`）下；`big10.db` 由 Notebook 第 2 个代码单元重新生成，
  重复运行时会先删表再重建，结果保持一致。
- EXP06 要求在配有 NVIDIA 显卡的电脑上完成，本机为 **NVIDIA GeForce RTX 4060 Laptop GPU**。
  原图由代码生成（不依赖外部图片）；调整尺寸在计时前完成；GPU 计时包含 H2D 传输（图像 + 卷积核）、
  卷积计算、`cuda.synchronize()` 和 D2H 结果回传；CPU 与 GPU 使用同一卷积核、同一种零填充 float32 卷积。
  若在没有 NVIDIA 显卡的机器上打开，代码单元 3 之后的 CUDA 部分无法运行，属于实验硬件前提，不影响提交内容。
- HW07 任务书要求提交 `学号_姓名_hw07.ipynb`，**没有** `# bonjour` 要求，Notebook 未加该注释。
  作业依赖运行中的 Neo4j 5 数据库：封面给出了 `docker run` 启动命令（容器 `hw07-neo4j`，挂载
  `HW07/data` 到 `/var/lib/neo4j/import`，密码 `hw07password`）。Notebook 第 3 个代码单元先清空图数据库
  再重新加载，重复运行结果一致；若机器上没有该容器，代码单元无法执行，但提交的 `.ipynb` 已保留全部真实输出。

## 排版标准（后续实验/作业沿用）

1. **Markdown 只保留大标题**：H1 文档标题（`# 作业X：…` / `# 实验报告XX：…`）+ 各大节的 H2 标题；
   不使用 `###` 及以下小标题，也不写解释性段落。
2. 每个操作任务的**题号、要点与关键结果写在对应代码单元的 `#` 注释里**，保证"题目 ↔ 代码单元"一一对应。
3. 代码单元保留真实运行输出；提交前**重启内核、从上到下运行全部代码**，`execution_count` 从 1 连续、无 `error`。
4. 任务书要求时，`# bonjour` 注释保留在**第 2 个代码单元**（仅 HW02/EXP02 的任务书有此要求）。
5. 图表直接内嵌显示（`image/png`），不另存文件；随机过程固定种子。
6. 生成脚本放在 `_tools/`：`build_*.py`（生成）→ `lean_notebooks.py`（只留大标题，生成脚本自动调用）
   → `run_nb.py`（重启内核执行）→ `lead_verify.py` / `verify_*.py`（独立校验）。

## 运行环境

- **EXP01 / HW01 / HW02**：独立的 Python 3.12 环境 `exp01`（非 base 环境），只依赖标准库与 Jupyter 栈。
- **EXP02**：独立 conda 环境 `exp02`（Python 3.12.16、NumPy 2.5.4、SciPy 1.18.1、Matplotlib 3.11.2、pandas 3.1.0），
  非 base 环境；中文字体使用 `SimHei`，三张图均以 `image/png` 内嵌显示（未存盘）。
- **EXP03 / HW03**：独立 conda 环境 `exp03`（由 `exp02` 克隆后离线安装 BeautifulSoup 4.15.0 + soupsieve 3.0.3，
  其余版本同上），非 base 环境；两份 Notebook 的 `[Conda 环境]` 均打印 `exp03`。
- **HW04**：同样使用 `exp03` 环境（Python 3.12 + BeautifulSoup 4.15.0），`[Conda 环境]` 打印 `exp03`。
  抓取部分需要能访问 `en.wikipedia.org`；本机执行时通过本地代理转发，Notebook 代码本身不依赖任何代理设置。
  HW03 的三张图（半圆定律 4 子图、滑翔机 5 连图、blinker/block 对照图）以 `image/png` 内嵌显示，未存盘。
- **HW05**：同样使用 `exp03` 环境（只用标准库 `subprocess`/`pathlib`），`[Conda 环境]` 打印 `exp03`。
  Shell 为 Git Bash（`C:\Program Files\Git\bin\bash.exe`），另在 `_tools/bin/` 放置 GNU Wget 1.25.0
  （该目录已在 `.gitignore` 中排除）；本机执行时用 `_tools/wgetrc` 关闭证书校验以适配本地代理的
  MITM 证书，Notebook 里的命令本身仍是标准的 `wget -O mobydick.txt <URL>`。
- **HW06**：同样使用 `exp03` 环境（只用标准库 `sqlite3`/`pathlib`），`[Conda 环境]` 打印 `exp03`。
- **HW07**：同样使用 `exp03` 环境（额外安装 `neo4j` 5.28.4 Python 驱动），`[Conda 环境]` 打印 `exp03`；
  数据库为 Docker 容器 `hw07-neo4j`（镜像 `neo4j:5-community`，Kernel 5.26.35 Community，端口 7474/7687），
  执行 Notebook 与 `verify_hw07.py` 时需先按封面命令启动该容器。
- **EXP06**：独立虚拟环境 `exp06`（基于 `exp03` 的 Python 3.12.16，`--system-site-packages` 继承其余包），
  `[Conda 环境]` 打印 `exp06`。关键版本：NumPy 2.2.6（`numba-cuda` 与 NumPy 2.5 不兼容，降级到 2.2.6）、
  Numba 0.68.1、numba-cuda 0.30.4、llvmlite 0.50.0、OpenCV 5.1.0、SciPy 1.18.1、Matplotlib 3.11.2、
  pandas 3.1.0；CUDA 侧通过 `numba-cuda[cu12]` 安装 12.9 的 `nvidia-cuda-nvcc-cu12`、`nvidia-cuda-nvrtc-cu12`、
  `nvidia-cuda-runtime-cu12`、`cuda-bindings` 等 pip 组件，不依赖本机安装完整 CUDA Toolkit。
  显卡为 NVIDIA GeForce RTX 4060 Laptop GPU（计算能力 8.9）；4 张图以 `image/png` 内嵌显示，未存盘。
- 十一份 Notebook 均在**重启内核后从上到下运行全部代码单元**：EXP02/HW03/EXP03/EXP06 的随机过程固定种子
  （42），最终 `.ipynb` 中 `execution_count` 从 1 连续递增、无 `error` 输出。
- 本机沙箱下有两个仅影响**执行过程**的环境设置（已写入 `_tools/run_nb.py` 的默认值，不影响交付内容）：
  `MKL_THREADING_LAYER=SEQUENTIAL`（Intel OpenMP 线程层在受限环境中会导致 BLAS 原生崩溃）、
  `MPLCONFIGDIR`（指向工作区内可写的缓存目录）。在普通机器上直接"重启内核并全部运行"无需这些设置。
- 另有一处本机环境修补：conda 版 pyzmq 自带的 libzmq 在本机启动内核时会报
  `Bad file descriptor (epoll.cpp)`，`exp03` 中已替换为 PyPI wheel 版 pyzmq 27.2.0（libzmq 4.3.5），
  属本地环境问题，与交付内容无关。

## 说明

- 十一份原始任务书 PDF（`EXP01.pdf`、`HW01.pdf`、`EXP02.pdf`、`HW02.pdf`、`EXP03.pdf`、`HW03.pdf`、
  `HW04.pdf`、`HW05.pdf`、`EXP06.pdf`、`HW06.pdf`、`HW07.pdf`）保留在各自目录中，未作修改；
  `HW03/Iris.csv` 与 `HW06/Chinook_Sqlite.sqlite` 为任务书指定的原始数据，同样未改动。
  HW05 运行时下载的 `mobydick.txt` 与 `split` 产生的 46 个分片体积较大，已在 `.gitignore` 中排除，
  重跑 Notebook 即可重新生成。`HW06/big10.db` 由 Notebook 生成并入库（8 KB），便于直接检查
  `t_big10west` 的 7 行数据与更正后的 1848 年。
- `_tools/` 为完成过程中的辅助脚本（PDF 取字 `pdf2txt.py` / `pdftext.py`、Notebook 执行 `run_nb.py`、
  生成脚本 `build_*.py`、Markdown 精简 `lean_notebooks.py`、独立校验 `verify_*.py` / `lead_verify.py`、
  离线装包 `wheelinstall.py`），不影响作业内容，可按需忽略或删除；体积较大的本地环境目录已在 `.gitignore` 中排除。
- 复现流水线：`build_hw0X.py` / `build_exp0X.py`（生成）→ `run_nb.py`（重启内核执行）
  → `verify_hw0X.py` / `verify_exp0X.py`（独立校验，不采信 Notebook 自己打印的标签，而是重算后比对）。
  HW03/EXP03 的生成脚本直接产出"只留大标题"的最终形态，因此没有再调用 `lean_notebooks.py`。
- 本轮新增的独立校验：`verify_hw03.py`（重算半圆密度/CDF、用相同种子重建 Wigner 矩阵比对 KS 统计量、
  用显式双重循环的独立实现验证生命游戏、重算 iris 修正值与分组统计、逐项核对 `iris_corrected.csv`）、
  `verify_exp03.py`（重跑全部正则与 BeautifulSoup 任务后比对输出）、
  `verify_hw04.py`（换一种写法重算 12 道正则题，并用本地 HTML 快照重新解析行名）、
  `verify_hw05.py`（用纯 Python 重算行数、按序拼接分片还原原文、核对 grep/sed 结果与脚本输出）、
  `verify_hw06.py`（核对 `big10.db` 表结构/数据、验证 `big10_correction` 的更正效果、隔离执行 Notebook 代码单元并用独立 SQL/Python 重算三个查询函数及异常检查）、
  `verify_exp06.py`（重跑代码单元、用 SciPy 参考卷积复核 CPU/GPU 结果、检查图像均来自同一张原图、解析耗时表并核对 GPU 计时口径）、
  `verify_hw07.py`（核对 Notebook 结构，逐字段比对 Neo4j 图数据与 CSV，并从 Notebook 提取 Q1~Q5 用纯 Python 重算后比对，共 40 项检查）。
  七份校验均 `ALL CHECKS PASSED`。
