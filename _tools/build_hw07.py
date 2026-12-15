# -*- coding: utf-8 -*-
"""Generate the HW07 deliverable notebook (no execution).

Run:  python _tools/build_hw07.py
Then execute in place with _tools/run_nb.py (env exp03, Neo4j container running).
"""
import json
import os

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
HW07_DIR = os.path.join(ROOT, "HW07")

STUDENT_ID = "20244080305"
NAME = "郭乾威"


def cells_from(spec):
    out = []
    for i, (kind, src) in enumerate(spec):
        cid = f"hw07-{i:03d}"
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


HW07 = []

# =====================================================================
# 封面
# =====================================================================
HW07.append(("md", f"""# 作业7：图数据库

- 作者：丁平尖
- 完成人：{NAME}（学号 {STUDENT_ID}）
- 作业编号：**07**
- Notebook 文件名：`{STUDENT_ID}_{NAME}_hw07.ipynb`

> 本次作业把经典的 Northwind 商业数据从关系型数据库模型迁移到图数据库 **Neo4j**：
> 用 `LOAD CSV` 加载产品、类别、供应商、客户、订单与订单明细，建立索引，把外键和连接表
> 转化为显式的图关系（`PART_OF`、`SUPPLIES`、`PURCHASED`、`ORDERS`），最后用 Cypher
> 完成 5 道业务查询。每个步骤都附有节点 / 关系计数、属性类型检查和测试断言，代码单元保留真实运行输出。
>
> **运行环境**：Python 3.12（conda 环境 `exp03`，`neo4j` 驱动 5.28.4）+
> Neo4j 5.26.35 Community（Docker 容器 `hw07-neo4j`）。CSV 文件放在 `HW07/data/`，
> 启动容器时把该目录挂载为 Neo4j 的 `import` 目录，因此 Cypher 中可以直接写
> `file:///products.csv` 等相对路径：
>
> ```bash
> docker run -d --name hw07-neo4j -p 7474:7474 -p 7687:7687 \\
>   -e NEO4J_AUTH=neo4j/hw07password \\
>   -v "C:/Users/guoqi/Desktop/南华大学/python数据分析/HW07/data:/var/lib/neo4j/import" \\
>   neo4j:5-community
> ```
>
> Notebook 通过 `bolt://localhost:7687` 连接数据库（默认用户名 `neo4j`、密码 `hw07password`，
> 可用环境变量 `NEO4J_URI` / `NEO4J_USER` / `NEO4J_PASSWORD` 覆盖）。
> 6 个 CSV 文件来自 Neo4j 官方 Northwind 示例数据（`data.neo4j.com/northwind/*.csv`）。"""))

# =====================================================================
# 身份信息
# =====================================================================
HW07.append(("code", """import hashlib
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
# 连接与工具函数
# =====================================================================
HW07.append(("md", """## 环境与连接"""))

HW07.append(("code", '''# 连接本地 Neo4j 5 数据库（Docker 容器 hw07-neo4j，bolt 端口 7687）
# 连接参数可用环境变量覆盖；默认值与封面给出的启动命令一致
# 定义工具函数：run_write 执行写操作并返回更新计数器，run_query 执行只读查询，
# print_table 把查询结果按列打印
import os
from neo4j import GraphDatabase

NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "hw07password")

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
driver.verify_connectivity()

with driver.session() as session:
    info = session.run(
        "CALL dbms.components() YIELD name, versions, edition "
        "RETURN name, versions[0] AS version, edition"
    ).single()

print(f"已连接 {NEO4J_URI}")
print(f"数据库：{info['name']} {info['version']}（{info['edition']}）")


def run_write(cypher, **params):
    """执行写操作（建索引 / LOAD CSV / 建关系），返回 (返回行, 更新计数器)。"""
    with driver.session() as session:
        result = session.run(cypher, **params)
        rows = result.data()
        counters = result.consume().counters
    return rows, counters


def run_query(cypher, **params):
    """执行只读查询并返回字典列表。"""
    with driver.session() as session:
        return session.run(cypher, **params).data()


def print_table(rows, headers):
    """按列打印查询结果，便于在 Notebook 中直接阅读。"""
    print(" | ".join(headers))
    print("-+-".join("-" * len(h) for h in headers))
    for row in rows:
        print(" | ".join(str(row[h]) for h in headers))
    print(f"共 {len(rows)} 行")'''))

# =====================================================================
# 一、加载产品、类别与供应商节点
# =====================================================================
HW07.append(("md", """## 一、加载产品、类别与供应商节点"""))

HW07.append(("code", '''# 重置图数据库并创建节点索引
# 本实验使用专用容器，先清空图数据库，保证 Notebook 重复运行时结果一致
_, counters = run_write("MATCH (n) DETACH DELETE n")
print(f"已清空原有节点 {counters.nodes_deleted} 个、关系 {counters.relationships_deleted} 条")

for stmt in [
    "CREATE INDEX product_id_idx IF NOT EXISTS FOR (p:Product) ON (p.productID)",
    "CREATE INDEX category_id_idx IF NOT EXISTS FOR (c:Category) ON (c.categoryID)",
    "CREATE INDEX supplier_id_idx IF NOT EXISTS FOR (s:Supplier) ON (s.supplierID)",
]:
    run_write(stmt)

index_names = [
    row["name"] for row in run_query(
        "SHOW INDEXES YIELD name, labelsOrTypes, properties, type "
        "WHERE type = 'RANGE' RETURN name, labelsOrTypes, properties ORDER BY name"
    )
]
print("当前 RANGE 索引：", index_names)
assert {"product_id_idx", "category_id_idx", "supplier_id_idx"} <= set(index_names)'''))

HW07.append(("code", '''# 加载 Product / Category / Supplier 节点
#   - 用 LOAD CSV WITH HEADERS 读取 products.csv、categories.csv、suppliers.csv
#   - 用 toInteger / toFloat / 布尔表达式把 unitPrice、unitsInStock、unitsOnOrder、
#     reorderLevel、discontinued 转成正确的数据类型
#   - CSV 中表示缺失值的字符串 "NULL" 统一转换为 Cypher 的 null
#   - categories.csv 的 picture 列是位图的十六进制串，与图查询无关，不写入节点属性
LOAD_PRODUCTS = """
LOAD CSV WITH HEADERS FROM 'file:///products.csv' AS row
MERGE (p:Product {productID: toInteger(row.productID)})
SET p.productName = row.productName,
    p.quantityPerUnit = row.quantityPerUnit,
    p.unitPrice = toFloat(row.unitPrice),
    p.unitsInStock = toInteger(row.unitsInStock),
    p.unitsOnOrder = toInteger(row.unitsOnOrder),
    p.reorderLevel = toInteger(row.reorderLevel),
    p.discontinued = (row.discontinued = '1')
RETURN count(p) AS loaded
"""

LOAD_CATEGORIES = """
LOAD CSV WITH HEADERS FROM 'file:///categories.csv' AS row
MERGE (c:Category {categoryID: toInteger(row.categoryID)})
SET c.categoryName = row.categoryName,
    c.description = row.description
RETURN count(c) AS loaded
"""

LOAD_SUPPLIERS = """
LOAD CSV WITH HEADERS FROM 'file:///suppliers.csv' AS row
MERGE (s:Supplier {supplierID: toInteger(row.supplierID)})
SET s.companyName = row.companyName,
    s.contactName = row.contactName,
    s.contactTitle = row.contactTitle,
    s.address = row.address,
    s.city = row.city,
    s.region = CASE WHEN row.region IS NULL OR row.region = 'NULL' THEN null ELSE row.region END,
    s.postalCode = CASE WHEN row.postalCode IS NULL OR row.postalCode = 'NULL' THEN null ELSE row.postalCode END,
    s.country = row.country,
    s.phone = row.phone,
    s.fax = CASE WHEN row.fax IS NULL OR row.fax = 'NULL' THEN null ELSE row.fax END,
    s.homePage = CASE WHEN row.homePage IS NULL OR row.homePage = 'NULL' THEN null ELSE row.homePage END
RETURN count(s) AS loaded
"""

for name, cypher in [
    ("products.csv -> Product", LOAD_PRODUCTS),
    ("categories.csv -> Category", LOAD_CATEGORIES),
    ("suppliers.csv -> Supplier", LOAD_SUPPLIERS),
]:
    rows, counters = run_write(cypher)
    print(f"{name}: {rows[0]['loaded']} 个节点，新建 {counters.nodes_created} 个，"
          f"设置属性 {counters.properties_set} 个")

# 核对节点数量
node_counts = run_query(
    "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS count ORDER BY label"
)
print_table(node_counts, ["label", "count"])
assert {r["label"]: r["count"] for r in node_counts} == {
    "Category": 8, "Product": 77, "Supplier": 29
}

# 核对属性数据类型：valueType 返回形如 "INTEGER NOT NULL" 的类型描述
type_check = run_query("""
MATCH (p:Product {productID: 1})
RETURN valueType(p.productID)   AS productID,
       valueType(p.unitPrice)   AS unitPrice,
       valueType(p.unitsInStock) AS unitsInStock,
       valueType(p.discontinued) AS discontinued
""")
print("Product 属性类型：", type_check[0])
assert type_check[0]["productID"].startswith("INTEGER")
assert type_check[0]["unitPrice"].startswith("FLOAT")
assert type_check[0]["unitsInStock"].startswith("INTEGER")
assert type_check[0]["discontinued"].startswith("BOOLEAN")

# 展示一条产品、类别与供应商记录（null 字段确实为空）
print(run_query("MATCH (p:Product {productID: 1}) RETURN p"))
print(run_query("MATCH (c:Category {categoryID: 7}) RETURN c"))
print(run_query("MATCH (s:Supplier {supplierID: 1}) RETURN s"))
print("PASS：Product(77)、Category(8)、Supplier(29) 加载完成，字段类型正确")'''))

# =====================================================================
# 二、将外键转换为图中的关系
# =====================================================================
HW07.append(("md", """## 二、将外键转换为图中的关系"""))

HW07.append(("code", '''# 用 products.csv 中的 categoryID / supplierID 建立 PART_OF 与 SUPPLIES 关系
#   - Product -[:PART_OF]-> Category（每个产品属于一个类别，共 77 条）
#   - Supplier -[:SUPPLIES]-> Product（每个供应商供应若干产品，共 77 条）
#   - 用 MERGE 保证重复执行不会产生重复关系
REL_PART_OF = """
LOAD CSV WITH HEADERS FROM 'file:///products.csv' AS row
MATCH (p:Product {productID: toInteger(row.productID)})
MATCH (c:Category {categoryID: toInteger(row.categoryID)})
MERGE (p)-[:PART_OF]->(c)
RETURN count(*) AS linked
"""

REL_SUPPLIES = """
LOAD CSV WITH HEADERS FROM 'file:///products.csv' AS row
MATCH (s:Supplier {supplierID: toInteger(row.supplierID)})
MATCH (p:Product {productID: toInteger(row.productID)})
MERGE (s)-[:SUPPLIES]->(p)
RETURN count(*) AS linked
"""

for name, cypher in [("Product -[:PART_OF]-> Category", REL_PART_OF),
                     ("Supplier -[:SUPPLIES]-> Product", REL_SUPPLIES)]:
    rows, counters = run_write(cypher)
    print(f"{name}: 处理 {rows[0]['linked']} 行，新建关系 {counters.relationships_created} 条")

rel_counts = run_query(
    "MATCH ()-[r]->() RETURN type(r) AS type, count(r) AS count ORDER BY type"
)
print_table(rel_counts, ["type", "count"])
assert {r["type"]: r["count"] for r in rel_counts} == {"PART_OF": 77, "SUPPLIES": 77}

# 测试用例：任取一条完整路径，验证外键已转为图关系
sample = run_query("""
MATCH (s:Supplier)-[:SUPPLIES]->(p:Product)-[:PART_OF]->(c:Category)
RETURN s.companyName AS supplier, p.productName AS product, c.categoryName AS category
ORDER BY supplier, product
LIMIT 3
""")
print_table(sample, ["supplier", "product", "category"])
print("PASS：PART_OF 与 SUPPLIES 各 77 条，产品-类别-供应商路径可正常遍历")'''))

# =====================================================================
# 三、加载客户与订单数据
# =====================================================================
HW07.append(("md", """## 三、加载客户与订单数据"""))

HW07.append(("code", '''# 为客户与订单主键建索引
#   - 加载 customers.csv 生成 Customer 节点（91 个），为 Customer.customerID 建索引
#   - 加载 orders.csv 生成 Order 节点（830 个），为 Order.orderID 建索引；
#     orderDate / requiredDate / shippedDate 转 datetime，freight 转浮点数，
#     缺失的 shippedDate、shipRegion 等字段存为 null
#   - 依据 orders.csv 的 customerID 建立 Customer -[:PURCHASED]-> Order 关系（830 条）
for stmt in [
    "CREATE INDEX customer_id_idx IF NOT EXISTS FOR (c:Customer) ON (c.customerID)",
    "CREATE INDEX order_id_idx IF NOT EXISTS FOR (o:Order) ON (o.orderID)",
]:
    run_write(stmt)

LOAD_CUSTOMERS = """
LOAD CSV WITH HEADERS FROM 'file:///customers.csv' AS row
MERGE (c:Customer {customerID: row.customerID})
SET c.companyName = row.companyName,
    c.contactName = row.contactName,
    c.contactTitle = row.contactTitle,
    c.address = row.address,
    c.city = row.city,
    c.region = CASE WHEN row.region IS NULL OR row.region = 'NULL' THEN null ELSE row.region END,
    c.postalCode = CASE WHEN row.postalCode IS NULL OR row.postalCode = 'NULL' THEN null ELSE row.postalCode END,
    c.country = row.country,
    c.phone = row.phone,
    c.fax = CASE WHEN row.fax IS NULL OR row.fax = 'NULL' THEN null ELSE row.fax END
RETURN count(c) AS loaded
"""

LOAD_ORDERS = """
LOAD CSV WITH HEADERS FROM 'file:///orders.csv' AS row
MERGE (o:Order {orderID: toInteger(row.orderID)})
SET o.employeeID = toInteger(row.employeeID),
    o.orderDate = datetime(replace(row.orderDate, ' ', 'T')),
    o.requiredDate = datetime(replace(row.requiredDate, ' ', 'T')),
    o.shippedDate = CASE WHEN row.shippedDate IS NULL OR row.shippedDate = 'NULL' THEN null
                         ELSE datetime(replace(row.shippedDate, ' ', 'T')) END,
    o.shipVia = toInteger(row.shipVia),
    o.freight = toFloat(row.freight),
    o.shipName = row.shipName,
    o.shipAddress = row.shipAddress,
    o.shipCity = row.shipCity,
    o.shipRegion = CASE WHEN row.shipRegion IS NULL OR row.shipRegion = 'NULL' THEN null ELSE row.shipRegion END,
    o.shipPostalCode = CASE WHEN row.shipPostalCode IS NULL OR row.shipPostalCode = 'NULL' THEN null ELSE row.shipPostalCode END,
    o.shipCountry = row.shipCountry
RETURN count(o) AS loaded
"""

REL_PURCHASED = """
LOAD CSV WITH HEADERS FROM 'file:///orders.csv' AS row
MATCH (c:Customer {customerID: row.customerID})
MATCH (o:Order {orderID: toInteger(row.orderID)})
MERGE (c)-[:PURCHASED]->(o)
RETURN count(*) AS linked
"""

for name, cypher in [
    ("customers.csv -> Customer", LOAD_CUSTOMERS),
    ("orders.csv -> Order", LOAD_ORDERS),
    ("Customer -[:PURCHASED]-> Order", REL_PURCHASED),
]:
    rows, counters = run_write(cypher)
    print(f"{name}: 处理 {rows[0]['loaded'] if 'loaded' in rows[0] else rows[0]['linked']} 行，"
          f"新建节点 {counters.nodes_created} 个、关系 {counters.relationships_created} 条，"
          f"设置属性 {counters.properties_set} 个")

# 核对数量与数据类型
counts = run_query("""
MATCH (c:Customer) WITH count(c) AS customers
MATCH (o:Order) WITH customers, count(o) AS orders
MATCH (:Customer)-[r:PURCHASED]->(:Order) WITH customers, orders, count(r) AS purchased
RETURN customers, orders, purchased
""")[0]
print("Customer / Order / PURCHASED：", counts)
assert counts == {"customers": 91, "orders": 830, "purchased": 830}

order_type = run_query("""
MATCH (o:Order {orderID: 10248})
RETURN valueType(o.orderDate) AS orderDate, valueType(o.freight) AS freight,
       o.orderDate AS sampleDate
""")[0]
print("Order 属性类型：", order_type)
assert order_type["orderDate"].startswith("ZONED DATETIME")
assert order_type["freight"].startswith("FLOAT")

# 未发货订单的 shippedDate 应为 null，而不是字符串 "NULL"
missing_shipped = run_query(
    "MATCH (o:Order) WHERE o.shippedDate IS NULL RETURN count(o) AS count"
)[0]["count"]
print("shippedDate 为 null 的订单数：", missing_shipped)
assert missing_shipped == 21

sample = run_query("""
MATCH (c:Customer)-[:PURCHASED]->(o:Order)
RETURN c.companyName AS customer, o.orderID AS orderID, o.orderDate AS orderDate
ORDER BY o.orderID LIMIT 3
""")
print_table(sample, ["customer", "orderID", "orderDate"])
print("PASS：Customer(91)、Order(830)、PURCHASED(830) 加载完成")'''))

# =====================================================================
# 四、将订单明细建模为订单与产品之间的关系
# =====================================================================
HW07.append(("md", """## 四、将订单明细建模为订单与产品之间的关系"""))

HW07.append(("code", '''# 把 order-details.csv（订单与产品的多对多连接表）加载为
#   Order -[r:ORDERS {quantity, unitPrice, discount}]-> Product
#   - r.quantity 整数（购买数量），r.unitPrice 浮点数（成交单价），r.discount 浮点数（折扣）
#   - 数据中 (orderID, productID) 没有重复组合，MERGE 不会丢失明细行
REL_ORDERS = """
LOAD CSV WITH HEADERS FROM 'file:///order-details.csv' AS row
MATCH (o:Order {orderID: toInteger(row.orderID)})
MATCH (p:Product {productID: toInteger(row.productID)})
MERGE (o)-[r:ORDERS]->(p)
SET r.quantity = toInteger(row.quantity),
    r.unitPrice = toFloat(row.unitPrice),
    r.discount = toFloat(row.discount)
RETURN count(r) AS linked
"""

rows, counters = run_write(REL_ORDERS)
print(f"order-details.csv -> ORDERS 关系: 处理 {rows[0]['linked']} 行，"
      f"新建关系 {counters.relationships_created} 条，设置属性 {counters.properties_set} 个")

# 核对关系数量、属性类型与总销售数量
stats = run_query("""
MATCH (:Order)-[r:ORDERS]->(:Product)
RETURN count(r) AS orders_rel,
       sum(r.quantity) AS total_quantity,
       valueType(head(collect(r)).quantity) AS quantity_type,
       valueType(head(collect(r)).unitPrice) AS price_type
""")[0]
print("ORDERS 统计：", stats)
assert stats["orders_rel"] == 2155
assert stats["total_quantity"] == 51317
assert stats["quantity_type"].startswith("INTEGER")
assert stats["price_type"].startswith("FLOAT")

# 测试用例：每个 (订单, 产品) 组合只有一条 ORDERS 关系，且每个订单都有明细
duplicate_pairs = run_query("""
MATCH (o:Order)-[r:ORDERS]->(p:Product)
WITH o, p, count(r) AS cnt
WHERE cnt > 1
RETURN count(*) AS duplicates
""")[0]["duplicates"]
empty_orders = run_query(
    "MATCH (o:Order) WHERE NOT (o)-[:ORDERS]->() RETURN count(o) AS count"
)[0]["count"]
print("重复的 (订单, 产品) 组合数：", duplicate_pairs)
print("没有订单明细的订单数：", empty_orders)
assert duplicate_pairs == 0 and empty_orders == 0

sample = run_query("""
MATCH (o:Order)-[r:ORDERS]->(p:Product)
RETURN o.orderID AS orderID, p.productName AS product,
       r.quantity AS quantity, r.unitPrice AS unitPrice, r.discount AS discount
ORDER BY o.orderID, p.productName LIMIT 5
""")
print_table(sample, ["orderID", "product", "quantity", "unitPrice", "discount"])
print("PASS：ORDERS 关系 2155 条，quantity/unitPrice/discount 属性正确")'''))

# =====================================================================
# 五、图查询题目
# =====================================================================
# --- 查询 1 ---
HW07.append(("md", """## 查询 1：每个供应商提供的产品类别（去重）"""))

HW07.append(("code", '''# 查询 1：每个供应商提供的产品类别（去重）
# 思路：从 Supplier 沿 SUPPLIES 到 Product，再沿 PART_OF 到 Category；
# 先 WITH DISTINCT s, categoryName 去重并排序，再用 collect() 聚合成每个供应商的类别列表
Q1 = """
MATCH (s:Supplier)-[:SUPPLIES]->(:Product)-[:PART_OF]->(c:Category)
WITH DISTINCT s, c.categoryName AS category
ORDER BY category
RETURN s.companyName AS supplier, collect(category) AS categories
ORDER BY supplier
"""
rows1 = run_query(Q1)
for row in rows1:
    row["categories"] = "、".join(row["categories"])
print_table(rows1, ["supplier", "categories"])
assert len(rows1) == 29
assert all(len(set(r["categories"].split("、"))) == len(r["categories"].split("、")) for r in rows1)
print("PASS：29 个供应商的类别列表均无重复")'''))

# --- 查询 2 ---
HW07.append(("md", """## 查询 2：查询所有提供“Produce”类别产品的供应商名称"""))

HW07.append(("code", '''# 查询 2：所有提供 Produce 类别产品的供应商名称
# 思路：在 Category 节点上按 categoryName = 'Produce' 过滤，反向沿 PART_OF -> SUPPLIES
# 找到供应商，用 DISTINCT 去重（一个供应商可能供应多个 Produce 产品）
Q2 = """
MATCH (s:Supplier)-[:SUPPLIES]->(:Product)-[:PART_OF]->(:Category {categoryName: 'Produce'})
RETURN DISTINCT s.companyName AS supplier
ORDER BY supplier
"""
rows2 = run_query(Q2)
print_table(rows2, ["supplier"])
assert len(rows2) == 5
print("PASS：提供 Produce 类产品的供应商共 5 家")'''))

# --- 查询 3 ---
HW07.append(("md", """## 查询 3：查询购买过“Produce”类别产品的所有客户及其总购买量"""))

HW07.append(("code", '''# 查询 3：购买过 Produce 类别产品的客户及其总购买量
# 思路：沿 Customer -[:PURCHASED]-> Order -[r:ORDERS]-> Product -[:PART_OF]-> Category
# 匹配 Produce 类别的产品，按客户分组对 r.quantity 求和得到总购买量（数量），
# 按总购买量降序排列；同一客户可能有多张订单，sum() 会一并汇总
Q3 = """
MATCH (c:Customer)-[:PURCHASED]->(:Order)-[r:ORDERS]->(:Product)-[:PART_OF]->(:Category {categoryName: 'Produce'})
RETURN c.companyName AS customer, sum(r.quantity) AS total_quantity
ORDER BY total_quantity DESC, customer
"""
rows3 = run_query(Q3)
print_table(rows3, ["customer", "total_quantity"])
assert len(rows3) == 63
totals3 = [r["total_quantity"] for r in rows3]
assert totals3 == sorted(totals3, reverse=True)
print(f"PASS：共 {len(rows3)} 位客户购买过 Produce 类产品，"
      f"最高为 {rows3[0]['customer']}（{rows3[0]['total_quantity']} 件）")'''))

# --- 查询 4 ---
HW07.append(("md", """## 查询 4：列出销售数量最多的前 5 个产品及其销售总量"""))

HW07.append(("code", '''# 查询 4：销售数量最多的前 5 个产品及其销售总量
# 思路：对每条 ORDERS 关系按指向的产品分组，累加 r.quantity，
# 按销售总量降序取前 5 条（总量相同时按产品名称排序，保证结果稳定）
Q4 = """
MATCH (:Order)-[r:ORDERS]->(p:Product)
RETURN p.productName AS product, sum(r.quantity) AS total_quantity
ORDER BY total_quantity DESC, product
LIMIT 5
"""
rows4 = run_query(Q4)
print_table(rows4, ["product", "total_quantity"])
assert len(rows4) == 5
totals4 = [r["total_quantity"] for r in rows4]
assert totals4 == sorted(totals4, reverse=True)
print(f"PASS：销量最高的产品是 {rows4[0]['product']}（{rows4[0]['total_quantity']} 件）")'''))

# --- 查询 5 ---
HW07.append(("md", """## 查询 5：列出每位客户购买过的不同产品类别数量（降序排序）"""))

HW07.append(("code", '''# 查询 5：每位客户购买过的不同产品类别数量（降序排序）
# 思路：沿 Customer -[:PURCHASED]-> Order -[:ORDERS]-> Product -[:PART_OF]-> Category
# 遍历，按客户分组，用 count(DISTINCT cat.categoryName) 统计购买过的不同类别数，
# 按类别数降序、客户名称升序排列
# 说明：91 位客户中有 89 位至少有一张订单；FISSA Fabrica Inter. Salchichas S.A. 与
# Paris spécialités 没有任何订单，不会出现在结果中（购买类别数为 0）。若希望列出这两位，
# 可把 MATCH 换成 OPTIONAL MATCH 并对计数使用 coalesce(..., 0)，结果共 91 行
Q5 = """
MATCH (c:Customer)-[:PURCHASED]->(:Order)-[:ORDERS]->(:Product)-[:PART_OF]->(cat:Category)
RETURN c.companyName AS customer, count(DISTINCT cat.categoryName) AS category_count
ORDER BY category_count DESC, customer
"""
rows5 = run_query(Q5)
print_table(rows5, ["customer", "category_count"])
assert len(rows5) == 89
counts5 = [r["category_count"] for r in rows5]
assert counts5 == sorted(counts5, reverse=True)
assert max(counts5) == 8
print(f"PASS：{len(rows5)} 位有订单的客户，购买类别数最多为 {max(counts5)} 类")'''))

# =====================================================================
# 六、图数据总览与核对
# =====================================================================
HW07.append(("md", """## 图数据总览与核对"""))

HW07.append(("code", '''# 图数据总览：节点、关系与索引
# 预期：节点 Product 77、Category 8、Supplier 29、Customer 91、Order 830；
# 关系 PART_OF 77、SUPPLIES 77、PURCHASED 830、ORDERS 2155；
# 索引 Product.productID、Category.categoryID、Supplier.supplierID、
#      Customer.customerID、Order.orderID 五个 RANGE 索引全部存在
node_counts = run_query("""
MATCH (n)
RETURN labels(n)[0] AS label, count(*) AS count
ORDER BY label
""")
rel_counts = run_query("""
MATCH ()-[r]->()
RETURN type(r) AS type, count(r) AS count
ORDER BY type
""")
indexes = run_query("""
SHOW INDEXES YIELD name, labelsOrTypes, properties, type
WHERE type = 'RANGE'
RETURN name, labelsOrTypes, properties
ORDER BY name
""")

print("节点统计：")
print_table(node_counts, ["label", "count"])
print()
print("关系统计：")
print_table(rel_counts, ["type", "count"])
print()
print("索引：")
for idx in indexes:
    print(f"  {idx['name']}: {idx['labelsOrTypes'][0]}.{idx['properties'][0]}")

assert {r["label"]: r["count"] for r in node_counts} == {
    "Category": 8, "Customer": 91, "Order": 830, "Product": 77, "Supplier": 29
}
assert {r["type"]: r["count"] for r in rel_counts} == {
    "ORDERS": 2155, "PURCHASED": 830, "PART_OF": 77, "SUPPLIES": 77
}
index_pairs = {(idx["labelsOrTypes"][0], idx["properties"][0]) for idx in indexes}
assert index_pairs == {
    ("Product", "productID"), ("Category", "categoryID"), ("Supplier", "supplierID"),
    ("Customer", "customerID"), ("Order", "orderID"),
}
print("ALL CHECKS PASSED：HW07 图数据模型、索引与 5 道查询全部通过")'''))

# =====================================================================
# 写出 Notebook
# =====================================================================
if __name__ == "__main__":
    out_path = os.path.join(HW07_DIR, f"{STUDENT_ID}_{NAME}_hw07.ipynb")
    write_nb(out_path, HW07)
