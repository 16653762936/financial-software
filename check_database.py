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

# 检查数据库结构
print("\n=== 检查数据库结构 ===")
cursor.execute('PRAGMA table_info(categories)')
table_info = cursor.fetchall()

print("categories表结构:")
for column in table_info:
    cid, name, type, notnull, dflt_value, pk = column
    print(f"  {name} ({type}) - NOT NULL: {notnull}, PRIMARY KEY: {pk}")

# 检查索引
print("\n=== 检查索引 ===")
cursor.execute('PRAGMA index_list(categories)')
indexes = cursor.fetchall()

for index in indexes:
    seq, name, unique, origin, partial = index
    print(f"  索引: {name}, 唯一: {unique}")
    if unique:
        cursor.execute(f'PRAGMA index_info({name})')
        columns = cursor.fetchall()
        col_names = [col[2] for col in columns]
        print(f"    包含列: {', '.join(col_names)}")

# 检查分类数据
print("\n=== 检查分类数据 ===")
cursor.execute('SELECT COUNT(*) FROM categories')
total = cursor.fetchone()[0]
print(f"总分类数: {total}")

# 检查是否有重复的(name, type)组合
print("\n=== 检查重复分类 ===")
cursor.execute('''
    SELECT name, type, COUNT(*) as count
    FROM categories
    GROUP BY name, type
    HAVING count > 1
''')
duplicates = cursor.fetchall()

if duplicates:
    print("发现重复分类:")
    for name, type, count in duplicates:
        print(f"  {name} ({type}): {count} 个")
else:
    print("没有发现重复分类")

# 检查分类名称长度
print("\n=== 检查分类名称长度 ===")
cursor.execute('SELECT name, LENGTH(name) as length FROM categories ORDER BY length DESC LIMIT 10')
long_names = cursor.fetchall()

print("最长的10个分类名称:")
for name, length in long_names:
    print(f"  '{name}': {length} 字符")

# 测试添加分类
print("\n=== 测试添加分类 ===")
test_categories = [
    ("测试分类A", "expense"),
    ("测试分类B", "income"),
]

for name, type in test_categories:
    try:
        cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (name, type))
        conn.commit()
        print(f"✅ 添加 {name} ({type}) 成功")
    except Exception as e:
        print(f"❌ 添加 {name} ({type}) 失败: {e}")

# 清理测试数据
cursor.execute('DELETE FROM categories WHERE name LIKE "测试%"')
conn.commit()

# 关闭连接
conn.close()
print("\n数据库检查完成")
