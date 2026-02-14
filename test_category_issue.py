import sqlite3
import os

# 连接到数据库
db_path = 'accounting.db'

if not os.path.exists(db_path):
    print(f"数据库文件 {db_path} 不存在")
    exit(1)

print(f"连接到数据库: {db_path}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 检查categories表结构
print("\n=== 检查categories表结构 ===")
cursor.execute('PRAGMA table_info(categories)')
table_info = cursor.fetchall()
print("字段名\t类型\t是否为空\t默认值\t主键")
print("-" * 50)
for column in table_info:
    cid, name, type, notnull, dflt_value, pk = column
    notnull_str = "是" if notnull else "否"
    pk_str = "是" if pk else "否"
    dflt_str = dflt_value if dflt_value else "无"
    print(f"{name}\t{type}\t{notnull_str}\t{dflt_str}\t{pk_str}")

# 查看当前所有分类
print("\n=== 当前所有分类 ===")
cursor.execute('SELECT id, name, type FROM categories ORDER BY type, name')
categories = cursor.fetchall()

print("ID\t名称\t类型")
print("-" * 30)
for category in categories:
    id, name, type = category
    type_display = "支出" if type == "expense" else "收入"
    print(f"{id}\t{name}\t{type_display} ({type})")

# 尝试添加一个新分类
print("\n=== 尝试添加新分类 ===")
test_categories = [
    ("测试分类1", "expense"),  # 新支出分类
    ("测试分类2", "income"),   # 新收入分类
    ("餐饮", "expense"),      # 已存在的支出分类
]

for name, type in test_categories:
    print(f"\n尝试添加: {name} ({type})")
    try:
        cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (name, type))
        conn.commit()
        print("✅ 添加成功")
    except sqlite3.IntegrityError as e:
        print(f"❌ 添加失败: {e}")
    except Exception as e:
        print(f"❌ 添加失败: {str(e)}")

# 再次查看所有分类
print("\n=== 更新后的所有分类 ===")
cursor.execute('SELECT id, name, type FROM categories ORDER BY type, name')
categories = cursor.fetchall()

print("ID\t名称\t类型")
print("-" * 30)
for category in categories:
    id, name, type = category
    type_display = "支出" if type == "expense" else "收入"
    print(f"{id}\t{name}\t{type_display} ({type})")

# 关闭连接
conn.close()
print("\n测试完成")
