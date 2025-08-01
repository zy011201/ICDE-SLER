import pandas as pd
import numpy as np
from Feature import extract_all_features, parse_sql_rules
import os

def compute_similarity_scores(features):
    """
    使用已提取的 cos_sim 作为标签，前 32 条为正样本
    """
    labels = []
    for i, f in enumerate(features):
        if i < 32:
            labels.append(1.0)  # 正样本标签为 1
        else:
            labels.append(f['cos_sim'])  # 使用已有的 cos_sim
    return labels

def prepare_data(input_file, output_dir):
    """
    准备训练数据，生成特征和相似度标签
    """
    # 解析规则并提取特征
    rules = parse_sql_rules(input_file)
    print("Rules sample:", rules[:2])  # 调试：打印前两条规则
    if len(rules) < 1000:
        raise ValueError(f"输入规则数量不足 1000 条，仅有 {len(rules)} 条")
    features = extract_all_features(rules)
    print("Feature keys:", features[0].keys())  # 调试：打印特征键
    print("Features sample:", features[:2])  # 调试：打印前两条特征
    
    # 计算相似度标签
    labels = compute_similarity_scores(features)
    
    # 创建 DataFrame
    df = pd.DataFrame(features)
    df['label'] = labels
    df['group'] = len(features)  # 所有规则视为一个组
    
    # 保存训练集
    train_df = df
    os.makedirs(output_dir, exist_ok=True)
    train_df.to_csv(f'{output_dir}/X_train.csv', index=False)
    train_df[['label']].to_csv(f'{output_dir}/y_train.csv', index=False)
    
    return train_df

def main():
    input_file = "/home/zy/sler/sler_data/rules/data/rules-datare.txt"  # 绝对路径
    output_dir = "/home/zy/sler/python/data"  # 绝对路径，确保有写权限
    train_df = prepare_data(input_file, output_dir)
    print(f"训练集大小: {train_df.shape}")
    print(f"前 5 条规则的标签: {train_df['label'].head().tolist()}")
    print(f"标签分布:\n{train_df['label'].describe()}")

if __name__ == "__main__":
    main()