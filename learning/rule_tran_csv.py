import csv

# 输入文件路径
input_file = '/home/zy/sler/sler_data/rules/4nRulestrande.txt'
output_file = '/home/zy/sler/sler_data/rules/6t4n.csv'


# 读取文本文件并处理数据
with open(input_file, 'r') as txt_file:
    lines = txt_file.readlines()

# 打开 CSV 文件准备写入数据
with open(output_file, 'w', newline='') as csv_file:
    writer = csv.writer(csv_file)
    
    # 写入表头
    writer.writerow(['rule_number', 'src', 'dest', 'cons'])

    # 用来存储有效行（去除空白行）
    filtered_lines = [line.strip() for line in lines if line.strip()]

    # 遍历每四行数据，分别为 rule_number, src, dest, cons
    for i in range(0, len(filtered_lines), 4):
        # 确保不超出范围
        if i + 3 < len(filtered_lines):
            rule_number = filtered_lines[i]  # 规则编号
            src = filtered_lines[i + 1]      # src 节点
            dest = filtered_lines[i + 2]     # dest 节点
            cons = filtered_lines[i + 3]     # cons 约束条件
            
            # 写入 CSV 行
            writer.writerow([rule_number, src, dest, cons])
