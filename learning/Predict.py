import lightgbm as lgb
import pandas as pd
import numpy as np
from Feature import extract_all_features, parse_sql_rules
from sklearn.metrics import ndcg_score
import os
from datetime import datetime

def predict_and_sort(test_file, train_file, model_path, output_path, top_n=2000, end_n=2000, y_path=None):
    """
    对测试规则预测排序，输出与前 32 条正样本特征最接近的前 top_n 条规则编号和对应规则，
    以及倒数后 end_n 条规则编号和对应规则
    """
    # 特征列表（与训练模型一致）
    features = ['dist_l2', 'cos_sim', 'has_AttrsSub', 'has_Unique', 'has_NotNull', 
                'has_Reference', 'z3_asserts', 'z3_callcount']
    
    # 加载训练数据（前 32 条正样本）
    train_df = pd.read_csv(train_file)
    train_top_32 = train_df.head(32)[features]
    print(f"训练集前 32 条正样本特征分布:\n{train_top_32.describe()}")
    
    # 加载测试数据
    if test_file.endswith('.txt'):
        rules = parse_sql_rules(test_file)
        features_data = extract_all_features(rules)
        test_df = pd.DataFrame(features_data)
    else:
        test_df = pd.read_csv(test_file)
    
    # 添加 has_AttrsSub（如果缺失）
    if 'has_AttrsSub' not in test_df.columns:
        test_df['has_AttrsSub'] = 1.0  # 训练数据中 has_AttrsSub 均为 1.0
        print("警告: 测试数据缺少 has_AttrsSub，已添加默认值 1.0")
    
    # 确保特征一致
    missing_features = [f for f in features if f not in test_df.columns]
    if missing_features:
        raise ValueError(f"测试数据缺少特征: {missing_features}")
    X = test_df[features]
    
    # 打印测试集特征分布
    print(f"测试集特征分布:\n{X.describe()}")
    
    # 加载模型并预测
    model = lgb.Booster(model_file=model_path)
    scores = model.predict(X)
    
    # 按得分排序
    total_rules = len(scores)
    sorted_indices = np.argsort(scores)[::-1]
    top_indices = sorted_indices[:top_n]  # 前 top_n 条
    end_indices = sorted_indices[-end_n:] if total_rules >= end_n else sorted_indices[total_rules - end_n:]  # 倒数后 end_n 条
    rule_numbers = [i + 1 for i in top_indices]  # 前 top_n 规则编号从 1 开始
    end_rule_numbers = [i + 1 for i in end_indices]  # 倒数后 end_n 规则编号从 1 开始
    
    # 保存规则编号（output.txt）
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        for num in rule_numbers:
            f.write(f"{num}\n")
    print(f"前 {top_n} 条规则编号已保存至 {output_path}")
    
    # 保存单独的索引文件（indices.txt）
    indices_path = os.path.join(os.path.dirname(output_path), 'indices.txt')
    with open(indices_path, 'w') as f:
        for num in rule_numbers:
            f.write(f"{num}\n")
    print(f"索引已保存至 {indices_path}")
    
    # 保存对应规则（rules.txt）
    rules_path = os.path.join(os.path.dirname(output_path), 'rules.txt')
    with open(test_file, 'r') as f:
        test_rules = f.readlines()
    with open(rules_path, 'w') as f:
        for idx in top_indices:
            if idx < len(test_rules):
                f.write(test_rules[idx].strip() + '\n')
            else:
                print(f"警告: 索引 {idx + 1} 超出 {test_file} 行数")
    print(f"前 {top_n} 条对应规则已保存至 {rules_path}")
    
    # 保存倒数后 end_n 条规则（rules_end.txt）
    end_rules_path = os.path.join(os.path.dirname(output_path), 'rules_end.txt')
    with open(end_rules_path, 'w') as f:
        for idx in end_indices:
            if idx < len(test_rules):
                f.write(test_rules[idx].strip() + '\n')
            else:
                print(f"警告: 索引 {idx + 1} 超出 {test_file} 行数")
    print(f"倒数后 {end_n} 条对应规则已保存至 {end_rules_path}")
    
    # 保存详细结果（特征、分数、编号）
    detailed_output = test_df.iloc[top_indices].copy()
    detailed_output['score'] = scores[top_indices]
    detailed_output['rule_number'] = rule_numbers
    detailed_output_path = output_path.replace('.txt', '_details.csv')
    detailed_output.to_csv(detailed_output_path, index=False)
    print(f"前 {top_n} 条详细结果已保存至 {detailed_output_path}")
    
    # 对比预测结果与正样本的特征分布
    top_n_df = detailed_output[features]
    print(f"预测前 {top_n} 条特征分布:\n{top_n_df.describe()}")
    
    # 可选：计算 NDCG@32（如果提供 y_path 且文件存在）
    if y_path and os.path.exists(y_path):
        y_test = pd.read_csv(y_path)['label'].values
        if len(y_test) != len(scores):
            raise ValueError("测试标签和预测分数的长度不匹配")
        ndcg = ndcg_score([y_test], [scores], k=32)
        print(f"测试集 NDCG@32: {ndcg}")
    else:
        print("未提供 y_test.csv 或文件不存在，跳过 NDCG@32 计算")
    
    return rule_numbers, detailed_output

def main():
    timeStamp = datetime.now().strftime("%m%d%H%M")
    test_file = "/home/zy/sler/sler_data/rules/tarin/5nRules-re.txt"  # 测试规则文件
    train_file = "/home/zy/sler/python/data/X_train.csv"  # 训练数据
    model_path = "/home/zy/sler/python/modela/model.pkl"  # 模型路径
    output_path = "/home/zy/sler/sler_data/rules/tarin_{timeStamp}/output.txt"
    top_n = 2000  # 输出前 2000 条
    end_n = 2000  # 输出倒数后 2000 条
    y_path = None  # 默认不使用 y_test.csv
    
    # 检查测试文件
    if not os.path.exists(test_file):
        print(f"测试文件 {test_file} 不存在，使用训练数据测试")
        test_file = train_file
        y_path = "/home/zy/sler/python/data/y_train.csv" if os.path.exists("/home/zy/sler/python/data/y_train.csv") else None
    
    predict_and_sort(test_file, train_file, model_path, output_path, top_n, end_n, y_path)

if __name__ == "__main__":
    main()