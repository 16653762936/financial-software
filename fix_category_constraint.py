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

# 步骤1: 创建一个新的临时表，使用正确的UNIQUE约束
print("\n=== 步骤1: 创建临时表 ===")
try:
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
            UNIQUE(name, type)
        )
    ''')
    conn.commit()
    print("✅ 创建临时表 categories_new 成功")
except Exception as e:
    print(f"❌ 创建临时表失败: {e}")
    conn.close()
    exit(1)

# 步骤2: 复制现有数据到临时表
print("\n=== 步骤2: 复制数据到临时表 ===")
try:
    cursor.execute('INSERT INTO categories_new (id, name, type) SELECT id, name, type FROM categories')
    conn.commit()
    print("✅ 复制数据成功")
except Exception as e:
    print(f"❌ 复制数据失败: {e}")
    # 如果复制失败，可能是因为有重复的(name, type)组合
    # 我们需要先清理数据
    print("\n尝试清理重复数据...")
    cursor.execute('''
        SELECT name, type, MIN(id) as min_id
        FROM categories
        GROUP BY name, type
    ''')
    unique_categories = cursor.fetchall()
    
    # 清空临时表
    cursor.execute('DELETE FROM categories_new')
    conn.commit()
    
    # 只插入唯一的(name, type)组合
    for name, type, min_id in unique_categories:
        try:
            cursor.execute('INSERT INTO categories_new (id, name, type) VALUES (?, ?, ?)', (min_id, name, type))
        except Exception as e:
            print(f"❌ 插入 {name} ({type}) 失败: {e}")
    
    conn.commit()
    print(f"✅ 清理后复制数据成功，共插入 {len(unique_categories)} 条记录")

# 步骤3: 删除旧表
print("\n=== 步骤3: 删除旧表 ===")
try:
    cursor.execute('DROP TABLE categories')
    conn.commit()
    print("✅ 删除旧表 categories 成功")
except Exception as e:
    print(f"❌ 删除旧表失败: {e}")
    conn.close()
    exit(1)

# 步骤4: 重命名临时表为旧表名
print("\n=== 步骤4: 重命名临时表 ===")
try:
    cursor.execute('ALTER TABLE categories_new RENAME TO categories')
    conn.commit()
    print("✅ 重命名临时表为 categories 成功")
except Exception as e:
    print(f"❌ 重命名临时表失败: {e}")
    conn.close()
    exit(1)

# 步骤5: 验证修复结果
print("\n=== 步骤5: 验证修复结果 ===")

# 检查新的UNIQUE约束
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

# 测试添加相同名称但不同类型的分类
print("\n=== 测试相同名称不同类型的分类 ===")

# 先删除测试分类（如果存在）
cursor.execute('DELETE FROM categories WHERE name IN ("测试分类A", "测试分类B")')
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
print("\n修复完成！")
