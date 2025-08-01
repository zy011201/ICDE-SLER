import sqlite3
import os
import re

# 配置
QUERY_DIR = '/home/zy/queries'  # 替换为你的 TPC-DS 查询文件目录，例如 /home/user/tpc-ds/queries
DB_PATH = '/home/zy/sler/sler_data/sler.db'  # 替换为你的 SQLite 数据库文件路径
TABLE_NAME = 'tpc_ds'

def make_mysql_compatible(sql):
    # 移除注释（/* ... */ 和 --）
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
    sql = re.sub(r'--.*?\n', '', sql)
    
    # 替换 TOP N 为 LIMIT N
    sql = re.sub(r'\bTOP\s+(\d+)\b', r'LIMIT \1', sql, flags=re.IGNORECASE)
    
    # 替换 || 为 CONCAT
    sql = re.sub(r'\|\|', 'CONCAT', sql)
    
    # 替换日期运算为 MySQL 的 DATE_SUB（尽管时间范围会移除，保留以防其他日期操作）
    sql = re.sub(r"date\s*-\s*interval\s*'(\d+)\s*day'", r"DATE_SUB(date, INTERVAL \1 DAY)", sql, flags=re.IGNORECASE)
    
    # 移除 ROLLUP
    sql = re.sub(r'\bROLLUP\b\((.*?)\)', r'GROUP BY \1', sql, flags=re.IGNORECASE)
    
    # 移除时间范围条件
    # 删除 d_year = NNNN 或 d_year IN (NNNN, ...)
    sql = re.sub(r'\bWHERE\s+.*?\bd_year\s*=\s*\d+\b', 'WHERE 1=1', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bAND\s+.*?\bd_year\s*=\s*\d+\b', '', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bWHERE\s+.*?\bd_year\s*IN\s*\(\s*\d+(?:\s*,\s*\d+)*\s*\)', 'WHERE 1=1', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bAND\s+.*?\bd_year\s*IN\s*\(\s*\d+(?:\s*,\s*\d+)*\s*\)', '', sql, flags=re.IGNORECASE)
    
    # 删除 d_date BETWEEN 'YYYY-MM-DD' AND 'YYYY-MM-DD'
    sql = re.sub(r'\bd_date\s+BETWEEN\s*''\d{4}-\d{2}-\d{2}''\s+AND\s+''\d{4}-\d{2}-\d{2}''', '1=1', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bAND\s+.*?\bd_date\s+BETWEEN\s*''\d{4}-\d{2}-\d{2}''\s+AND\s+''\d{4}-\d{2}-\d{2}''', '', sql, flags=re.IGNORECASE)
    
    # 删除 d_month_seq BETWEEN NNN AND NNN
    sql = re.sub(r'\bd_month_seq\s+BETWEEN\s+\d+\s+AND\s+\d+', '1=1', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bAND\s+.*?\bd_month_seq\s+BETWEEN\s+\d+\s+AND\s+\d+', '', sql, flags=re.IGNORECASE)
    
    # 删除 d_moy = N 或 d_moy IN (N, ...)
    sql = re.sub(r'\bd_moy\s*=\s*\d+\b', '1=1', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bAND\s+.*?\bd_moy\s*=\s*\d+\b', '', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bd_moy\s*IN\s*\(\s*\d+(?:\s*,\s*\d+)*\s*\)', '1=1', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bAND\s+.*?\bd_moy\s*IN\s*\(\s*\d+(?:\s*,\s*\d+)*\s*\)', '', sql, flags=re.IGNORECASE)
    
    # 移除 WITH 子句
    def replace_cte(match):
        cte_body = match.group(1)
        main_query = match.group(2)
        # 提取 CTE 名称和内容
        cte_parts = re.findall(r'(\w+)\s+AS\s*\((.*?)\)(?=\s*,\s*\w+\s+AS|\s*SELECT|$)', cte_body, re.DOTALL)
        # 将 CTE 替换为子查询
        for cte_name, cte_sql in cte_parts:
            # 将 CTE 引用替换为子查询
            main_query = re.sub(r'\b' + cte_name + r'\b', f'({cte_sql.strip()})', main_query)
        return main_query
    
    sql = re.sub(r'WITH\s+(.+?)\s+(SELECT.*?)$', replace_cte, sql, flags=re.DOTALL | re.IGNORECASE)
    
    # 清理多余的 WHERE 1=1
    sql = re.sub(r'\bWHERE\s+1=1\s+AND\b', 'WHERE', sql, flags=re.IGNORECASE)
    sql = re.sub(r'\bWHERE\s+1=1\b', '', sql, flags=re.IGNORECASE)
    
    # 单行化，去除多余换行和空格
    sql = ' '.join(sql.split())
    
    # 转义单引号
    sql = sql.replace("'", "''")
    
    return sql

# 连接 SQLite 数据库
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 创建 tpc_ds 表（如果不存在）
cursor.execute('''
CREATE TABLE IF NOT EXISTS tpc_ds (
    stmt_app_name VARCHAR(30),
    stmt_id INTEGER,
    stmt_raw_sql TEXT,
    stmt_trace TEXT,
    PRIMARY KEY (stmt_app_name, stmt_id)
)
''')

# 插入 99 个 TPC-DS 查询
for i in range(1, 100):
    query_file = os.path.join(QUERY_DIR, f'query_{i}.sql')
    if not os.path.exists(query_file):
        print(f"警告：查询文件 {query_file} 不存在，跳过")
        continue
    
    # 读取查询文件
    with open(query_file, 'r', encoding='utf-8') as f:
        query = f.read().strip()
    
    # 移除 USE 和 SET 语句
    query = re.sub(r'USE\s+\w+;', '', query, flags=re.IGNORECASE)
    query = re.sub(r'SET\s+[^;]+;', '', query, flags=re.IGNORECASE)
    
    # 调整为 MySQL 兼容并移除 WITH 和时间范围
    query = make_mysql_compatible(query)
    
    # 构造插入语句
    insert_sql = f"""
    INSERT INTO {TABLE_NAME} (stmt_app_name, stmt_id, stmt_raw_sql, stmt_trace)
    VALUES ('tpcds', {i}, '{query}', '')
    """
    
    try:
        cursor.execute(insert_sql)
        print(f"成功插入查询 {i}")
    except sqlite3.Error as e:
        print(f"插入查询 {i} 失败: {e}")
        continue

# 提交事务
conn.commit()

# 验证插入
cursor.execute(f'SELECT COUNT(*) FROM {TABLE_NAME} WHERE stmt_app_name = ?', ('tpcds',))
count = cursor.fetchone()[0]
print(f"成功插入 {count} 个 TPC-DS 查询")

# 关闭连接
conn.close()