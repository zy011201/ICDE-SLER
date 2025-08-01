import os
import re

def process_file(input_path, output_path):
    """处理单个文件，删除每行 # 后面的内容"""
    try:
        with open(input_path, 'r', encoding='utf-8') as infile:
            lines = infile.readlines()
    except FileNotFoundError:
        print(f"Error: Input file {input_path} not found.")
        return
    
    # 处理每行，删除 # 及后面的内容
    processed_lines = []
    for line in lines:
        # 使用正则表达式匹配 # 及后面内容
        processed_line = re.split(r'\s*#', line)[0].rstrip()
        if processed_line:  # 忽略空行
            processed_lines.append(processed_line)
    
    # 确保输出目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # 写入新文件
    try:
        with open(output_path, 'w', encoding='utf-8') as outfile:
            outfile.write('\n'.join(processed_lines) + '\n')
        print(f"Output written to {output_path}")
    except Exception as e:
        print(f"Error writing to {output_path}: {e}")


if __name__ == "__main__":
    # 输入和输出文件夹
    input_file = "/home/zy/sler/sler_data/rules/rules.txt"  # 替换为你的输入文件夹路径
    output_file = "/home/zy/sler/sler_data/rules/rewriterules/rules.txt"  # 替换为你的输出文件夹路径
    
    print(f"Processing {input_file} -> {output_file}")
    process_file(input_file, output_file)
    print("Processing complete.")