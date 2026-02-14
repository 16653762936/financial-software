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

# 检查categories表的UNIQUE约束
print("\n=== 检查categories表的UNIQUE约束 ===")
cursor.execute('PRAGMA index_list(categories)')
indexes = cursor.fetchall()

print("索引名称\t是否唯一\t表名")
print("-" * 40)
for index in indexes:
    seq, name, unique, origin, partial = index
    unique_str = "是" if unique else "否"
    print(f"{name}\t{unique_str}\tcategories")

# 查看索引的具体信息
for index in indexes:
    seq, name, unique, origin, partial = index
    if unique:
        print(f"\n=== 索引 {name} 的详细信息 ===")
        cursor.execute(f'PRAGMA index_info({name})')
        columns = cursor.fetchall()
        print("序号\t列名")
        print("-" * 20)
        for col in columns:
            seqno, cid, name = col
            print(f"{seqno}\t{name}")

# 尝试添加相同名称但不同类型的分类
print("\n=== 测试相同名称不同类型的分类 ===")

# 先删除测试分类（如果存在）
cursor.execute('DELETE FROM categories WHERE name IN ("测试分类1", "测试分类2", "测试分类3")')
conn.commit()

# 测试1: 添加支出分类 "测试分类"
try:
    cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', ("测试分类", "expense"))
    conn.commit()
    print("✅ 添加支出分类 '测试分类' 成功")
except Exception as e:
    print(f"❌ 添加支出分类 '测试分类' 失败: {e}")

# 测试2: 添加收入分类 "测试分类"（相同名称，不同类型）
try:
    cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', ("测试分类", "income"))
    conn.commit()
    print("✅ 添加收入分类 '测试分类' 成功")
except Exception as e:
    print(f"❌ 添加收入分类 '测试分类' 失败: {e}")

# 查看结果
print("\n=== 查看测试结果 ===")
cursor.execute('SELECT id, name, type FROM categories WHERE name = "测试分类"')
results = cursor.fetchall()

if results:
    print("ID\t名称\t类型")
    print("-" * 30)
    for row in results:
        id, name, type = row
        print(f"{id}\t{name}\t{type}")
else:
    print("没有找到 '测试分类'")

# 清理测试数据
cursor.execute('DELETE FROM categories WHERE name = "测试分类"')
conn.commit()

# 关闭连接
conn.close()
print("\n测试完成并清理数据")
