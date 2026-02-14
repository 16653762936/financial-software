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

# 模拟应用程序的分类添加流程
print("\n=== 模拟应用程序分类添加流程 ===")

# 场景1: 模拟添加支出分类 "测试分类"
print("\n场景1: 添加支出分类 '测试分类'")
app_name_input = "测试分类"
app_type_input = "expense"  # 应用程序中 new_category_type_var 的值

try:
    cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (app_name_input, app_type_input))
    conn.commit()
    print("✅ 添加成功")
except sqlite3.IntegrityError:
    print("❌ 分类已存在")
except Exception as e:
    print(f"❌ 添加失败: {str(e)}")

# 场景2: 模拟添加收入分类 "测试分类"
print("\n场景2: 添加收入分类 '测试分类'")
app_name_input = "测试分类"
app_type_input = "income"  # 应用程序中 new_category_type_var 的值

try:
    cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (app_name_input, app_type_input))
    conn.commit()
    print("✅ 添加成功")
except sqlite3.IntegrityError:
    print("❌ 分类已存在")
except Exception as e:
    print(f"❌ 添加失败: {str(e)}")

# 场景3: 检查 map_category_type 方法的逻辑
print("\n=== 检查 map_category_type 方法逻辑 ===")
test_cases = [
    ("支出", "expense"),
    ("收入", "income"),
]

for display_value, expected_type in test_cases:
    if display_value == '支出':
        actual_type = 'expense'
    elif display_value == '收入':
        actual_type = 'income'
    else:
        actual_type = display_value
    
    if actual_type == expected_type:
        print(f"✅ 显示值 '{display_value}' 正确映射为 '{actual_type}'")
    else:
        print(f"❌ 显示值 '{display_value}' 映射错误: 期望 '{expected_type}', 实际 '{actual_type}'")

# 检查当前所有分类
print("\n=== 当前所有分类 ===")
cursor.execute('SELECT id, name, type FROM categories WHERE name LIKE "测试%" ORDER BY type, name')
categories = cursor.fetchall()

print("ID\t名称\t类型")
print("-" * 30)
for category in categories:
    id, name, type = category
    type_display = "支出" if type == "expense" else "收入"
    print(f"{id}\t{name}\t{type_display} ({type})")

# 清理测试数据
cursor.execute('DELETE FROM categories WHERE name LIKE "测试%"')
conn.commit()

# 关闭连接
conn.close()
print("\n测试完成")
