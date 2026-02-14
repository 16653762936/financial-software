import tkinter as tk
from tkinter import ttk

# 模拟应用程序中的分类类型下拉框设置
root = tk.Tk()
root.title('测试下拉框')

# 模拟应用程序中的变量设置
new_category_type_var = tk.StringVar(value='expense')

# 创建下拉框
category_type_combo = ttk.Combobox(
    root, 
    textvariable=new_category_type_var, 
    values=['支出', '收入'], 
    width=8, 
    state='readonly'
)
category_type_combo.pack(pady=20)

# 初始化显示
if new_category_type_var.get() == 'expense':
    category_type_combo.set('支出')
else:
    category_type_combo.set('收入')

# 映射函数
def map_category_type(combo):
    display_value = combo.get()
    if display_value == '支出':
        new_category_type_var.set('expense')
    elif display_value == '收入':
        new_category_type_var.set('income')
    print(f"映射后的值: {new_category_type_var.get()}")

# 绑定事件
category_type_combo.bind('<<ComboboxSelected>>', lambda e: map_category_type(category_type_combo))

# 测试按钮
def test_value():
    print(f"当前值: {new_category_type_var.get()}")
    print(f"下拉框显示值: {category_type_combo.get()}")

test_btn = ttk.Button(root, text='测试值', command=test_value)
test_btn.pack(pady=10)

# 运行
root.mainloop()
