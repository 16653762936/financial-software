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

# 验证UNIQUE约束是否正确
print("\n=== 验证UNIQUE约束 ===")
cursor.execute('PRAGMA index_info(sqlite_autoindex_categories_1)')
columns = cursor.fetchall()

print("UNIQUE约束包含的列:")
for col in columns:
    seqno, cid, name = col
    print(f"  - {name}")

# 测试各种添加分类的场景
print("\n=== 测试添加分类场景 ===")

# 清理测试数据
cursor.execute('DELETE FROM categories WHERE name LIKE "测试%"')
conn.commit()

# 场景1: 添加新的支出分类
try:
    cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', ("测试餐饮", "expense"))
    conn.commit()
    print("✅ 场景1: 添加支出分类 '测试餐饮' 成功")
except Exception as e:
    print(f"❌ 场景1: 添加支出分类 '测试餐饮' 失败: {e}")

# 场景2: 添加同名的收入分类（应该成功）
try:
    cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', ("测试餐饮", "income"))
    conn.commit()
    print("✅ 场景2: 添加收入分类 '测试餐饮' 成功")
except Exception as e:
    print(f"❌ 场景2: 添加收入分类 '测试餐饮' 失败: {e}")

# 场景3: 添加重复的支出分类（应该失败）
try:
    cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', ("测试餐饮", "expense"))
    conn.commit()
    print("❌ 场景3: 添加重复的支出分类 '测试餐饮' 应该失败")
except Exception as e:
    print(f"✅ 场景3: 添加重复的支出分类 '测试餐饮' 失败（预期行为）: {e}")

# 场景4: 添加另一个新分类
try:
    cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', ("测试交通", "expense"))
    conn.commit()
    print("✅ 场景4: 添加支出分类 '测试交通' 成功")
except Exception as e:
    print(f"❌ 场景4: 添加支出分类 '测试交通' 失败: {e}")

# 查看所有测试分类
print("\n=== 查看测试分类 ===")
cursor.execute('SELECT id, name, type FROM categories WHERE name LIKE "测试%" ORDER BY type, name')
results = cursor.fetchall()

if results:
    print("ID\t名称\t类型")
    print("-" * 30)
    for row in results:
        id, name, type = row
        type_display = "支出" if type == "expense" else "收入"
        print(f"{id}\t{name}\t{type_display} ({type})")
else:
    print("没有找到测试分类")

# 清理测试数据
cursor.execute('DELETE FROM categories WHERE name LIKE "测试%"')
conn.commit()
print("\n✅ 清理测试数据成功")

# 关闭连接
conn.close()
print("\n🎉 修复验证完成！")
print("现在可以添加相同名称但不同类型的分类了。")
