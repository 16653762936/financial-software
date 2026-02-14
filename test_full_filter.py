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

# 模拟完整的筛选过程
print("\n=== 测试完整筛选逻辑 ===")

# 模拟用户界面上的筛选条件
test_cases = [
    # (类型, 标签, 预期结果数量)
    ("all", "A", 4),      # 全部类型 + 标签A
    ("all", "A公司", 4),   # 全部类型 + 标签A公司
    ("income", "A", 2),   # 收入类型 + 标签A
    ("expense", "A", 2),  # 支出类型 + 标签A
    ("all", "", 6),       # 全部类型 + 空标签
]

for type_filter, tag_filter, expected_count in test_cases:
    print(f"\n测试: 类型='{type_filter}', 标签='{tag_filter}'")
    
    # 模拟应用中的查询逻辑
    query = '''
        SELECT t.id, t.date, t.type, c.name, t.description, t.amount, t.notes, t.tag
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE 1=1
    '''
    params = []
    
    # 类型筛选
    if type_filter != 'all':
        query += ' AND t.type = ?'
        params.append(type_filter)
    
    # 标签筛选
    if tag_filter:
        query += ' AND COALESCE(t.tag, \'\') LIKE ?'
        params.append(f'%{tag_filter}%')
    
    query += ' ORDER BY t.date DESC, t.id DESC'
    
    cursor.execute(query, params)
    results = cursor.fetchall()
    
    print(f"查询结果数量: {len(results)} (预期: {expected_count})")
    print(f"SQL查询: {query}")
    print(f"参数: {params}")
    
    if results:
        print("结果:")
        for row in results:
            id, date, type, category, description, amount, notes, tag = row
            print(f"  ID: {id}, 类型: {type}, 标签: '{tag}'")
    else:
        print("没有找到匹配的结果")

# 关闭连接
conn.close()
print("\n测试完成")
