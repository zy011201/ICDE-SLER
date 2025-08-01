import pandas as pd
from Feature import parse_sql_rules, extract_all_features

def prepare_data(input_file, output_dir):
    # 加载规则并提取特征
    rules = parse_sql_rules(input_file)
    features_data = extract_all_features(rules)
    df = pd.DataFrame(features_data)
    
    # 二值标签：前 32 条为 1，其余为 0
    df['label'] = 0
    df.iloc[:32, df.columns.get_loc('label')] = 1
    
    # 保存
    df.to_csv(f'{output_dir}/X_train.csv', index=False)
    df[['label']].to_csv(f'{output_dir}/y_train.csv', index=False)
    
    return df

if __name__ == "__main__":
    input_file = "/home/zy/sler/sler_data/rules/data/rules-datare.txt"  # 绝对路径
    output_dir = "/home/zy/sler/python/data"  # 绝对路径，确保有写权限
    prepare_data(input_file, output_dir)


