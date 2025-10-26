import pandas as pd
import numpy as np
from Feature import parse_sql_rules, extract_all_features 

def prepare_data(input_file, output_dir):
    rules = parse_sql_rules(input_file)
    features_data = extract_all_features(rules)
    
    df = pd.DataFrame(features_data)
    
    np.random.seed(42) 
    df['label'] = 0
    df.iloc[:32, df.columns.get_loc('label')] = 1
    
    df.drop('label', axis=1).to_csv(f'{output_dir}/X_train.csv', index=False)
    
    df[['label']].to_csv(f'{output_dir}/y_train.csv', index=False)
    
   
    from sklearn.metrics import ndcg_score
    y_true = df['label'].values
    y_score = np.random.rand(len(y_true)) 
    ndcg = ndcg_score([y_true], [y_score], k=32)
    
    return df

if __name__ == "__main__":
    input_file = "/home/sler/sler_data/rules/data/rules-datare.txt" 
    output_dir = "/home/sler/learning/data"  
    df = prepare_data(input_file, output_dir)
