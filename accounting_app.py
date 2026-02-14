import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import sqlite3
import csv
import os
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# 移除全局主题设置代码
# ttk.Style().theme_use('minty')  # minty主题使用浅绿色调，缓解疲劳

class AccountingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ZHC记账软件")
        self.root.geometry("1200x800")
        
        # 设置ttk样式为深色主题
        self.setup_dark_theme()
        
        # 设置窗口背景颜色为暗绿色
        self.root.configure(bg='#2d5016')  # 暗绿色背景
        
        # 显示密码输入界面
        if not self.show_password_screen():
            # 密码错误，退出程序
            self.root.destroy()
            return
        
        self.db_path = "accounting.db"
        self.init_database()
        self.create_widgets()
        self.load_transactions()
    
    def show_password_screen(self):
        """显示密码输入界面"""
        # 创建密码输入窗口
        password_window = tk.Toplevel(self.root)
        password_window.title("密码验证")
        password_window.geometry("400x200")
        password_window.resizable(False, False)
        password_window.transient(self.root)
        password_window.grab_set()
        
        # 设置窗口背景
        password_window.configure(bg='#2d5016')
        
        # 创建框架
        frame = ttk.Frame(password_window, padding=30)
        frame.pack(fill='both', expand=True)
        
        # 密码标签
        ttk.Label(frame, text="请输入密码:", font=('Arial', 12)).pack(pady=10)
        
        # 密码输入框
        password_var = tk.StringVar()
        password_entry = ttk.Entry(frame, textvariable=password_var, show='*', width=20)
        password_entry.pack(pady=10)
        password_entry.focus()
        
        # 结果变量
        result = [False]
        
        def verify_password():
            """验证密码"""
            password = password_var.get()
            if password == "040829":
                result[0] = True
                password_window.destroy()
            else:
                messagebox.showerror("错误", "密码错误，请重新输入")
                password_var.set("")
                password_entry.focus()
        
        # 验证按钮
        ttk.Button(frame, text="确认", command=verify_password, width=10).pack(pady=10)
        
        # 绑定回车键
        password_window.bind('<Return>', lambda e: verify_password())
        
        # 等待窗口关闭
        self.root.wait_window(password_window)
        
        return result[0]
        
    def setup_dark_theme(self):
        """设置深色主题样式"""
        style = ttk.Style()
        
        # 创建深色主题样式（调暗）
        dark_bg = '#2d2d2d'  # 深灰色背景
        dark_fg = '#ffffff'  # 白色文本
        dark_border = '#404040'  # 深色边框
        
        # 配置基本样式
        style.configure('.', 
                       background=dark_bg,
                       foreground=dark_fg,
                       bordercolor=dark_border,
                       lightcolor=dark_border,
                       darkcolor=dark_border)
        
        # 配置Frame样式
        style.configure('TFrame', 
                       background=dark_bg,
                       bordercolor=dark_border)
        
        # 配置Label样式
        style.configure('TLabel', 
                       background=dark_bg,
                       foreground=dark_fg)
        
        # 配置Entry样式（调暗背景）
        style.configure('TEntry', 
                       background='#1a1a1a',
                       foreground='#000000',
                       fieldbackground='#1a1a1a',
                       bordercolor=dark_border)
        
        # 配置Button样式
        style.configure('TButton', 
                       background='#3a3a3a',
                       foreground='#000000',
                       bordercolor=dark_border)
        
        # 配置Combobox样式（调暗背景）
        style.configure('TCombobox', 
                       background='#1a1a1a',
                       foreground='#000000',
                       fieldbackground='#1a1a1a',
                       bordercolor=dark_border)
        
        # 配置Treeview样式（调亮背景，确保文字可见）
        style.configure('Treeview', 
                       background='#2a2a2a',
                       foreground='#ffffff',
                       fieldbackground='#2a2a2a',
                       bordercolor=dark_border)
        
        style.configure('Treeview.Heading', 
                       background='#3a3a3a',
                       foreground='#000000',
                       bordercolor=dark_border)
        
        # 配置LabelFrame样式
        style.configure('TLabelframe', 
                       background=dark_bg,
                       bordercolor=dark_border)
        
        style.configure('TLabelframe.Label', 
                       background=dark_bg,
                       foreground=dark_fg)
        
        # 配置Radiobutton样式
        style.configure('TRadiobutton', 
                       background=dark_bg,
                       foreground=dark_fg)
        
        # 配置Notebook样式（标签页）
        style.configure('TNotebook', 
                       background=dark_bg,
                       bordercolor=dark_border)
        
        style.configure('TNotebook.Tab', 
                       background='#3a3a3a',
                       foreground='#000000',
                       bordercolor=dark_border)
        
        # 配置Scrollbar样式
        style.configure('Vertical.TScrollbar', 
                       background=dark_bg,
                       bordercolor=dark_border)
        
        style.configure('Horizontal.TScrollbar', 
                       background=dark_bg,
                       bordercolor=dark_border)
        
        # 创建红色文本的按钮样式
        style.configure('Red.TButton', 
                       background='#3a3a3a',
                       foreground='red',
                       bordercolor=dark_border)
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
                UNIQUE(name, type)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                category_id INTEGER,
                type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
                notes TEXT,
                tag TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        ''')
        
        # 为现有数据库添加 tag 字段（如果不存在）
        try:
            cursor.execute('ALTER TABLE transactions ADD COLUMN tag TEXT')
        except sqlite3.OperationalError:
            pass  # 字段已存在，忽略错误
        
        conn.commit()
        conn.close()
        
        self.init_default_categories()
    
    def init_default_categories(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        default_categories = [
            ('工资收入', 'income'),
            ('其他收入', 'income'),
            ('餐饮', 'expense'),
            ('交通', 'expense'),
            ('购物', 'expense'),
            ('娱乐', 'expense'),
            ('医疗', 'expense'),
            ('教育', 'expense'),
            ('住房', 'expense'),
            ('其他支出', 'expense')
        ]
        
        for name, type in default_categories:
            try:
                cursor.execute('INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)', (name, type))
            except:
                pass
        
        conn.commit()
        conn.close()
    
    def create_widgets(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.create_transaction_tab(notebook)
        self.create_list_tab(notebook)
        self.create_statistics_tab(notebook)
        self.create_categories_tab(notebook)
        self.create_import_export_tab(notebook)
    
    def create_transaction_tab(self, notebook):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text='记账')
        
        # 创建主框架，分为左右两部分
        main_frame = ttk.Frame(tab)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 左侧：记账表单
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(side='left', fill='both', expand=True, padx=(0, 20))
        
        ttk.Label(form_frame, text='日期:', font=('Arial', 12)).grid(row=0, column=0, sticky='e', pady=10)
        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        date_frame = ttk.Frame(form_frame)
        date_frame.grid(row=0, column=1, sticky='w', pady=10)
        
        # 创建日期输入框和选择按钮
        date_entry = ttk.Entry(date_frame, textvariable=self.date_var, width=12)
        # 强制设置输入框的背景颜色
        date_entry['style'] = 'TEntry'
        date_entry.pack(side='left')
        
        # 创建日期选择按钮
        ttk.Button(date_frame, text='📅', width=3, command=lambda: self.select_date(self.date_var)).pack(side='left', padx=5)
        
        ttk.Label(form_frame, text='类型:', font=('Arial', 12)).grid(row=1, column=0, sticky='e', pady=10)
        self.type_var = tk.StringVar(value='expense')
        type_frame = ttk.Frame(form_frame)
        type_frame.grid(row=1, column=1, sticky='w', pady=10)
        ttk.Radiobutton(type_frame, text='支出', variable=self.type_var, value='expense').pack(side='left', padx=5)
        ttk.Radiobutton(type_frame, text='收入', variable=self.type_var, value='income').pack(side='left', padx=5)
        
        ttk.Label(form_frame, text='金额:', font=('Arial', 12)).grid(row=2, column=0, sticky='e', pady=10)
        self.amount_var = tk.StringVar()
        amount_entry = ttk.Entry(form_frame, textvariable=self.amount_var, width=20)
        # 强制设置输入框的背景颜色
        amount_entry['style'] = 'TEntry'
        amount_entry.grid(row=2, column=1, sticky='w', pady=10)
        
        ttk.Label(form_frame, text='分类:', font=('Arial', 12)).grid(row=3, column=0, sticky='e', pady=10)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(form_frame, textvariable=self.category_var, width=18, state='readonly')
        # 强制设置下拉菜单的背景颜色
        self.category_combo['style'] = 'TCombobox'
        self.category_combo.grid(row=3, column=1, sticky='w', pady=10)
        self.update_categories()
        
        ttk.Label(form_frame, text='描述:', font=('Arial', 12)).grid(row=4, column=0, sticky='e', pady=10)
        self.description_var = tk.StringVar()
        description_entry = ttk.Entry(form_frame, textvariable=self.description_var, width=40)
        # 强制设置输入框的背景颜色
        description_entry['style'] = 'TEntry'
        description_entry.grid(row=4, column=1, sticky='w', pady=10)
        
        ttk.Label(form_frame, text='备注:', font=('Arial', 12)).grid(row=5, column=0, sticky='e', pady=10)
        self.notes_var = tk.StringVar()
        notes_entry = ttk.Entry(form_frame, textvariable=self.notes_var, width=40)
        # 强制设置输入框的背景颜色
        notes_entry['style'] = 'TEntry'
        notes_entry.grid(row=5, column=1, sticky='w', pady=10)
        
        ttk.Label(form_frame, text='标签:', font=('Arial', 12)).grid(row=6, column=0, sticky='e', pady=10)
        self.tag_var = tk.StringVar()
        tag_entry = ttk.Entry(form_frame, textvariable=self.tag_var, width=40)
        # 强制设置输入框的背景颜色
        tag_entry['style'] = 'TEntry'
        tag_entry.grid(row=6, column=1, sticky='w', pady=10)
        
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text='保存', command=self.save_transaction, width=15).pack(side='left', padx=10)
        ttk.Button(button_frame, text='清空', command=self.clear_form, width=15).pack(side='left', padx=10)
        
        self.type_var.trace_add('write', lambda *args: self.update_categories())
        
        # 右侧：账单列表缩略图
        list_frame = ttk.LabelFrame(main_frame, text='账单列表', width=400)
        list_frame.pack(side='right', fill='both', expand=True)
        
        # 创建缩略图树形视图
        columns = ('id', 'date', 'type', 'description', 'amount', 'tag')
        # 直接在创建时设置Treeview的样式
        self.thumbnail_tree = ttk.Treeview(list_frame, columns=columns, show='headings', style='Treeview')
        
        self.thumbnail_tree.heading('id', text='ID')
        self.thumbnail_tree.heading('date', text='日期')
        self.thumbnail_tree.heading('type', text='类型')
        self.thumbnail_tree.heading('description', text='描述')
        self.thumbnail_tree.heading('amount', text='金额')
        self.thumbnail_tree.heading('tag', text='标签')
        
        self.thumbnail_tree.column('id', width=40, anchor='center')
        self.thumbnail_tree.column('date', width=80, anchor='center')
        self.thumbnail_tree.column('type', width=60, anchor='center')
        self.thumbnail_tree.column('description', width=100, anchor='w')
        self.thumbnail_tree.column('amount', width=80, anchor='e')
        self.thumbnail_tree.column('tag', width=60, anchor='center')
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.thumbnail_tree.yview)
        self.thumbnail_tree.configure(yscrollcommand=scrollbar.set)
        
        self.thumbnail_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # 加载缩略图数据
        self.load_thumbnail_data()
    
    def create_list_tab(self, notebook):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text='账单列表')
        
        search_frame = ttk.Frame(tab)
        search_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(search_frame, text='开始日期:').pack(side='left', padx=5)
        self.start_date_var = tk.StringVar()
        start_date_frame = ttk.Frame(search_frame)
        start_date_frame.pack(side='left', padx=5)
        start_date_entry = ttk.Entry(start_date_frame, textvariable=self.start_date_var, width=10)
        start_date_entry.pack(side='left')
        ttk.Button(start_date_frame, text='📅', width=3, command=lambda: self.select_date(self.start_date_var)).pack(side='left', padx=2)
        
        ttk.Label(search_frame, text='结束日期:').pack(side='left', padx=5)
        self.end_date_var = tk.StringVar()
        end_date_frame = ttk.Frame(search_frame)
        end_date_frame.pack(side='left', padx=5)
        end_date_entry = ttk.Entry(end_date_frame, textvariable=self.end_date_var, width=10)
        end_date_entry.pack(side='left')
        ttk.Button(end_date_frame, text='📅', width=3, command=lambda: self.select_date(self.end_date_var)).pack(side='left', padx=2)
        
        ttk.Label(search_frame, text='类型:').pack(side='left', padx=5)
        # 创建类型下拉框，使用显示值作为选项
        self.filter_type_display_var = tk.StringVar(value='全部')
        filter_type_combo = ttk.Combobox(search_frame, textvariable=self.filter_type_display_var, values=['全部', '收入', '支出'], width=8, state='readonly')
        filter_type_combo.pack(side='left', padx=5)
        
        ttk.Label(search_frame, text='标签:').pack(side='left', padx=5)
        self.filter_tag_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.filter_tag_var, width=15).pack(side='left', padx=5)
        
        ttk.Button(search_frame, text='查询', command=self.filter_transactions).pack(side='left', padx=5)
        ttk.Button(search_frame, text='显示全部', command=self.load_transactions).pack(side='left', padx=5)
        
        tree_frame = ttk.Frame(tab)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('id', 'date', 'type', 'category', 'description', 'amount', 'notes', 'tag')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', selectmode='extended')
        
        self.tree.heading('id', text='ID')
        self.tree.heading('date', text='日期')
        self.tree.heading('type', text='类型')
        self.tree.heading('category', text='分类')
        self.tree.heading('description', text='描述')
        self.tree.heading('amount', text='金额')
        self.tree.heading('notes', text='备注')
        self.tree.heading('tag', text='标签')
        
        self.tree.column('id', width=50, anchor='center')
        self.tree.column('date', width=100, anchor='center')
        self.tree.column('type', width=60, anchor='center')
        self.tree.column('category', width=100, anchor='center')
        self.tree.column('description', width=200, anchor='w')
        self.tree.column('amount', width=100, anchor='e')
        self.tree.column('notes', width=150, anchor='w')
        self.tree.column('tag', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        button_frame = ttk.Frame(tab)
        button_frame.pack(fill='x', padx=10, pady=10)
        
        # 选择数量显示
        self.selection_label = ttk.Label(button_frame, text='已选择: 0 条')
        self.selection_label.pack(side='left', padx=20)
        
        # 创建一个红色文本的样式
        style = ttk.Style()
        style.configure('Red.TButton', foreground='red')
        
        ttk.Button(button_frame, text='编辑', command=self.edit_transaction).pack(side='left', padx=5)
        delete_button = ttk.Button(button_frame, text='删除', command=self.delete_transaction, style='Red.TButton')
        delete_button.pack(side='left', padx=5)
        ttk.Button(button_frame, text='导出选中', command=self.export_selected).pack(side='left', padx=5)
        
        # 绑定选择事件
        self.tree.bind('<<TreeviewSelect>>', self.update_selection_count)
        
        # 数据库管理和传输按钮区域
        db_buttons_frame = ttk.Frame(tab)
        db_buttons_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(db_buttons_frame, text='创建新数据库', command=self.create_new_database).pack(side='left', padx=(20,5))
        ttk.Button(db_buttons_frame, text='打开数据库', command=self.open_database).pack(side='left', padx=(5,85))
        ttk.Button(db_buttons_frame, text='复制数据到其他数据库', command=self.copy_to_database).pack(side='left', padx=(15,5))
        ttk.Button(db_buttons_frame, text='移动数据到其他数据库', command=self.move_to_database).pack(side='left', padx=(5,80))
        ttk.Button(db_buttons_frame, text='打开数据库位置', command=self.open_database_location).pack(side='left', padx=(200,10))
        
        # 当前数据库显示
        self.current_db_label = ttk.Label(db_buttons_frame, text=f'当前数据库: {os.path.basename(self.db_path)}')
        self.current_db_label.pack(side='right', padx=20)
        
        # 统计信息显示区域
        stats_frame = ttk.Frame(tab)
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        self.total_income_label = ttk.Label(stats_frame, text='总收入: ¥0.00', font=('Arial', 12, 'bold'), foreground='green')
        self.total_income_label.pack(side='left', padx=20)
        
        self.total_expense_label = ttk.Label(stats_frame, text='总支出: ¥0.00', font=('Arial', 12, 'bold'), foreground='red')
        self.total_expense_label.pack(side='left', padx=20)
        
        self.net_income_label = ttk.Label(stats_frame, text='净收入: ¥0.00', font=('Arial', 12, 'bold'))
        self.net_income_label.pack(side='left', padx=20)
    
    def create_statistics_tab(self, notebook):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text='统计报表')
        
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill='x', padx=10, pady=20)  # 增大pady从10到20
        
        ttk.Label(control_frame, text='年份:').pack(side='left', padx=5)
        self.year_var = tk.StringVar(value=str(datetime.now().year))
        ttk.Entry(control_frame, textvariable=self.year_var, width=8).pack(side='left', padx=5)
        
        ttk.Label(control_frame, text='月份:').pack(side='left', padx=5)
        self.month_var = tk.StringVar(value=str(datetime.now().month))
        ttk.Entry(control_frame, textvariable=self.month_var, width=4).pack(side='left', padx=5)
        
        ttk.Label(control_frame, text='标签:').pack(side='left', padx=5)
        self.stats_tag_var = tk.StringVar()
        ttk.Entry(control_frame, textvariable=self.stats_tag_var, width=15).pack(side='left', padx=5)
        
        ttk.Button(control_frame, text='查询', command=self.load_statistics).pack(side='left', padx=5)
        
        stats_frame = ttk.Frame(tab)
        stats_frame.pack(fill='both', expand=True, padx=10, pady=20)  # 增大pady从10到20
        
        top_frame = ttk.Frame(stats_frame)
        top_frame.pack(fill='x', pady=20)  # 增大pady从10到20
        
        self.stats_text = tk.Text(top_frame, wrap='word', font=('Arial', 11), height=15)
        stats_scrollbar = ttk.Scrollbar(top_frame, orient='vertical', command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scrollbar.set)
        
        self.stats_text.pack(side='left', fill='both', expand=True)
        stats_scrollbar.pack(side='right', fill='y')
        
        chart_frame = ttk.Frame(stats_frame)
        chart_frame.pack(fill='both', expand=True, pady=20)  # 增大pady从10到20
        
        self.chart_frame = chart_frame
    
    def create_categories_tab(self, notebook):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text='分类管理')
        
        input_frame = ttk.Frame(tab)
        input_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(input_frame, text='分类名称:').pack(side='left', padx=5)
        self.new_category_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.new_category_var, width=20).pack(side='left', padx=5)
        
        ttk.Label(input_frame, text='类型:').pack(side='left', padx=5)
        self.new_category_type_var = tk.StringVar(value='expense')
        category_type_combo = ttk.Combobox(input_frame, values=['支出', '收入'], width=8, state='readonly')
        category_type_combo.pack(side='left', padx=5)
        # 设置显示值到实际值的映射
        category_type_combo.bind('<<ComboboxSelected>>', lambda e: self.map_category_type(category_type_combo))
        # 初始化显示
        category_type_combo.set('支出')
        self.new_category_type_var.set('expense')
        
        ttk.Button(input_frame, text='添加', command=self.add_category).pack(side='left', padx=5)
        
        tree_frame = ttk.Frame(tab)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('id', 'name', 'type')
        self.category_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        self.category_tree.heading('id', text='ID')
        self.category_tree.heading('name', text='分类名称')
        self.category_tree.heading('type', text='类型')
        
        self.category_tree.column('id', width=50, anchor='center')
        self.category_tree.column('name', width=200, anchor='w')
        self.category_tree.column('type', width=100, anchor='center')
        
        category_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.category_tree.yview)
        self.category_tree.configure(yscrollcommand=category_scrollbar.set)
        
        self.category_tree.pack(side='left', fill='both', expand=True)
        category_scrollbar.pack(side='right', fill='y')
        
        ttk.Button(tab, text='删除选中分类', command=self.delete_category).pack(pady=10)
        
        self.load_categories()
    
    def map_category_type(self, combo):
        """映射分类类型的显示值到实际值"""
        display_value = combo.get()
        if display_value == '支出':
            self.new_category_type_var.set('expense')
        elif display_value == '收入':
            self.new_category_type_var.set('income')
    
    def map_filter_type(self, combo):
        """映射过滤类型的显示值到实际值"""
        display_value = combo.get()
        if display_value == '全部':
            self.filter_type_var.set('all')
        elif display_value == '收入':
            self.filter_type_var.set('income')
        elif display_value == '支出':
            self.filter_type_var.set('expense')
    
    def create_import_export_tab(self, notebook):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text='导入导出')
        
        import_frame = ttk.LabelFrame(tab, text='导入账单')
        import_frame.pack(fill='x', padx=20, pady=20, ipadx=20, ipady=20)
        
        ttk.Button(import_frame, text='导入CSV文件', command=self.import_csv).pack(side='left', padx=10)
        ttk.Button(import_frame, text='导入Excel文件', command=self.import_excel).pack(side='left', padx=10)
        
        export_frame = ttk.LabelFrame(tab, text='导出账单')
        export_frame.pack(fill='x', padx=20, pady=20, ipadx=20, ipady=20)
        
        ttk.Button(export_frame, text='导出为CSV', command=self.export_csv).pack(side='left', padx=10)
        ttk.Button(export_frame, text='导出为Excel', command=self.export_excel).pack(side='left', padx=10)
        
        backup_frame = ttk.LabelFrame(tab, text='数据备份')
        backup_frame.pack(fill='x', padx=20, pady=20, ipadx=20, ipady=20)
        
        ttk.Button(backup_frame, text='备份数据库', command=self.backup_database).pack(side='left', padx=10)
        
        info_frame = ttk.LabelFrame(tab, text='文件格式说明')
        info_frame.pack(fill='both', expand=True, padx=20, pady=20, ipadx=20, ipady=20)
        
        info_text = '''
CSV/Excel文件格式要求：
- 第一行为标题行：日期,类型,分类,描述,金额,备注,标签
- 日期格式：YYYY-MM-DD
- 类型：income（收入）或 expense（支出）
- 分类：必须已存在于系统中
- 金额：数字格式
- 备注：可选
- 标签：可选

示例：
日期,类型,分类,描述,金额,备注,标签
2024-01-01,expense,餐饮,午餐,25.5,公司聚餐
2024-01-02,income,工资收入,1月工资,8000,,工资

数据备份说明：
- 备份文件为完整的SQLite数据库文件
- 恢复时会覆盖当前数据库，请谨慎操作
- 建议定期备份数据以防丢失

数据库管理说明：
- 可以创建多个数据库文件，按项目或公司分类管理
- 每个数据库独立存储分类和交易记录
- 可以在不同数据库间复制或移动数据
- 复制：源数据库保留数据，目标数据库添加数据
- 移动：源数据库删除数据，目标数据库添加数据
        '''
        
        info_label = ttk.Label(info_frame, text=info_text, justify='left', font=('Arial', 10))
        info_label.pack(anchor='nw')
    
    def update_categories(self):
        type_filter = self.type_var.get()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT name FROM categories WHERE type = ? ORDER BY name', (type_filter,))
        categories = [row[0] for row in cursor.fetchall()]
        conn.close()
        self.category_combo['values'] = categories
        if categories:
            self.category_var.set(categories[0])
    
    def save_transaction(self):
        try:
            date = self.date_var.get()
            type = self.type_var.get()
            amount = float(self.amount_var.get())
            category = self.category_var.get()
            description = self.description_var.get()
            notes = self.notes_var.get()
            tag = self.tag_var.get()
            
            if not date or not amount or not category or not description:
                messagebox.showerror('错误', '请填写必填字段')
                return
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT id FROM categories WHERE name = ? AND type = ?', (category, type))
            category_result = cursor.fetchone()
            
            if category_result:
                category_id = category_result[0]
                cursor.execute('''
                    INSERT INTO transactions (date, type, amount, category_id, description, notes, tag)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (date, type, amount, category_id, description, notes, tag))
                conn.commit()
                messagebox.showinfo('成功', '账单保存成功')
                self.clear_form()
                self.load_transactions()
                
                # 更新右侧缩略图数据
                if hasattr(self, 'thumbnail_tree'):
                    self.load_thumbnail_data()
            else:
                messagebox.showerror('错误', '分类不存在')
            
            conn.close()
        except ValueError:
            messagebox.showerror('错误', '金额必须是数字')
        except Exception as e:
            messagebox.showerror('错误', f'保存失败: {str(e)}')
    
    def clear_form(self):
        # 只清空金额，保留其他信息
        self.amount_var.set('')
        # 保持其他字段不变
        # self.date_var.set(datetime.now().strftime('%Y-%m-%d'))
        # self.description_var.set('')
        # self.notes_var.set('')
        # self.tag_var.set('')
        # self.update_categories()
    
    def load_transactions(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.id, t.date, t.type, c.name, t.description, t.amount, t.notes, t.tag
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            ORDER BY t.date DESC, t.id DESC
        ''')
        
        for row in cursor.fetchall():
            # 将英文类型转换为中文
            id, date, type, category, description, amount, notes, tag = row
            if type == 'expense':
                type_display = '支出'
            elif type == 'income':
                type_display = '收入'
            else:
                type_display = type
            item_id = self.tree.insert('', 'end', values=(id, date, type_display, category, description, amount, notes, tag))
            
            # 根据交易类型设置不同的颜色
            if type == 'income':
                # 收入用绿色
                self.tree.tag_configure('income', background='#2d5016', foreground='#ffffff')
                self.tree.item(item_id, tags=('income',))
            else:
                # 支出用红色
                self.tree.tag_configure('expense', background='#501616', foreground='#ffffff')
                self.tree.item(item_id, tags=('expense',))
        
        conn.close()
        
        # 更新统计信息
        self.update_statistics()
    
    def filter_transactions(self):
        start_date = self.start_date_var.get()
        end_date = self.end_date_var.get()
        type_display = self.filter_type_display_var.get()
        tag_filter = self.filter_tag_var.get()
        
        # 映射显示值到实际类型值
        if type_display == '全部':
            type_filter = 'all'
        elif type_display == '收入':
            type_filter = 'income'
        elif type_display == '支出':
            type_filter = 'expense'
        
        # 调试信息
        print(f"\n=== 筛选参数 ===")
        print(f"开始日期: '{start_date}'")
        print(f"结束日期: '{end_date}'")
        print(f"类型筛选: '{type_filter}'")
        print(f"标签筛选: '{tag_filter}'")
        
        # 清空现有数据
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT t.id, t.date, t.type, c.name, t.description, t.amount, t.notes, t.tag
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE 1=1
        '''
        params = []
        
        if start_date:
            query += ' AND t.date >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND t.date <= ?'
            params.append(end_date)
        
        if type_filter != 'all':
            query += ' AND t.type = ?'
            params.append(type_filter)
        
        if tag_filter:
            query += ' AND COALESCE(t.tag, \'\') LIKE ?'
            params.append(f'%{tag_filter}%')
        
        query += ' ORDER BY t.date DESC, t.id DESC'
        
        # 调试SQL查询
        print(f"SQL查询: {query}")
        print(f"参数: {params}")
        
        cursor.execute(query, params)
        
        # 获取所有结果
        rows = cursor.fetchall()
        
        # 检查查询结果数量
        print(f"查询结果数量: {len(rows)}")
        print(f"标签筛选值: '{tag_filter}'")
        
        for row in rows:
            # 将英文类型转换为中文
            id, date, type, category, description, amount, notes, tag = row
            if type == 'expense':
                type_display = '支出'
            elif type == 'income':
                type_display = '收入'
            else:
                type_display = type
            item_id = self.tree.insert('', 'end', values=(id, date, type_display, category, description, amount, notes, tag))
            
            # 根据交易类型设置不同的颜色
            if type == 'income':
                # 收入用绿色
                self.tree.tag_configure('income', background='#2d5016', foreground='#ffffff')
                self.tree.item(item_id, tags=('income',))
            else:
                # 支出用红色
                self.tree.tag_configure('expense', background='#501616', foreground='#ffffff')
                self.tree.item(item_id, tags=('expense',))
        
        conn.close()
        
        # 更新统计信息
        self.update_statistics()
    
    def edit_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('警告', '请选择要编辑的账单')
            return
        
        item = self.tree.item(selected[0])
        values = item['values']
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title('编辑账单')
        edit_window.geometry('400x400')
        
        ttk.Label(edit_window, text='日期:').grid(row=0, column=0, sticky='e', pady=10, padx=10)
        date_var = tk.StringVar(value=values[1])
        ttk.Entry(edit_window, textvariable=date_var, width=20).grid(row=0, column=1, pady=10, padx=10)
        
        ttk.Label(edit_window, text='类型:').grid(row=1, column=0, sticky='e', pady=10, padx=10)
        type_var = tk.StringVar(value=values[2])
        # 创建显示中文的ComboBox
        edit_type_combo = ttk.Combobox(edit_window, values=['收入', '支出'], width=15, state='readonly')
        edit_type_combo.grid(row=1, column=1, pady=10, padx=10)
        # 初始化显示
        if values[2] == 'income':
            edit_type_combo.set('收入')
        else:
            edit_type_combo.set('支出')
        
        ttk.Label(edit_window, text='金额:').grid(row=2, column=0, sticky='e', pady=10, padx=10)
        amount_var = tk.StringVar(value=str(values[5]))
        ttk.Entry(edit_window, textvariable=amount_var, width=20).grid(row=2, column=1, pady=10, padx=10)
        
        ttk.Label(edit_window, text='描述:').grid(row=3, column=0, sticky='e', pady=10, padx=10)
        description_var = tk.StringVar(value=values[4])
        ttk.Entry(edit_window, textvariable=description_var, width=20).grid(row=3, column=1, pady=10, padx=10)
        
        ttk.Label(edit_window, text='备注:').grid(row=4, column=0, sticky='e', pady=10, padx=10)
        notes_var = tk.StringVar(value=values[6] if len(values) > 6 and values[6] else '')
        ttk.Entry(edit_window, textvariable=notes_var, width=20).grid(row=4, column=1, pady=10, padx=10)
        
        ttk.Label(edit_window, text='标签:').grid(row=5, column=0, sticky='e', pady=10, padx=10)
        tag_var = tk.StringVar(value=values[7] if len(values) > 7 and values[7] else '')
        ttk.Entry(edit_window, textvariable=tag_var, width=20).grid(row=5, column=1, pady=10, padx=10)
        
        def save_edit():
            try:
                new_date = date_var.get()
                # 映射中文显示值到英文实际值
                display_type = edit_type_combo.get()
                if display_type == '收入':
                    new_type = 'income'
                else:
                    new_type = 'expense'
                new_amount = float(amount_var.get())
                new_description = description_var.get()
                new_notes = notes_var.get()
                new_tag = tag_var.get()
                
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE transactions 
                    SET date = ?, type = ?, amount = ?, description = ?, notes = ?, tag = ?
                    WHERE id = ?
                ''', (new_date, new_type, new_amount, new_description, new_notes, new_tag, values[0]))
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo('成功', '账单更新成功')
                edit_window.destroy()
                self.load_transactions()
            except ValueError:
                messagebox.showerror('错误', '金额必须是数字')
            except Exception as e:
                messagebox.showerror('错误', f'更新失败: {str(e)}')
        
        ttk.Button(edit_window, text='保存', command=save_edit).grid(row=6, column=0, columnspan=2, pady=20)
    
    def delete_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('警告', '请选择要删除的账单')
            return
        
        if messagebox.askyesno('确认', f'确定要删除选中的 {len(selected)} 条账单吗？'):
            transaction_ids = []
            
            for item in selected:
                values = self.tree.item(item)['values']
                if values and len(values) > 0:
                    transaction_ids.append(values[0])
            
            if transaction_ids:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # 一次性删除所有选中的交易
                placeholders = ','.join(['?' for _ in transaction_ids])
                cursor.execute(f'DELETE FROM transactions WHERE id IN ({placeholders})', transaction_ids)
                
                conn.commit()
                conn.close()
                
                self.load_transactions()
                messagebox.showinfo('成功', f'成功删除 {len(transaction_ids)} 条账单')
            else:
                messagebox.showwarning('警告', '未找到有效的账单ID')
    
    def update_statistics(self):
        """更新当前显示的交易统计信息"""
        total_income = 0.0
        total_expense = 0.0
        
        for item in self.tree.get_children():
            values = self.tree.item(item)['values']
            if len(values) >= 6:
                transaction_type = values[2]
                amount = float(values[5]) if values[5] else 0.0
                
                if transaction_type == '收入' or transaction_type == 'income':
                    total_income += amount
                elif transaction_type == '支出' or transaction_type == 'expense':
                    total_expense += amount
        
        net_income = total_income - total_expense
        
        self.total_income_label.config(text=f'总收入: ¥{total_income:.2f}')
        self.total_expense_label.config(text=f'总支出: ¥{total_expense:.2f}')
        self.net_income_label.config(text=f'净收入: ¥{net_income:.2f}')
        
        # 根据净收入设置颜色
        if net_income >= 0:
            self.net_income_label.config(foreground='green')
        else:
            self.net_income_label.config(foreground='red')
    
    def update_selection_count(self, event=None):
        """更新选择数量显示"""
        selected_count = len(self.tree.selection())
        self.selection_label.config(text=f'已选择: {selected_count} 条')
    
    def load_thumbnail_data(self):
        """加载记账页面右侧的账单列表缩略图数据"""
        # 清空现有数据
        for item in self.thumbnail_tree.get_children():
            self.thumbnail_tree.delete(item)
        
        # 添加默认标签，设置深色背景
        self.thumbnail_tree.tag_configure('default', background='#1a1a1a', foreground='#ffffff')
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 查询最近的交易记录（限制数量）
            cursor.execute('''
                SELECT t.id, t.date, t.type, t.description, t.amount, t.tag
                FROM transactions t
                ORDER BY t.date DESC
                LIMIT 20
            ''')
            
            records = cursor.fetchall()
            
            for record in records:
                # 将英文类型转换为中文
                id, date, type, description, amount, tag = record
                if type == 'expense':
                    type_display = '支出'
                elif type == 'income':
                    type_display = '收入'
                else:
                    type_display = type
                item_id = self.thumbnail_tree.insert('', 'end', values=(id, date, type_display, description, amount, tag))
                
                # 根据交易类型设置不同的颜色
                if type == 'income':
                    # 收入用绿色
                    self.thumbnail_tree.tag_configure('income', background='#2d5016', foreground='#ffffff')
                    self.thumbnail_tree.item(item_id, tags=('income',))
                else:
                    # 支出用红色
                    self.thumbnail_tree.tag_configure('expense', background='#501616', foreground='#ffffff')
                    self.thumbnail_tree.item(item_id, tags=('expense',))
            
            conn.close()
        except Exception as e:
            pass
    
    def load_statistics(self):
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
        except ValueError:
            messagebox.showerror('错误', '年份和月份必须是数字')
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year+1}-01-01'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        # 获取标签筛选条件
        tag_filter = self.stats_tag_var.get()
        
        # 基础查询条件
        base_where = 'WHERE t.date >= ? AND t.date < ?'
        base_params = [start_date, end_date]
        
        # 添加标签筛选条件
        if tag_filter:
            base_where += ' AND t.tag LIKE ?'
            base_params.append(f'%{tag_filter}%')
        
        cursor.execute(f'''
            SELECT type, SUM(amount)
            FROM transactions t
            {base_where}
            GROUP BY type
        ''', base_params)
        
        totals = dict(cursor.fetchall())
        total_income = totals.get('income', 0)
        total_expense = totals.get('expense', 0)
        balance = total_income - total_expense
        
        cursor.execute(f'''
            SELECT c.name, SUM(t.amount)
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            {base_where} AND t.type = 'expense'
            GROUP BY c.name
            ORDER BY SUM(t.amount) DESC
        ''', base_params)
        
        expense_by_category = cursor.fetchall()
        
        cursor.execute(f'''
            SELECT c.name, SUM(t.amount)
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            {base_where} AND t.type = 'income'
            GROUP BY c.name
            ORDER BY SUM(t.amount) DESC
        ''', base_params)
        
        income_by_category = cursor.fetchall()
        
        conn.close()
        
        stats_text = f'统计报表 - {year}年{month}月\n'
        stats_text += '=' * 50 + '\n\n'
        stats_text += f'总收入: ¥{total_income:.2f}\n'
        stats_text += f'总支出: ¥{total_expense:.2f}\n'
        stats_text += f'结余: ¥{balance:.2f}\n\n'
        
        if expense_by_category:
            stats_text += '支出分类统计:\n'
            stats_text += '-' * 30 + '\n'
            for category, amount in expense_by_category:
                percentage = (amount / total_expense * 100) if total_expense > 0 else 0
                stats_text += f'{category}: ¥{amount:.2f} ({percentage:.1f}%)\n'
            stats_text += '\n'
        
        if income_by_category:
            stats_text += '收入分类统计:\n'
            stats_text += '-' * 30 + '\n'
            for category, amount in income_by_category:
                percentage = (amount / total_income * 100) if total_income > 0 else 0
                stats_text += f'{category}: ¥{amount:.2f} ({percentage:.1f}%)\n'
        
        self.stats_text.delete('1.0', tk.END)
        self.stats_text.insert('1.0', stats_text)
        self.plot_charts(expense_by_category, income_by_category, total_income, total_expense)

    def plot_charts(self, expense_by_category, income_by_category, total_income, total_expense):
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
        
        if not expense_by_category and not income_by_category:
            return
        
        try:
            # 设置中文字体
            plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
            plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
            
            if expense_by_category:
                categories, amounts = zip(*expense_by_category)
                ax1.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
                ax1.set_title('支出分类占比')
                ax1.axis('equal')
            else:
                ax1.set_title('无支出数据')
                ax1.text(0.5, 0.5, '本月无支出记录', ha='center', va='center')
                ax1.axis('off')
            
            if income_by_category:
                categories, amounts = zip(*income_by_category)
                ax2.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
                ax2.set_title('收入分类占比')
                ax2.axis('equal')
            else:
                ax2.set_title('无收入数据')
                ax2.text(0.5, 0.5, '本月无收入记录', ha='center', va='center')
                ax2.axis('off')
            
            plt.tight_layout()
            
            canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
        except Exception as e:
            pass

    def load_categories(self):
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, type FROM categories ORDER BY type, name')
        
        for row in cursor.fetchall():
            # 将英文类型转换为中文
            id, name, type = row
            if type == 'expense':
                type_display = '支出'
            elif type == 'income':
                type_display = '收入'
            else:
                type_display = type
            self.category_tree.insert('', 'end', values=(id, name, type_display))
        
        conn.close()
    
    def add_category(self):
        name = self.new_category_var.get()
        type = self.new_category_type_var.get()
        
        if not name:
            messagebox.showerror('错误', '请输入分类名称')
            return
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (name, type))
            conn.commit()
            conn.close()
            
            messagebox.showinfo('成功', '分类添加成功')
            self.new_category_var.set('')
            self.load_categories()
            # 更新记账页面的分类下拉列表
            self.update_categories()
        except sqlite3.IntegrityError:
            messagebox.showerror('错误', '分类已存在')
        except Exception as e:
            messagebox.showerror('错误', f'添加失败: {str(e)}')
    
    def delete_category(self):
        selected = self.category_tree.selection()
        if not selected:
            messagebox.showwarning('警告', '请选择要删除的分类')
            return
        
        item = self.category_tree.item(selected[0])
        category_id = item['values'][0]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM transactions WHERE category_id = ?', (category_id,))
        count = cursor.fetchone()[0]
        
        if count > 0:
            messagebox.showerror('错误', f'该分类下有{count}笔账单，无法删除')
            conn.close()
            return
        
        if messagebox.askyesno('确认', '确定要删除选中的分类吗？'):
            cursor.execute('DELETE FROM categories WHERE id = ?', (category_id,))
            conn.commit()
            conn.close()
            
            self.load_categories()
            messagebox.showinfo('成功', '分类删除成功')
        else:
            conn.close()
    
    def import_csv(self):
        file_path = filedialog.askopenfilename(
            title='选择CSV文件',
            filetypes=[('CSV files', '*.csv'), ('All files', '*.*')]
        )
        
        if not file_path:
            return
        
        try:
            success_count = 0
            error_count = 0
            errors = []
            
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                for row in reader:
                    try:
                        date = row.get('日期', '').strip()
                        type = row.get('类型', '').strip()
                        category_name = row.get('分类', '').strip()
                        description = row.get('描述', '').strip()
                        amount_str = row.get('金额', '').strip()
                        notes = row.get('备注', '').strip()
                        
                        if not date or not type or not category_name or not description or not amount_str:
                            error_count += 1
                            errors.append(f'行数据不完整: {row}')
                            continue
                        
                        amount = float(amount_str)
                        
                        cursor.execute('SELECT id FROM categories WHERE name = ? AND type = ?', (category_name, type))
                        category_result = cursor.fetchone()
                        
                        if not category_result:
                            error_count += 1
                            errors.append(f'分类不存在: {category_name}')
                            continue
                        
                        category_id = category_result[0]
                        
                        cursor.execute('''
                            INSERT INTO transactions (date, type, amount, category_id, description, notes)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (date, type, amount, category_id, description, notes))
                        
                        success_count += 1
                    except Exception as e:
                        error_count += 1
                        errors.append(f'处理错误: {str(e)}')
                
                conn.commit()
                conn.close()
            
            self.load_transactions()
            messagebox.showinfo('导入完成', f'成功导入 {success_count} 条记录\n失败 {error_count} 条记录')
            
            if errors:
                error_window = tk.Toplevel(self.root)
                error_window.title('导入错误详情')
                error_window.geometry('600x400')
                
                error_text = tk.Text(error_window, wrap='word')
                error_scrollbar = ttk.Scrollbar(error_window, orient='vertical', command=error_text.yview)
                error_text.configure(yscrollcommand=error_scrollbar.set)
                
                error_text.pack(side='left', fill='both', expand=True)
                error_scrollbar.pack(side='right', fill='y')
                
                error_text.insert('1.0', '\n'.join(errors[:50]))
        
        except Exception as e:
            messagebox.showerror('错误', f'导入失败: {str(e)}')
    
    def import_excel(self):
        try:
            import openpyxl
            
            file_path = filedialog.askopenfilename(
                title='选择Excel文件',
                defaultextension='.xlsx',
                filetypes=[('Excel files', '*.xlsx'), ('All files', '*.*')]
            )
            
            if not file_path:
                return
            
            # 读取Excel文件
            workbook = openpyxl.load_workbook(file_path)
            worksheet = workbook.active
            
            # 连接数据库
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 统计导入数量
            imported_count = 0
            skipped_count = 0
            
            # 类型映射（处理中文类型）
            type_mapping = {
                'income': 'income',
                'expense': 'expense',
                '收入': 'income',
                '支出': 'expense'
            }
            
            # 从第二行开始读取数据（第一行是标题）
            for row in worksheet.iter_rows(min_row=2, values_only=True):
                if len(row) < 6:
                    continue
                
                date_str, type, category_name, description, amount, notes = row[:6]
                tag = row[6] if len(row) > 6 else None
                
                # 验证数据
                if not date_str or not type or not category_name or not description:
                    continue
                
                try:
                    # 转换类型
                    if isinstance(type, str):
                        type = type.strip()
                        type = type_mapping.get(type, type)
                    
                    # 转换日期格式
                    if isinstance(date_str, str):
                        date = datetime.strptime(date_str, '%Y-%m-%d').date()
                    elif hasattr(date_str, 'strftime'):
                        date = date_str.date()
                    else:
                        continue
                    
                    # 转换金额
                    if isinstance(amount, str):
                        amount = float(amount.replace(',', ''))
                    elif not isinstance(amount, (int, float)):
                        continue
                    
                    # 查找分类ID
                    cursor.execute('SELECT id FROM categories WHERE name = ? AND type = ?', (category_name, type))
                    category_result = cursor.fetchone()
                    
                    if not category_result:
                        # 如果分类不存在，创建新分类
                        cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (category_name, type))
                        category_id = cursor.lastrowid
                    else:
                        category_id = category_result[0]
                    
                    # 检查是否存在重复记录（去重逻辑）
                    cursor.execute('''
                        SELECT COUNT(*) FROM transactions 
                        WHERE date = ? AND type = ? AND category_id = ? 
                        AND description = ? AND amount = ?
                    ''', (date, type, category_id, description, amount))
                    
                    if cursor.fetchone()[0] > 0:
                        skipped_count += 1
                        continue
                    
                    # 插入交易记录
                    cursor.execute('''
                        INSERT INTO transactions (date, type, category_id, description, amount, notes, tag)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (date, type, category_id, description, amount, notes, tag))
                    
                    imported_count += 1
                except Exception as e:
                    continue
            
            conn.commit()
            conn.close()
            
            message = f'导入成功，共导入 {imported_count} 条记录'
            if skipped_count > 0:
                message += f'\n跳过 {skipped_count} 条重复记录'
            messagebox.showinfo('成功', message)
            
            # 重新加载交易记录
            self.load_transactions()
        except ImportError:
            messagebox.showinfo('提示', 'Excel导入功能需要安装openpyxl库\n使用命令: pip install openpyxl\n然后重新运行程序')
        except Exception as e:
            messagebox.showerror('错误', f'导入失败: {str(e)}')
    
    def export_csv(self):
        file_path = filedialog.asksaveasfilename(
            title='保存CSV文件',
            defaultextension='.csv',
            filetypes=[('CSV files', '*.csv'), ('All files', '*.*')]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'w', encoding='utf-8-sig', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['日期', '类型', '分类', '描述', '金额', '备注', '标签'])
                
                for item in self.tree.get_children():
                    values = self.tree.item(item)['values']
                    # 跳过ID列，只导出数据列
                    row_data = values[1:] if len(values) > 0 else []
                    writer.writerow(row_data)
            
            messagebox.showinfo('成功', '导出成功')
        except Exception as e:
            messagebox.showerror('错误', f'导出失败: {str(e)}')
    
    def export_excel(self):
        try:
            import openpyxl
            
            file_path = filedialog.asksaveasfilename(
                title='保存Excel文件',
                defaultextension='.xlsx',
                filetypes=[('Excel files', '*.xlsx'), ('All files', '*.*')]
            )
            
            if not file_path:
                return
            
            # 创建Excel工作簿
            workbook = openpyxl.Workbook()
            worksheet = workbook.active
            worksheet.title = '交易记录'
            
            # 写入表头
            headers = ['日期', '类型', '分类', '描述', '金额', '备注', '标签']
            for col_idx, header in enumerate(headers, 1):
                worksheet.cell(row=1, column=col_idx, value=header)
            
            # 写入数据
            for row_idx, item in enumerate(self.tree.get_children(), 2):
                values = self.tree.item(item)['values']
                # 跳过ID列，只导出数据列
                row_data = values[1:] if len(values) > 0 else []
                for col_idx, value in enumerate(row_data, 1):
                    worksheet.cell(row=row_idx, column=col_idx, value=value)
            
            # 添加统计信息
            last_row = len(self.tree.get_children()) + 3
            
            # 计算统计信息
            total_income = 0.0
            total_expense = 0.0
            
            for item in self.tree.get_children():
                values = self.tree.item(item)['values']
                if len(values) >= 6:
                    transaction_type = values[2]
                    amount = float(values[5]) if values[5] else 0.0
                    
                    if transaction_type == 'income':
                        total_income += amount
                    elif transaction_type == 'expense':
                        total_expense += amount
            
            net_income = total_income - total_expense
            
            # 写入统计信息
            worksheet.cell(row=last_row, column=1, value='统计信息').font = openpyxl.styles.Font(bold=True)
            worksheet.cell(row=last_row + 1, column=1, value='总收入:')
            worksheet.cell(row=last_row + 1, column=2, value=total_income)
            worksheet.cell(row=last_row + 2, column=1, value='总支出:')
            worksheet.cell(row=last_row + 2, column=2, value=total_expense)
            worksheet.cell(row=last_row + 3, column=1, value='净收入:')
            worksheet.cell(row=last_row + 3, column=2, value=net_income)
            
            # 调整列宽
            for col in worksheet.columns:
                max_length = 0
                column = col[0].column_letter
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column].width = adjusted_width
            
            # 保存文件
            workbook.save(file_path)
            
            messagebox.showinfo('成功', '导出成功')
        except ImportError:
            messagebox.showinfo('提示', 'Excel导出功能需要安装openpyxl库\n使用命令: pip install openpyxl\n然后重新运行程序')
        except Exception as e:
            messagebox.showerror('错误', f'导出失败: {str(e)}')
    
    def export_selected(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning('警告', '请选择要导出的账单')
            return
        
        try:
            import openpyxl
            
            file_path = filedialog.asksaveasfilename(
                title='保存选中的Excel文件',
                defaultextension='.xlsx',
                filetypes=[('Excel files', '*.xlsx'), ('All files', '*.*')]
            )
            
            if not file_path:
                return
            
            # 创建Excel工作簿
            workbook = openpyxl.Workbook()
            worksheet = workbook.active
            worksheet.title = '选中的交易记录'
            
            # 写入表头
            headers = ['日期', '类型', '分类', '描述', '金额', '备注', '标签']
            for col_idx, header in enumerate(headers, 1):
                worksheet.cell(row=1, column=col_idx, value=header)
            
            # 写入选中的数据
            for row_idx, item in enumerate(selected_items, 2):
                values = self.tree.item(item)['values']
                # 跳过ID列，只导出数据列
                row_data = values[1:] if len(values) > 0 else []
                for col_idx, value in enumerate(row_data, 1):
                    worksheet.cell(row=row_idx, column=col_idx, value=value)
            
            # 计算统计信息
            total_income = 0.0
            total_expense = 0.0
            
            for item in selected_items:
                values = self.tree.item(item)['values']
                if len(values) >= 6:
                    transaction_type = values[2]
                    amount = float(values[5]) if values[5] else 0.0
                    
                    if transaction_type == 'income':
                        total_income += amount
                    elif transaction_type == 'expense':
                        total_expense += amount
            
            net_income = total_income - total_expense
            
            # 写入统计信息
            last_row = len(selected_items) + 3
            worksheet.cell(row=last_row, column=1, value='统计信息').font = openpyxl.styles.Font(bold=True)
            worksheet.cell(row=last_row + 1, column=1, value='总收入:')
            worksheet.cell(row=last_row + 1, column=2, value=total_income)
            worksheet.cell(row=last_row + 2, column=1, value='总支出:')
            worksheet.cell(row=last_row + 2, column=2, value=total_expense)
            worksheet.cell(row=last_row + 3, column=1, value='净收入:')
            worksheet.cell(row=last_row + 3, column=2, value=net_income)
            
            # 调整列宽
            for col in worksheet.columns:
                max_length = 0
                column = col[0].column_letter
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column].width = adjusted_width
            
            # 保存文件
            workbook.save(file_path)
            
            messagebox.showinfo('成功', f'成功导出 {len(selected_items)} 条记录')
        except ImportError:
            messagebox.showinfo('提示', 'Excel导出功能需要安装openpyxl库\n使用命令: pip install openpyxl\n然后重新运行程序')
        except Exception as e:
            messagebox.showerror('错误', f'导出失败: {str(e)}')

    def backup_database(self):
        try:
            if not os.path.exists(self.db_path):
                messagebox.showerror('错误', '数据库文件不存在')
                return
            
            file_path = filedialog.asksaveasfilename(
                title='保存备份文件',
                defaultextension='.db',
                filetypes=[('Database files', '*.db'), ('All files', '*.*')],
                initialfile=f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
            )
            
            if not file_path:
                return
            
            # 使用SQLite的备份API，更安全可靠
            conn = sqlite3.connect(self.db_path)
            backup_conn = sqlite3.connect(file_path)
            
            with backup_conn:
                conn.backup(backup_conn)
            
            conn.close()
            backup_conn.close()
            
            messagebox.showinfo('成功', '数据库备份成功')
        except Exception as e:
            messagebox.showerror('错误', f'备份失败: {str(e)}')

    def open_database_location(self):
        """打开数据库文件所在的资源管理器位置"""
        try:
            # 获取数据库文件所在目录
            db_dir = os.path.dirname(os.path.abspath(self.db_path))
            # 使用os.startfile打开资源管理器
            os.startfile(db_dir)
        except Exception as e:
            messagebox.showerror('错误', f'打开失败: {str(e)}')

    def select_date(self, date_var):
        """打开日期选择对话框"""
        try:
            # 尝试解析当前日期值
            current_date = datetime.strptime(date_var.get(), '%Y-%m-%d')
            has_date = True
        except ValueError:
            # 如果日期格式无效，使用当前日期
            current_date = datetime.now()
            has_date = False
        
        # 创建日期选择对话框
        date_window = tk.Toplevel(self.root)
        date_window.title('选择日期')
        date_window.geometry('400x270')
        date_window.transient(self.root)
        date_window.grab_set()
        
        # 确保窗口在屏幕中央
        date_window.update_idletasks()
        x = (date_window.winfo_screenwidth() - date_window.winfo_width()) // 2
        y = (date_window.winfo_screenheight() - date_window.winfo_height()) // 2
        date_window.geometry(f'+{x}+{y}')
        
        # 创建日历控件
        year = current_date.year
        month = current_date.month
        day = current_date.day
        
        # 月份和年份选择
        control_frame = ttk.Frame(date_window)
        control_frame.pack(pady=10)
        
        ttk.Button(control_frame, text='◀', command=lambda: self.change_month(-1, year_var, month_var, calendar_frame, date_var, date_window)).pack(side='left', padx=5)
        
        year_var = tk.StringVar(value=str(year))
        month_var = tk.StringVar(value=str(month))
        
        ttk.Label(control_frame, text='年:').pack(side='left', padx=5)
        ttk.Entry(control_frame, textvariable=year_var, width=5).pack(side='left', padx=2)
        
        ttk.Label(control_frame, text='月:').pack(side='left', padx=5)
        ttk.Entry(control_frame, textvariable=month_var, width=3).pack(side='left', padx=2)
        
        ttk.Button(control_frame, text='▶', command=lambda: self.change_month(1, year_var, month_var, calendar_frame, date_var, date_window)).pack(side='left', padx=5)
        
        # 日历显示区域
        calendar_frame = ttk.Frame(date_window)
        calendar_frame.pack(pady=10, fill='x', anchor='center')
        
        self.update_calendar(calendar_frame, year, month, day, date_var, date_window, year_var, month_var)
        
        # 快捷按钮区域
        button_frame = ttk.Frame(date_window)
        button_frame.pack(pady=10, fill='x')
        
        # 基于真实今天日期的快捷按钮
        ttk.Button(button_frame, text='大前天', command=lambda: self.select_relative_date(-3, date_var, date_window, calendar_frame, year_var, month_var)).pack(side='left', padx=5)
        ttk.Button(button_frame, text='前天', command=lambda: self.select_relative_date(-2, date_var, date_window, calendar_frame, year_var, month_var)).pack(side='left', padx=5)
        ttk.Button(button_frame, text='昨天', command=lambda: self.select_relative_date(-1, date_var, date_window, calendar_frame, year_var, month_var)).pack(side='left', padx=5)
        ttk.Button(button_frame, text='今天', command=lambda: self.select_today(date_var, date_window, calendar_frame, year_var, month_var)).pack(side='left', padx=5)
        ttk.Button(button_frame, text='取消', command=date_window.destroy).pack(side='right', padx=5)

    def change_month(self, delta, year_var, month_var, calendar_frame, date_var, date_window):
        """改变月份"""
        try:
            year = int(year_var.get())
            month = int(month_var.get())
            
            month += delta
            if month > 12:
                month = 1
                year += 1
            elif month < 1:
                month = 12
                year -= 1
            
            year_var.set(str(year))
            month_var.set(str(month))
            
            # 清除旧的日历
            for widget in calendar_frame.winfo_children():
                widget.destroy()
            
            # 获取当前日期值作为day参数
            try:
                current_date = datetime.strptime(date_var.get(), '%Y-%m-%d')
                day = current_date.day
            except ValueError:
                day = 1
            
            # 更新日历，传递正确的参数
            self.update_calendar(calendar_frame, year, month, day, date_var, date_window, year_var, month_var)
        except ValueError:
            pass

    def update_calendar(self, calendar_frame, year, month, day, date_var, date_window, year_var, month_var):
        """更新日历显示"""
        # 清除旧的内容
        for widget in calendar_frame.winfo_children():
            widget.destroy()
        
        # 创建居中的容器frame
        center_frame = ttk.Frame(calendar_frame)
        center_frame.pack(anchor='center')
        
        # 星期标题
        weekdays = ['一', '二', '三', '四', '五', '六', '日']
        for i, day_name in enumerate(weekdays):
            ttk.Label(center_frame, text=day_name, width=3, anchor='center').grid(row=0, column=i, padx=2, pady=2)
        
        # 计算该月第一天是星期几
        first_day = datetime(year, month, 1)
        start_weekday = (first_day.weekday() + 1) % 7  # 转换为周一为0
        
        # 计算该月天数
        if month == 12:
            next_month = datetime(year + 1, 1, 1)
        else:
            next_month = datetime(year, month + 1, 1)
        days_in_month = (next_month - first_day).days
        
        # 显示日期
        day_count = 0
        for week in range(6):  # 最多6周
            for day_idx in range(7):  # 一周7天
                if week == 0 and day_idx < start_weekday:
                    # 上个月的日期
                    continue
                
                day_count += 1
                if day_count > days_in_month:
                    break
                
                # 创建日期按钮
                day_button = ttk.Button(center_frame, text=str(day_count), width=3,
                                       command=lambda d=day_count: self.set_date(year, month, d, date_var, date_window, calendar_frame, year_var, month_var))
                day_button.grid(row=week + 1, column=day_idx, padx=2, pady=2)
            
            if day_count >= days_in_month:
                break

    def set_date(self, year, month, day, date_var, date_window, calendar_frame, year_var, month_var):
        """设置日期并关闭窗口"""
        date_str = f"{year}-{month:02d}-{day:02d}"
        date_var.set(date_str)
        if date_window:
            date_window.destroy()
    
    def change_day(self, delta, year_var, month_var, calendar_frame, date_var, date_window, close_window):
        """改变日期"""
        try:
            year = int(year_var.get())
            month = int(month_var.get())
            current_date = datetime.strptime(date_var.get(), '%Y-%m-%d')
            
            # 计算新日期
            new_date = current_date + timedelta(days=delta)
            
            # 检查是否跨月
            if new_date.month != month:
                # 如果跨月，更新年月
                year = new_date.year
                month = new_date.month
                year_var.set(str(year))
                month_var.set(str(month))
            
            # 更新日期变量
            date_var.set(new_date.strftime('%Y-%m-%d'))
            
            # 清除旧的日历
            for widget in calendar_frame.winfo_children():
                widget.destroy()
            
            # 更新日历
            self.update_calendar(calendar_frame, year, month, new_date.day, date_var, date_window, year_var, month_var)
            
            # 如果需要关闭窗口
            if close_window and date_window:
                date_window.destroy()
        except ValueError:
            pass
    
    def select_relative_date(self, delta, date_var, date_window, calendar_frame, year_var, month_var):
        """选择相对真实今天的日期"""
        try:
            # 基于真实的今天日期计算
            today = datetime.now()
            target_date = today + timedelta(days=delta)
            
            # 更新年月变量
            year_var.set(str(target_date.year))
            month_var.set(str(target_date.month))
            
            # 更新日期变量
            date_var.set(target_date.strftime('%Y-%m-%d'))
            
            # 清除旧的日历
            for widget in calendar_frame.winfo_children():
                widget.destroy()
            
            # 更新日历
            self.update_calendar(calendar_frame, target_date.year, target_date.month, target_date.day, date_var, date_window, year_var, month_var)
            
            # 关闭窗口
            if date_window:
                date_window.destroy()
        except ValueError:
            pass

    def select_today(self, date_var, date_window, calendar_frame, year_var, month_var):
        """选择今天日期"""
        today = datetime.now()
        date_var.set(today.strftime('%Y-%m-%d'))
        
        # 更新年月变量
        year_var.set(str(today.year))
        month_var.set(str(today.month))
        
        # 清除旧的日历
        for widget in calendar_frame.winfo_children():
            widget.destroy()
        
        # 更新日历
        self.update_calendar(calendar_frame, today.year, today.month, today.day, date_var, date_window, year_var, month_var)
        
        if date_window:
            date_window.destroy()
    
    def create_new_database(self):
        file_path = filedialog.asksaveasfilename(
            title='创建新数据库',
            defaultextension='.db',
            filetypes=[('Database files', '*.db'), ('All files', '*.*')],
            initialfile=f'accounting_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        )
        
        if not file_path:
            return
        
        if os.path.exists(file_path):
            if not messagebox.askyesno('确认', '文件已存在，是否覆盖？'):
                return
        
        try:
            # 创建新数据库
            conn = sqlite3.connect(file_path)
            cursor = conn.cursor()
            
            # 创建表结构
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
                    UNIQUE(name, type)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    description TEXT NOT NULL,
                    amount REAL NOT NULL,
                    category_id INTEGER,
                    type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
                    notes TEXT,
                    tag TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id)
                )
            ''')
            
            # 插入默认分类
            default_categories = [
                ('工资收入', 'income'),
                ('其他收入', 'income'),
                ('餐饮', 'expense'),
                ('交通', 'expense'),
                ('购物', 'expense'),
                ('娱乐', 'expense'),
                ('医疗', 'expense'),
                ('教育', 'expense'),
                ('住房', 'expense'),
                ('其他支出', 'expense')
            ]
            
            for name, type in default_categories:
                cursor.execute('INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)', (name, type))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo('成功', '新数据库创建成功')
            
            # 询问是否切换到新数据库
            if messagebox.askyesno('切换数据库', '是否切换到新创建的数据库？'):
                self.switch_database(file_path)
        except Exception as e:
            messagebox.showerror('错误', f'创建数据库失败: {str(e)}')
    
    def open_database(self):
        file_path = filedialog.askopenfilename(
            title='选择数据库文件',
            filetypes=[('Database files', '*.db'), ('All files', '*.*')]
        )
        
        if not file_path:
            return
        
        if not os.path.exists(file_path):
            messagebox.showerror('错误', '数据库文件不存在')
            return
        
        try:
            self.switch_database(file_path)
        except Exception as e:
            messagebox.showerror('错误', f'打开数据库失败: {str(e)}')
    
    def switch_database(self, new_db_path):
        try:
            # 关闭当前数据库连接
            # 切换到新数据库
            old_db_path = self.db_path
            self.db_path = new_db_path
            
            # 更新界面显示
            self.current_db_label.config(text=f'当前数据库: {os.path.basename(new_db_path)}')
            
            # 重新初始化数据库
            self.init_database()
            
            # 重新加载数据
            self.load_transactions()
            self.load_categories()
            
            messagebox.showinfo('成功', f'已切换到数据库: {os.path.basename(new_db_path)}')
        except Exception as e:
            messagebox.showerror('错误', f'切换数据库失败: {str(e)}')
    
    def copy_to_database(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning('警告', '请选择要复制的账单')
            return
        
        target_db_path = filedialog.askopenfilename(
            title='选择目标数据库',
            filetypes=[('Database files', '*.db'), ('All files', '*.*')]
        )
        
        if not target_db_path:
            return
        
        if target_db_path == self.db_path:
            messagebox.showwarning('警告', '不能复制到当前数据库')
            return
        
        try:
            # 连接目标数据库
            target_conn = sqlite3.connect(target_db_path)
            target_cursor = target_conn.cursor()
            
            # 获取选中的记录
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            selected_ids = [self.tree.item(item)['values'][0] for item in selected_items]
            
            placeholders = ','.join(['?' for _ in selected_ids])
            cursor.execute(f'''
                SELECT t.*, c.name as category_name
                FROM transactions t
                LEFT JOIN categories c ON t.category_id = c.id
                WHERE t.id IN ({placeholders})
            ''', selected_ids)
            
            records = cursor.fetchall()
            
            copied_count = 0
            error_count = 0
            error_messages = []
            
            for i, record in enumerate(records):
                try:
                    # 检查记录是否有效
                    if len(record) < 9:
                        error_messages.append(f'记录 {i+1}: 字段数量不足')
                        error_count += 1
                        continue
                    
                    # 检查目标数据库中是否存在相同记录
                    target_cursor.execute('''
                        SELECT COUNT(*) FROM transactions 
                        WHERE date = ? AND type = ? AND description = ? AND amount = ?
                    ''', (record[1], record[5], record[2], record[3]))
                    
                    if target_cursor.fetchone()[0] == 0:
                        category_id = None
                        # 如果分类名称不为空，查找或创建分类
                        if record[8]:
                            try:
                                # 首先尝试查找分类（同时匹配名称和类型）
                                target_cursor.execute('SELECT id FROM categories WHERE name = ? AND type = ?', (record[8], record[5]))
                                category_result = target_cursor.fetchone()
                                
                                if not category_result:
                                    # 如果找不到，尝试创建分类
                                    target_cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (record[8], record[5]))
                                    category_id = target_cursor.lastrowid
                                else:
                                    category_id = category_result[0]
                            except sqlite3.IntegrityError as e:
                                # 如果创建分类失败（可能是因为唯一约束），尝试只根据名称查找
                                target_cursor.execute('SELECT id FROM categories WHERE name = ?', (record[8],))
                                category_result = target_cursor.fetchone()
                                if category_result:
                                    category_id = category_result[0]
                                else:
                                    # 如果还是找不到，跳过该记录
                                    error_messages.append(f'记录 {i+1}: 无法创建或查找分类')
                                    error_count += 1
                                    continue
                        
                        # 插入交易记录
                        target_cursor.execute('''
                            INSERT INTO transactions (date, type, amount, category_id, description, notes, tag)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (record[1], record[5], record[3], category_id, record[2], record[6], record[7]))
                        
                        copied_count += 1
                    else:
                        error_messages.append(f'记录 {i+1}: 目标数据库中已存在相同记录')
                        error_count += 1
                except Exception as e:
                    error_messages.append(f'记录 {i+1}: {str(e)}')
                    error_count += 1
                    continue
            
            target_conn.commit()
            target_conn.close()
            conn.close()
            
            # 显示详细错误信息
            if error_messages:
                error_info = '\n'.join(error_messages[:5])  # 只显示前5条错误信息
                if len(error_messages) > 5:
                    error_info += f'\n... 还有 {len(error_messages) - 5} 条错误'
                messagebox.showinfo('详细错误信息', f'处理失败的记录:\n{error_info}')
            
            messagebox.showinfo('成功', f'成功复制 {copied_count} 条记录到目标数据库，{error_count} 条记录处理失败')
        except Exception as e:
            messagebox.showerror('错误', f'复制失败: {str(e)}')
    
    def move_to_database(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning('警告', '请选择要移动的账单')
            return
        
        target_db_path = filedialog.askopenfilename(
            title='选择目标数据库',
            filetypes=[('Database files', '*.db'), ('All files', '*.*')]
        )
        
        if not target_db_path:
            return
        
        if target_db_path == self.db_path:
            messagebox.showwarning('警告', '不能移动到当前数据库')
            return
        
        try:
            # 连接目标数据库
            target_conn = sqlite3.connect(target_db_path)
            target_cursor = target_conn.cursor()
            
            # 获取选中的记录
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            selected_ids = [self.tree.item(item)['values'][0] for item in selected_items]
            
            placeholders = ','.join(['?' for _ in selected_ids])
            cursor.execute(f'''
                SELECT t.*, c.name as category_name
                FROM transactions t
                LEFT JOIN categories c ON t.category_id = c.id
                WHERE t.id IN ({placeholders})
            ''', selected_ids)
            
            records = cursor.fetchall()
            
            moved_count = 0
            error_count = 0
            successfully_moved_ids = []
            error_messages = []
            
            for i, record in enumerate(records):
                try:
                    # 检查记录是否有效
                    if len(record) < 9:
                        error_messages.append(f'记录 {i+1}: 字段数量不足')
                        error_count += 1
                        continue
                    
                    # 检查目标数据库中是否存在相同记录
                    target_cursor.execute('''
                        SELECT COUNT(*) FROM transactions 
                        WHERE date = ? AND type = ? AND description = ? AND amount = ?
                    ''', (record[1], record[5], record[2], record[3]))
                    
                    if target_cursor.fetchone()[0] == 0:
                        category_id = None
                        # 如果分类名称不为空，查找或创建分类
                        if record[8]:
                            try:
                                # 首先尝试查找分类（同时匹配名称和类型）
                                target_cursor.execute('SELECT id FROM categories WHERE name = ? AND type = ?', (record[8], record[5]))
                                category_result = target_cursor.fetchone()
                                
                                if not category_result:
                                    # 如果找不到，尝试创建分类
                                    target_cursor.execute('INSERT INTO categories (name, type) VALUES (?, ?)', (record[8], record[5]))
                                    category_id = target_cursor.lastrowid
                                else:
                                    category_id = category_result[0]
                            except sqlite3.IntegrityError as e:
                                # 如果创建分类失败（可能是因为唯一约束），尝试只根据名称查找
                                target_cursor.execute('SELECT id FROM categories WHERE name = ?', (record[8],))
                                category_result = target_cursor.fetchone()
                                if category_result:
                                    category_id = category_result[0]
                                else:
                                    # 如果还是找不到，跳过该记录
                                    error_messages.append(f'记录 {i+1}: 无法创建或查找分类')
                                    error_count += 1
                                    continue
                        
                        # 插入交易记录
                        target_cursor.execute('''
                            INSERT INTO transactions (date, type, amount, category_id, description, notes, tag)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (record[1], record[5], record[3], category_id, record[2], record[6], record[7]))
                        
                        moved_count += 1
                        successfully_moved_ids.append(selected_ids[i])
                    else:
                        error_messages.append(f'记录 {i+1}: 目标数据库中已存在相同记录')
                        error_count += 1
                except Exception as e:
                    error_messages.append(f'记录 {i+1}: {str(e)}')
                    error_count += 1
                    continue
            
            target_conn.commit()
            target_conn.close()
            
            # 从源数据库删除已成功移动的记录
            if successfully_moved_ids:
                placeholders = ','.join(['?' for _ in successfully_moved_ids])
                cursor.execute(f'DELETE FROM transactions WHERE id IN ({placeholders})', successfully_moved_ids)
                conn.commit()
                conn.close()
                
                # 重新加载交易列表
                self.load_transactions()
            else:
                conn.close()
            
            # 显示详细错误信息
            if error_messages:
                error_info = '\n'.join(error_messages[:5])  # 只显示前5条错误信息
                if len(error_messages) > 5:
                    error_info += f'\n... 还有 {len(error_messages) - 5} 条错误'
                messagebox.showinfo('详细错误信息', f'处理失败的记录:\n{error_info}')
            
            messagebox.showinfo('成功', f'成功移动 {moved_count} 条记录到目标数据库，{error_count} 条记录处理失败')
        except Exception as e:
            messagebox.showerror('错误', f'移动失败: {str(e)}')

if __name__ == '__main__':
    # 使用标准的Tk窗口
    root = tk.Tk()
    root.title("会计记账软件")
    root.geometry("1200x800")
    
    # 手动设置窗口背景颜色为暗绿色
    root.configure(bg='#2d5016')  # 暗绿色背景
    
    app = AccountingApp(root)
    root.mainloop()
