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

# 模拟用户场景
print("\n=== 模拟用户筛选操作 ===")

# 场景1: 用户在标签输入框中输入"A"，点击查询
print("\n场景1: 标签输入框输入'A'，点击查询")
user_tag_input = "A"
user_type_input = "全部"  # 用户选择"全部"

# 映射用户输入到SQL条件
type_filter = "all" if user_type_input == "全部" else user_type_input

tag_filter = user_tag_input

# 构建SQL查询
query = '''
    SELECT t.id, t.date, t.type, c.name, t.description, t.amount, t.notes, t.tag
    FROM transactions t
    LEFT JOIN categories c ON t.category_id = c.id
    WHERE 1=1
'''
params = []

# 添加类型筛选
if type_filter != 'all':
    query += ' AND t.type = ?'
    params.append(type_filter)

# 添加标签筛选
if tag_filter:
    query += ' AND COALESCE(t.tag, \'\') LIKE ?'
    params.append(f'%{tag_filter}%')

query += ' ORDER BY t.date DESC, t.id DESC'

# 执行查询
cursor.execute(query, params)
results = cursor.fetchall()

print(f"用户输入: 标签='{user_tag_input}', 类型='{user_type_input}'")
print(f"查询结果数量: {len(results)}")
print(f"SQL查询: {query}")
print(f"参数: {params}")

if results:
    print("查询结果:")
    for row in results:
        id, date, type, category, description, amount, notes, tag = row
        type_display = "收入" if type == "income" else "支出"
        print(f"  ID: {id}, 日期: {date}, 类型: {type_display}, 标签: '{tag}'")
else:
    print("没有找到匹配的结果！")

# 场景2: 用户在标签输入框中输入"A公司"，点击查询
print("\n场景2: 标签输入框输入'A公司'，点击查询")
user_tag_input = "A公司"
user_type_input = "全部"

# 映射用户输入到SQL条件
type_filter = "all" if user_type_input == "全部" else user_type_input

tag_filter = user_tag_input

# 构建SQL查询
query = '''
    SELECT t.id, t.date, t.type, c.name, t.description, t.amount, t.notes, t.tag
    FROM transactions t
    LEFT JOIN categories c ON t.category_id = c.id
    WHERE 1=1
'''
params = []

# 添加类型筛选
if type_filter != 'all':
    query += ' AND t.type = ?'
    params.append(type_filter)

# 添加标签筛选
if tag_filter:
    query += ' AND COALESCE(t.tag, \'\') LIKE ?'
    params.append(f'%{tag_filter}%')

query += ' ORDER BY t.date DESC, t.id DESC'

# 执行查询
cursor.execute(query, params)
results = cursor.fetchall()

print(f"用户输入: 标签='{user_tag_input}', 类型='{user_type_input}'")
print(f"查询结果数量: {len(results)}")
print(f"SQL查询: {query}")
print(f"参数: {params}")

if results:
    print("查询结果:")
    for row in results:
        id, date, type, category, description, amount, notes, tag = row
        type_display = "收入" if type == "income" else "支出"
        print(f"  ID: {id}, 日期: {date}, 类型: {type_display}, 标签: '{tag}'")
else:
    print("没有找到匹配的结果！")

# 场景3: 用户选择"收入"类型，标签输入"A"，点击查询
print("\n场景3: 类型选择'收入'，标签输入'A'，点击查询")
user_tag_input = "A"
user_type_input = "收入"

# 映射用户输入到SQL条件
if user_type_input == "全部":
    type_filter = "all"
elif user_type_input == "收入":
    type_filter = "income"
elif user_type_input == "支出":
    type_filter = "expense"
else:
    type_filter = user_type_input

tag_filter = user_tag_input

# 构建SQL查询
query = '''
    SELECT t.id, t.date, t.type, c.name, t.description, t.amount, t.notes, t.tag
    FROM transactions t
    LEFT JOIN categories c ON t.category_id = c.id
    WHERE 1=1
'''
params = []

# 添加类型筛选
if type_filter != 'all':
    query += ' AND t.type = ?'
    params.append(type_filter)

# 添加标签筛选
if tag_filter:
    query += ' AND COALESCE(t.tag, \'\') LIKE ?'
    params.append(f'%{tag_filter}%')

query += ' ORDER BY t.date DESC, t.id DESC'

# 执行查询
cursor.execute(query, params)
results = cursor.fetchall()

print(f"用户输入: 标签='{user_tag_input}', 类型='{user_type_input}'")
print(f"查询结果数量: {len(results)}")
print(f"SQL查询: {query}")
print(f"参数: {params}")

if results:
    print("查询结果:")
    for row in results:
        id, date, type, category, description, amount, notes, tag = row
        type_display = "收入" if type == "income" else "支出"
        print(f"  ID: {id}, 日期: {date}, 类型: {type_display}, 标签: '{tag}'")
else:
    print("没有找到匹配的结果！")

# 关闭连接
conn.close()
print("\n测试完成")
