import lightgbm as lgb
import pandas as pd
import numpy as np
from sklearn.metrics import ndcg_score

def train_model(train_file, y_train_file, model_path):
    # 特征列表
    features = ['dist_l2', 'cos_sim', 'has_AttrsSub', 'has_Unique', 'has_NotNull', 
                'has_Reference', 'z3_asserts', 'z3_callcount']
    
    # 加载数据
    X_train = pd.read_csv(train_file)[features]
    y_train = pd.read_csv(y_train_file)['label']
    
    # 创建数据集，添加分组信息（单一查询）
    group = [len(X_train)]  # 所有样本属于同一查询
    train_data = lgb.Dataset(X_train, label=y_train, group=group)
    
    # 训练参数
    params = {
        'objective': 'lambdarank',
        'metric': 'ndcg',
        'ndcg_at': [32],
        'learning_rate': 0.1,
        'num_leaves': 31,
        'min_data_in_leaf': 20
    }
    
    # 训练模型
    model = lgb.train(params, train_data, num_boost_round=100)
    
    # 保存模型
    model.save_model(model_path)
    
    # 评估
    scores = model.predict(X_train)
    ndcg = ndcg_score([y_train], [scores], k=32)
    print(f"训练集 NDCG@32: {ndcg}")
    
    return model

if __name__ == "__main__":
    train_file = "/home/zy/sler/python/data/X_train.csv"
    y_train_file = "/home/zy/sler/python/data/y_train.csv"
    model_path = "/home/zy/sler/python/modelc/model.pkl"
    train_model(train_file, y_train_file, model_path)
