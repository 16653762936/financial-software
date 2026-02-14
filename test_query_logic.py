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

# 测试不同的标签筛选
print("\n=== 测试标签筛选逻辑 ===")
test_tags = ["A", "A公司", "测试"]

for test_tag in test_tags:
    print(f"\n测试筛选标签: '{test_tag}'")
    
    # 模拟应用中的查询逻辑
    query = '''
        SELECT t.id, t.date, t.type, c.name, t.description, t.amount, t.notes, t.tag
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE 1=1
    '''
    params = []
    
    # 添加标签筛选条件
    if test_tag:
        query += ' AND COALESCE(t.tag, \'\') LIKE ?'
        params.append(f'%{test_tag}%')
    
    query += ' ORDER BY t.date DESC, t.id DESC'
    
    cursor.execute(query, params)
    results = cursor.fetchall()
    
    print(f"查询结果数量: {len(results)}")
    print(f"SQL查询: {query}")
    print(f"参数: {params}")
    
    if results:
        print("结果:")
        for row in results:
            id, date, type, category, description, amount, notes, tag = row
            print(f"  ID: {id}, 日期: {date}, 类型: {type}, 标签: '{tag}'")
    else:
        print("没有找到匹配的结果")

# 查看所有交易的标签
print("\n=== 所有交易的标签 ===")
cursor.execute('''
    SELECT id, date, type, tag
    FROM transactions
    ORDER BY date DESC
''')
all_transactions = cursor.fetchall()

print("ID\t日期\t\t类型\t标签")
print("-" * 40)
for transaction in all_transactions:
    id, date, type, tag = transaction
    tag_display = tag if tag else "(空)"
    print(f"{id}\t{date}\t{type}\t'{tag_display}'")

# 关闭连接
conn.close()
print("\n测试完成")
