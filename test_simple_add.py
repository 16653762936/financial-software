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

# 模拟应用程序中的分类添加逻辑
print("\n=== 模拟应用程序分类添加逻辑 ===")

# 测试数据
test_data = [
    ("餐饮", "expense"),  # 应该失败，因为已存在
    ("餐饮", "income"),   # 应该成功，因为是不同类型
    ("交通", "income"),   # 应该成功，因为是新分类
    ("交通", "expense"),  # 应该失败，因为已存在
]

for name, type in test_data:
    print(f"\n尝试添加: {name} ({type})")
    
    # 先检查是否已存在
    cursor.execute('SELECT id FROM categories WHERE name = ? AND type = ?', (name, type))
    existing = cursor.fetchone()
    print(f"是否已存在: {existing is not None}")
    
    if existing:
        print("❌ 分类已存在")
        continue
    
    try:
        cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (name, type))
        conn.commit()
        print("✅ 分类添加成功")
    except sqlite3.IntegrityError:
        print("❌ 分类已存在")
    except Exception as e:
        print(f"❌ 添加失败: {e}")

# 查看所有分类
print("\n=== 所有分类 ===")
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
