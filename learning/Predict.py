import sys
import pandas as pd
import numpy as np
import lightgbm as lgb
from Feature import parse_template, get_tree_vector, calculate_distance_and_similarity, operator_feature_dict  

def load_model(model_path):
    model = lgb.Booster(model_file=model_path)
    return model

def predict_batch(input_csv, model_path, output_csv):
    model = load_model(model_path)
    
    df = pd.read_csv(input_csv)
    
    predictions = []
    for idx, row in df.iterrows():
        source = row['source_template']
        target = row['target_template']
        
        source_tree = parse_template(source)
        target_tree = parse_template(target)
        v_source = get_tree_vector(source_tree)
        v_target = get_tree_vector(target_tree)
        dist_l2, cos_sim = calculate_distance_and_similarity(v_source, v_target)
        
        source_main_op = source_tree.op
        target_main_op = target_tree.op
        source_expr = np.zeros(7)
        target_expr = np.zeros(7)
        if source_main_op in operator_feature_dict:
            source_expr = np.array(list(operator_feature_dict[source_main_op].values()))
        if target_main_op in operator_feature_dict:
            target_expr = np.array(list(operator_feature_dict[target_main_op].values()))
        
        expr_features = (source_expr + target_expr) / 2
        
        feature_vector = np.concatenate([[dist_l2, cos_sim], expr_features]).reshape(1, -1)
        score = model.predict(feature_vector)[0]
        
        predictions.append({'rule_id': idx, 'score': score})
        
        if (idx + 1) % 1000 == 0:
            print(f"Processed {idx + 1} / {len(df)} rules...")
    
    pd.DataFrame(predictions).to_csv(output_csv, index=False)

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python Predict.py <input_csv> <model_path> <output_csv>")
        sys.exit(1)
    input_csv = sys.argv[1]
    model_path = sys.argv[2]
    output_csv = sys.argv[3]
    predict_batch(input_csv, model_path, output_csv)
