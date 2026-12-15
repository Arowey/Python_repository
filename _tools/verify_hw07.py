# -*- coding: utf-8 -*-
"""Independent verification for HW07 (Neo4j Northwind graph assignment).

Run with the exp03 interpreter (needs the neo4j driver):
    _tools/conda_envs/exp03/python.exe _tools/verify_hw07.py

Checks:
1. Notebook structure: execution_count 1..N, no error outputs, required Cypher keywords.
2. Graph contents in Neo4j compared against the raw CSV files (node/relationship counts,
   properties, types, indexes, relationship properties).
3. The five Cypher query results compared with independent pure-Python calculations
   from the CSV files (not reusing the notebook code).
"""
import csv
import json
import os
import re
import sys
from collections import defaultdict

from neo4j import GraphDatabase

ROOT = r"C:\Users\guoqi\Desktop\南华大学\python数据分析"
HW07 = os.path.join(ROOT, "HW07")
DATA = os.path.join(HW07, "data")
NOTEBOOK = os.path.join(HW07, "20244080305_郭乾威_hw07.ipynb")
URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
AUTH = (os.environ.get("NEO4J_USER", "neo4j"),
        os.environ.get("NEO4J_PASSWORD", "hw07password"))

checks = []


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    checks.append(message)
    print("PASS:", message)


def load_csv(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def clean(value):
    """CSV 中表示缺失值的字符串 'NULL' 视为空。"""
    return None if value in (None, "", "NULL") else value


# ---------------------------------------------------------------- 1. Notebook
def verify_notebook():
    with open(NOTEBOOK, encoding="utf-8") as fh:
        nb = json.load(fh)
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    exec_counts = [c["execution_count"] for c in code_cells]
    check(exec_counts == list(range(1, len(code_cells) + 1)),
          f"execution_count 从 1 连续递增到 {len(code_cells)}")
    errors = [o for c in code_cells for o in c.get("outputs", [])
              if o.get("output_type") == "error"]
    check(not errors, "Notebook 无 error 输出")

    all_text = "\n".join(
        "".join(c["source"]) if isinstance(c["source"], list) else c["source"]
        for c in code_cells
    )
    for keyword in ["LOAD CSV", "CREATE INDEX", "PART_OF", "SUPPLIES", "PURCHASED",
                    "ORDERS", "toInteger", "toFloat", "MERGE"]:
        check(keyword in all_text, f"代码单元包含关键写法：{keyword}")
    check(all_text.count("CREATE INDEX") >= 5, "至少创建 5 个索引")
    check(all_text.count("LOAD CSV") >= 6, "至少 6 条 LOAD CSV 语句")

    stream_text = "\n".join(
        "".join(o.get("text", [])) for c in code_cells for o in c.get("outputs", [])
        if o.get("output_type") == "stream"
    )
    check("ALL CHECKS PASSED" in stream_text, "Notebook 末尾输出 ALL CHECKS PASSED")
    check("PASS：" in stream_text, "Notebook 各步骤包含测试断言 PASS 输出")
    print(f"  Notebook: {len(nb['cells'])} 个单元格，其中 {len(code_cells)} 个代码单元")


# ---------------------------------------------------------------- 2. Graph vs CSV
def verify_graph(session):
    products = load_csv("products.csv")
    categories = load_csv("categories.csv")
    suppliers = load_csv("suppliers.csv")
    customers = load_csv("customers.csv")
    orders = load_csv("orders.csv")
    details = load_csv("order-details.csv")

    # 节点数量
    node_counts = {r["label"]: r["count"] for r in session.run(
        "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS count"
    )}
    check(node_counts == {
        "Product": len(products), "Category": len(categories),
        "Supplier": len(suppliers), "Customer": len(customers), "Order": len(orders),
    }, f"节点数量与 CSV 行数一致：{node_counts}")

    rel_counts = {r["type"]: r["count"] for r in session.run(
        "MATCH ()-[r]->() RETURN type(r) AS type, count(r) AS count"
    )}
    check(rel_counts == {
        "PART_OF": len(products), "SUPPLIES": len(products),
        "PURCHASED": len(orders), "ORDERS": len(details),
    }, f"关系数量与 CSV 行数一致：{rel_counts}")

    # 索引
    indexes = {(r["labelsOrTypes"][0], r["properties"][0]) for r in session.run(
        "SHOW INDEXES YIELD labelsOrTypes, properties, type "
        "WHERE type = 'RANGE' RETURN labelsOrTypes, properties"
    )}
    expected_indexes = {("Product", "productID"), ("Category", "categoryID"),
                        ("Supplier", "supplierID"), ("Customer", "customerID"),
                        ("Order", "orderID")}
    check(expected_indexes <= indexes,
          "5 个主键索引全部存在：" + ", ".join(f"{a}.{b}" for a, b in sorted(expected_indexes)))

    # 产品属性与类型
    rows = {r["pid"]: r["p"] for r in session.run("MATCH (p:Product) RETURN p.productID AS pid, p")}
    check(len(rows) == len(products), "Product 节点数与 products.csv 一致")
    for row in products:
        pid = int(row["productID"])
        node = rows[pid]
        assert node["productName"] == row["productName"], pid
        assert abs(node["unitPrice"] - float(row["unitPrice"])) < 1e-9, pid
        assert node["unitsInStock"] == int(row["unitsInStock"]), pid
        assert node["unitsOnOrder"] == int(row["unitsOnOrder"]), pid
        assert node["reorderLevel"] == int(row["reorderLevel"]), pid
        assert node["discontinued"] is (row["discontinued"] == "1"), pid
        assert node["quantityPerUnit"] == row["quantityPerUnit"], pid
    check(True, "77 个 Product 的全部字段值与类型与 products.csv 一致（价格 float、库存 int、停售 bool）")

    type_row = session.run("""
        MATCH (p:Product {productID: 1})
        RETURN valueType(p.productID) AS id, valueType(p.unitPrice) AS price,
               valueType(p.unitsInStock) AS stock, valueType(p.discontinued) AS disc
    """).single()
    check(type_row["id"].startswith("INTEGER") and type_row["price"].startswith("FLOAT")
          and type_row["stock"].startswith("INTEGER") and type_row["disc"].startswith("BOOLEAN"),
          f"Product 属性类型正确：{dict(type_row)}")

    # 类别与供应商字段（缺失值必须为 null）
    cat_rows = {r["cid"]: r["c"] for r in session.run("MATCH (c:Category) RETURN c.categoryID AS cid, c")}
    for row in categories:
        cid = int(row["categoryID"])
        assert cat_rows[cid]["categoryName"] == row["categoryName"]
        assert cat_rows[cid]["description"] == row["description"]
    check(True, "8 个 Category 的名称与描述与 categories.csv 一致")

    sup_rows = {r["sid"]: r["s"] for r in session.run("MATCH (s:Supplier) RETURN s.supplierID AS sid, s")}
    for row in suppliers:
        sid = int(row["supplierID"])
        node = sup_rows[sid]
        assert node["companyName"] == row["companyName"]
        assert node["city"] == row["city"]
        for field in ["region", "postalCode", "fax", "homePage"]:
            assert node.get(field) == clean(row[field]), (sid, field)
    check(True, "29 个 Supplier 字段与 suppliers.csv 一致，CSV 中的 NULL 已转为 Cypher null")

    # 产品关系：每个产品一条 PART_OF、一条入边 SUPPLIES，端点与 CSV 外键一致
    product_links = {r["pid"]: (r["cid"], r["sid"]) for r in session.run("""
        MATCH (s:Supplier)-[:SUPPLIES]->(p:Product)-[:PART_OF]->(c:Category)
        RETURN p.productID AS pid, c.categoryID AS cid, s.supplierID AS sid
    """)}
    check(len(product_links) == len(products), "每个产品恰好有一条 PART_OF 与一条 SUPPLIES 关系")
    for row in products:
        pid = int(row["productID"])
        assert product_links[pid] == (int(row["categoryID"]), int(row["supplierID"])), pid
    check(True, "PART_OF / SUPPLIES 关系端点与 products.csv 的 categoryID、supplierID 外键一致")

    # 客户属性
    cust_rows = {r["cid"]: r["c"] for r in session.run("MATCH (c:Customer) RETURN c.customerID AS cid, c")}
    for row in customers:
        node = cust_rows[row["customerID"]]
        for field in ["companyName", "contactName", "contactTitle", "address", "city",
                      "country", "phone"]:
            assert node[field] == row[field], (row["customerID"], field)
        for field in ["region", "postalCode", "fax"]:
            assert node.get(field) == clean(row[field]), (row["customerID"], field)
    check(True, "91 个 Customer 字段与 customers.csv 一致，缺失字段为 null")

    # 订单属性与 PURCHASED 关系
    order_rows = {r["oid"]: r["o"] for r in session.run("MATCH (o:Order) RETURN o.orderID AS oid, o")}
    check(len(order_rows) == len(orders), "Order 节点数与 orders.csv 一致")
    for row in orders:
        oid = int(row["orderID"])
        node = order_rows[oid]
        assert node["employeeID"] == int(row["employeeID"]), oid
        assert node["shipVia"] == int(row["shipVia"]), oid
        assert abs(node["freight"] - float(row["freight"])) < 1e-9, oid
        assert node["orderDate"].to_native().strftime("%Y-%m-%d %H:%M:%S") == \
            row["orderDate"].split(".")[0], (oid, node["orderDate"])
        assert node["requiredDate"].to_native().strftime("%Y-%m-%d %H:%M:%S") == \
            row["requiredDate"].split(".")[0], (oid, node["requiredDate"])
        assert node["shipName"] == row["shipName"] and node["shipCity"] == row["shipCity"]
        assert node.get("shipRegion") == clean(row["shipRegion"]), oid
        assert node.get("shipPostalCode") == clean(row["shipPostalCode"]), oid
        if clean(row["shippedDate"]) is None:
            assert node.get("shippedDate") is None, oid
        else:
            assert node["shippedDate"].to_native().strftime("%Y-%m-%d %H:%M:%S") == \
                row["shippedDate"].split(".")[0], (oid, node["shippedDate"])
    check(True, "830 个 Order 字段、日期时间类型与 orders.csv 一致，21 个未发货订单 shippedDate 为 null")

    purchased = {r["oid"]: r["cid"] for r in session.run("""
        MATCH (c:Customer)-[:PURCHASED]->(o:Order)
        RETURN o.orderID AS oid, c.customerID AS cid
    """)}
    check(len(purchased) == len(orders) and all(
        purchased[int(row["orderID"])] == row["customerID"] for row in orders
    ), "PURCHASED 关系与 orders.csv 的 customerID 外键逐条一致")

    # ORDERS 关系属性
    rel_rows = {}
    for r in session.run("""
        MATCH (o:Order)-[r:ORDERS]->(p:Product)
        RETURN o.orderID AS oid, p.productID AS pid, r.quantity AS q,
               r.unitPrice AS price, r.discount AS discount
    """):
        key = (r["oid"], r["pid"])
        assert key not in rel_rows, f"重复的 ORDERS 关系：{key}"
        rel_rows[key] = (r["q"], r["price"], r["discount"])
    check(len(rel_rows) == len(details), "ORDERS 关系数量为 2155 且无重复 (orderID, productID)")
    for row in details:
        key = (int(row["orderID"]), int(row["productID"]))
        q, price, discount = rel_rows[key]
        assert q == int(row["quantity"])
        assert abs(price - float(row["unitPrice"])) < 1e-9
        assert abs(discount - float(row["discount"])) < 1e-9
    check(True, "每条 ORDERS 关系的 quantity / unitPrice / discount 与 order-details.csv 一致")
    check(sum(v[0] for v in rel_rows.values()) == 51317, "ORDERS 关系 quantity 总和为 51317")


# ---------------------------------------------------------------- 3. Queries vs Python
def expected_results():
    products = load_csv("products.csv")
    categories = load_csv("categories.csv")
    suppliers = load_csv("suppliers.csv")
    customers = load_csv("customers.csv")
    orders = load_csv("orders.csv")
    details = load_csv("order-details.csv")

    cat_name = {int(r["categoryID"]): r["categoryName"] for r in categories}
    sup_name = {int(r["supplierID"]): r["companyName"] for r in suppliers}
    cust_name = {r["customerID"]: r["companyName"] for r in customers}
    prod_sup = {int(r["productID"]): int(r["supplierID"]) for r in products}
    prod_cat = {int(r["productID"]): cat_name[int(r["categoryID"])] for r in products}
    order_cust = {int(r["orderID"]): r["customerID"] for r in orders}

    # Q1 每个供应商提供的产品类别（去重）
    q1 = defaultdict(set)
    for pid, sid in prod_sup.items():
        q1[sup_name[sid]].add(prod_cat[pid])
    q1 = {k: sorted(v) for k, v in q1.items()}

    # Q2 提供 Produce 类别产品的供应商名称
    q2 = sorted({sup_name[prod_sup[pid]] for pid, c in prod_cat.items() if c == "Produce"})

    # Q3 购买过 Produce 类别产品的客户及总购买量
    q3 = defaultdict(int)
    for row in details:
        pid = int(row["productID"])
        if prod_cat[pid] == "Produce":
            q3[cust_name[order_cust[int(row["orderID"])]]] += int(row["quantity"])
    q3 = dict(q3)

    # Q4 销售数量最多的前 5 个产品
    prod_qty = defaultdict(int)
    for row in details:
        prod_qty[int(row["productID"])] += int(row["quantity"])
    product_name = {int(r["productID"]): r["productName"] for r in products}
    q4 = sorted(((product_name[pid], qty) for pid, qty in prod_qty.items()),
                key=lambda item: (-item[1], item[0]))[:5]

    # Q5 每位有订单客户购买过的不同产品类别数量
    buyers = {order_cust[int(r["orderID"])] for r in details}
    q5 = defaultdict(set)
    for row in details:
        cid = order_cust[int(row["orderID"])]
        q5[cid].add(prod_cat[int(row["productID"])])
    q5 = {cust_name[cid]: len(q5[cid]) for cid in buyers}

    return q1, q2, q3, q4, q5


def verify_queries(session):
    q1, q2, q3, q4, q5 = expected_results()

    # 读取 Notebook 中保存的 Cypher 查询语句，重新在 Neo4j 上执行
    with open(NOTEBOOK, encoding="utf-8") as fh:
        nb = json.load(fh)
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    ns = {}
    # 只提取 Q1..Q5 字符串常量，不执行 Notebook 里的连接代码
    for cell in code_cells:
        src = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        if "Q1 =" in src or "Q2 =" in src or "Q3 =" in src or "Q4 =" in src or "Q5 =" in src:
            # 截取 Qx = """ ... """ 块
            for var, body in re.findall(r'(Q[1-5])\s*=\s*"""(.*?)"""', src, re.S):
                ns[var] = body
    check(set(ns) == {"Q1", "Q2", "Q3", "Q4", "Q5"},
          "从 Notebook 中提取到 Q1~Q5 五条 Cypher 查询")

    # Q1
    rows1 = session.run(ns["Q1"]).data()
    got1 = {r["supplier"]: sorted(r["categories"]) for r in rows1}
    check(len(rows1) == len(got1) == 29 and got1 == q1,
          "查询 1：29 个供应商的类别集合与 Python 独立计算完全一致（类别已去重）")

    # Q2
    rows2 = [r["supplier"] for r in session.run(ns["Q2"]).data()]
    check(len(rows2) == len(set(rows2)) and sorted(rows2) == q2,
          f"查询 2：提供 Produce 类产品的供应商 {q2} 与 Python 计算一致")

    # Q3
    rows3 = session.run(ns["Q3"]).data()
    got3 = {r["customer"]: r["total_quantity"] for r in rows3}
    totals3 = [r["total_quantity"] for r in rows3]
    check(got3 == q3 and len(rows3) == len(q3) == 63,
          "查询 3：63 位购买过 Produce 类产品的客户及其总购买量与 Python 计算一致")
    check(totals3 == sorted(totals3, reverse=True),
          f"查询 3：结果按总购买量降序排列（最高 {rows3[0]['customer']} {totals3[0]} 件）")

    # Q4
    rows4 = [(r["product"], r["total_quantity"]) for r in session.run(ns["Q4"]).data()]
    check(rows4 == q4,
          "查询 4：销量前 5 产品及销售总量与 Python 计算一致：" +
          ", ".join(f"{p} {q}" for p, q in rows4))

    # Q5
    rows5 = session.run(ns["Q5"]).data()
    got5 = {r["customer"]: r["category_count"] for r in rows5}
    counts5 = [r["category_count"] for r in rows5]
    check(got5 == q5 and len(rows5) == len(q5) == 89,
          "查询 5：89 位有订单客户的不同类别数与 Python 计算一致")
    check(counts5 == sorted(counts5, reverse=True) and max(counts5) == 8,
          "查询 5：结果按类别数降序排列，最大类别数为 8")


def main():
    verify_notebook()
    driver = GraphDatabase.driver(URI, auth=AUTH)
    try:
        driver.verify_connectivity()
        with driver.session() as session:
            verify_graph(session)
            verify_queries(session)
    finally:
        driver.close()
    print(f"\nALL CHECKS PASSED ({len(checks)} checks)")


if __name__ == "__main__":
    main()
