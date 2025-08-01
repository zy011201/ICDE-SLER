import lightgbm as lgb
import pandas as pd
from Feature import extract_all_features, parse_sql_rules

def predict_and_sort(test_file, model_path, output_path, top_n=2000):
    """
    对测试规则预测排序，输出前 top_n 条规则编号
    """
    # 加载测试数据
    if test_file.endswith('.txt'):
        rules = parse_sql_rules(test_file)
        features = extract_all_features(rules)
        test_df = pd.DataFrame(features)
    else:
        test_df = pd.read_csv(test_file)
    
    # 加载模型并预测
    model = lgb.Booster(model_file=model_path)
    scores = model.predict(test_df.drop(columns=['group'], errors='ignore'))
    
    # 按得分排序
    sorted_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    rule_numbers = [i + 1 for i in sorted_indices[:top_n]]  # 规则编号从 1 开始
    
    # 输出到文件
    with open(output_path, 'w') as f:
        for num in rule_numbers:
            f.write(f"{num}\n")
    print(f"前 {top_n} 条规则编号已保存至 {output_path}")

def main():
    test_file = "new_rules.txt"  # 替换为测试规则文件路径
    model_path = "model.pkl"
    output_path = "output.txt"
    top_n = 2000  # 可调整输出数量
    predict_and_sort(test_file, model_path, output_path, top_n)

if __name__ == "__main__":
    main()