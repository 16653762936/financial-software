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

# 检查 transactions 表结构
print("\n检查 transactions 表结构:")
cursor.execute("PRAGMA table_info(transactions)")
columns = cursor.fetchall()
for column in columns:
    print(f"- {column[1]} ({column[2]})")

# 查看所有交易记录，包括标签
print("\n查看所有交易记录:")
cursor.execute('''
    SELECT id, date, type, tag
    FROM transactions
    ORDER BY date DESC
    LIMIT 10
''')
transactions = cursor.fetchall()

if not transactions:
    print("没有交易记录")
else:
    print("ID\t日期\t\t类型\t标签")
    print("-" * 40)
    for transaction in transactions:
        id, date, type, tag = transaction
        tag_display = tag if tag else "(空)"
        print(f"{id}\t{date}\t{type}\t{tag_display}")

# 测试标签筛选
print("\n测试标签筛选:")
test_tag = "A公司"
print(f"筛选标签包含 '{test_tag}' 的交易:")

cursor.execute('''
    SELECT id, date, type, tag
    FROM transactions
    WHERE COALESCE(tag, '') LIKE ?
    ORDER BY date DESC
''', (f"%{test_tag}%",))
filtered_transactions = cursor.fetchall()

if not filtered_transactions:
    print(f"没有找到标签包含 '{test_tag}' 的交易")
else:
    print("ID\t日期\t\t类型\t标签")
    print("-" * 40)
    for transaction in filtered_transactions:
        id, date, type, tag = transaction
        print(f"{id}\t{date}\t{type}\t{tag}")

# 关闭连接
conn.close()
print("\n测试完成")
