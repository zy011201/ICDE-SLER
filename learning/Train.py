import lightgbm as lgb
import pandas as pd
import numpy as np
import os
from sklearn.metrics import ndcg_score

def train_model(train_file, y_train_file, model_path):
    features = ['dist_l2', 'cos_sim', 'expr_length', 'sum_count', 'times_count', 
                'neg_count', 'bracket_count', 'var_count', 'complexity']
    
    X_train = pd.read_csv(train_file)[features]
    y_train = pd.read_csv(y_train_file)['label']
    
    print(f"X_train shape: {X_train.shape} ((9, {len(y_train)}))")
    print(f"Features: {features}")
    print(f"X_train head:\n{X_train.head()}")
    print(f"y_train unique values: {np.unique(y_train, return_counts=True)}") 
    
    group = [len(X_train)]  
    train_data = lgb.Dataset(X_train, label=y_train, group=group)
    
    params = {
        'objective': 'lambdarank',
        'metric': 'ndcg',
        'ndcg_at': [32],
        'learning_rate': 0.1,
        'num_leaves': 63, 
        'min_data_in_leaf': 10, 
        'verbose': -1 
    }
    
    model = lgb.train(params, train_data, num_boost_round=100, valid_sets=[train_data], 
                      callbacks=[lgb.early_stopping(stopping_rounds=20, verbose=True)])
    
    model_dir = os.path.dirname(model_path)
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
    
    model.save_model(model_path)
    
    scores = model.predict(X_train)
    ndcg = ndcg_score([y_train], [scores], k=32)
    
    importance = model.feature_importance(importance_type='gain')
    feature_importance = pd.DataFrame({'feature': features, 'importance': importance})
    print("Feature Importance (sorted descending):")
    print(feature_importance.sort_values('importance', ascending=False))
    
    return model

if __name__ == "__main__":
    train_file = "/home/sler/learning/data/X_train.csv"
    y_train_file = "/home/sler/learning/data/y_train.csv"
    model_path = "/home/sler/learning/model/model.pkl"  
    model = train_model(train_file, y_train_file, model_path)
