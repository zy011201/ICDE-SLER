def process_text(input_file, output_file):
    # 创建一个字典存储数字及其对应的三行文本
    text_dict = {}
    delete_texts = set()  # 存储已删除的三行文本
    delete_numbers = []   # 存储需要删除的规则编号

    # 读取输入文件的每一行
    with open(input_file, 'r') as file:
        lines = file.readlines()

    # 遍历每一行
    i = 0
    while i < len(lines):
        # 检查当前行是否为数字
        if lines[i].strip().isdigit():
            # 将数字作为键,后面三行作为值存储在字典中
            rule_number = int(lines[i].strip())
            rule_text = [lines[i+1].strip(), lines[i+2].strip(), lines[i+3].strip()]
            text_dict[rule_number] = rule_text
            # 跳过后面三行
            i += 4
        else:
            i += 1

    # 查找并标记删除重复的三行文本
    seen_texts = set()  # 记录已经出现的三行文本
    for num, text in text_dict.items():
        if tuple(text) in seen_texts:
            # 如果该三行文本已经出现过，标记删除该规则
            delete_numbers.append(num)
        else:
            # 如果该三行文本是第一次出现，加入 seen_texts
            seen_texts.add(tuple(text))

    # 打开输出文件
    with open(output_file, 'w') as file:
        # 遍历字典中的所有规则
        for num, text in text_dict.items():
            # 如果该三行文本不在删除的列表中
            if num not in delete_numbers:
                # 将规则编号和对应的三行文本写入输出文件
                file.write(f"{num}\n{text[0]}\n{text[1]}\n{text[2]}\n\n")

    # 输出删除的数字
    print("删除的数字:", ', '.join(map(str, delete_numbers)))
    print(f"总共删除了 {len(delete_numbers)} 个规则。")


# Call the function to process the text
process_text('/home/zy/sler/sler_data/rules/4nRulestran.txt', '/home/zy/sler/sler_data/rules/4nRulestrande.txt')