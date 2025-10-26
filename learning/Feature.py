import torch
import torch.nn as nn
import torch.nn.functional as F
import re
import numpy as np
import pandas as pd 
from TreeConvolution.tcnn import BinaryTreeConv, TreeActivation, TreeLayerNorm, DynamicPooling
from TreeConvolution.util import prepare_trees

OPERATORS = ['Input', 'Proj', 'Proj*', 'Filter', 'InnerJoin', 'LeftJoin', 'RightJoin', 'InSubFilter']
NUM_OPERATORS = len(OPERATORS)
OP_TO_INDEX = {op: i for i, op in enumerate(OPERATORS)}

TABLE_OPERATORS = ['Input', 'Proj', 'Sel', 'InSubSel', 'InSub', 'LJoin', 'RJoin', 'Dedup']
operator_data = {
    'Table_Op': TABLE_OPERATORS,
    'Expression': [
        r"f(t) := r(t)",
        r"f(t) := \sum_{t'} f(t') \times [t = a(t')]",
        r"f(t) := f(t) \times [p(a(t))]",
        r"f(t) := f(t) \times [f'(a(t))] \times \neg (\text{IsNull}(a(t)))",
        r"f(t) := \sum_{t'} (t' = t - r \times f(t) \times f'(r) \times [a(t) = a'(r)])",
        r"f(t) := (\text{JoinExp}) + \sum_{t'} (t' = t - r \times f(t) \times [\text{IsNull}(r)] \times \neg (\sum_{r'} f'(r') \times [a'(r) = a'(r')] \times \neg (\text{IsNull}(a'(r)))))",
        r"f(t) := \neg (\sum_{r'} f'(r') \times [a'(r) = a'(r')] \times \neg (\text{IsNull}(a'(r))))) \times \text{Join} \neg (\sum_{r'} f'(r') \times [a'(r) = a'(r')] \times \neg (\text{IsNull}(a'(r)))))",
        r"f(t) := |f(t)|"
    ]
}
df_operators = pd.DataFrame(operator_data)

def extract_string_features(expr):
    length = len(expr)
    sum_count = expr.count(r'\sum')
    times_count = expr.count(r'\times')
    neg_count = expr.count(r'\neg')
    bracket_count = expr.count('[') + expr.count(']') 
    var_count_raw = expr.count('t') + expr.count('r') + expr.count('f') + expr.count('a')  
    null_count = expr.count('<null')  
    threshold = 2  
    var_count = max(var_count_raw, null_count) if var_count_raw < threshold else var_count_raw
    complexity = sum_count + times_count + neg_count + bracket_count  
    return {
        'expr_length': length,
        'sum_count': sum_count,
        'times_count': times_count,
        'neg_count': neg_count,
        'bracket_count': bracket_count,
        'var_count': var_count,
        'complexity': complexity
    }

table_features = df_operators['Expression'].apply(extract_string_features)
df_operators = pd.concat([df_operators, pd.DataFrame(table_features.tolist())], axis=1)

OP_MAPPING = {
    'Input': 'Input',
    'Proj': 'Proj', 
    'Sel': 'Filter',
    'InSubSel': 'InSubFilter',
    'InSub': 'InnerJoin', 
    'LJoin': 'LeftJoin',
    'RJoin': 'RightJoin',
    'Dedup': 'Proj*'  
}

operator_feature_dict = {}
for table_op in TABLE_OPERATORS:
    code_op = OP_MAPPING.get(table_op, table_op) 
    if code_op in operator_feature_dict:
        continue 
    features = df_operators[df_operators['Table_Op'] == table_op].iloc[0][['expr_length', 'sum_count', 'times_count', 
                                                                         'neg_count', 'bracket_count', 'var_count', 'complexity']].to_dict()
    operator_feature_dict[code_op] = features

print("Mapped Operator Features:")
for code_op, feats in operator_feature_dict.items():
    print(f"{code_op}: {feats}")

class TreeNode:
    def __init__(self, op, children=None):
        self.op = op
        self.children = children if children is not None else []
        self.index = -1

NUM_EXPR_FEATURES = 7  # expr_length, sum_count, times_count, neg_count, bracket_count, var_count, complexity
class TBCNN(nn.Module):
    def __init__(self, in_channels=NUM_OPERATORS + NUM_EXPR_FEATURES, hidden_channels=50, out_channels=100):
        super(TBCNN, self).__init__()
        self.conv1 = BinaryTreeConv(in_channels, hidden_channels)
        self.norm1 = TreeLayerNorm()
        self.act1 = TreeActivation(nn.ReLU())
        self.conv2 = BinaryTreeConv(hidden_channels, hidden_channels // 2)
        self.norm2 = TreeLayerNorm()
        self.act2 = TreeActivation(nn.ReLU())
        self.conv3 = BinaryTreeConv(hidden_channels // 2, out_channels)
        self.norm3 = TreeLayerNorm()
        self.act3 = TreeActivation(nn.ReLU())
        self.pool = DynamicPooling()

    def forward(self, flat_data):
        x = self.conv1(flat_data)
        x = self.norm1(x)
        x = self.act1(x)
        x = self.conv2(x)
        x = self.norm2(x)
        x = self.act2(x)
        x = self.conv3(x)
        x = self.norm3(x)
        x = self.act3(x)
        return self.pool(x)

def parse_sql_rules(file_path):
    rules = []
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                parts = line.split('|')
                if len(parts) != 3:
                    raise ValueError(f"Invalid rule format: {line}")
                source_template, target_template, constraints = parts
                z3_match = re.search(r'# Z3 asserts: (\d+), callCount: (\d+)', constraints)
                if z3_match:
                    z3_asserts = int(z3_match.group(1))
                    z3_callcount = int(z3_match.group(2))
                    constraints = constraints[:z3_match.start()].strip()
                else:
                    z3_asserts, z3_callcount = 0, 0
                rules.append({
                    'rule_number': len(rules) + 1,
                    'source_template': source_template.strip(),
                    'target_template': target_template.strip(),
                    'constraints': constraints,
                    'z3_asserts': z3_asserts,
                    'z3_callcount': z3_callcount
                })
    return rules

def parse_template(s):
    s = s.strip()
    op_end = s.find('<')
    if op_end == -1:
        op_end = s.find('(')
    if op_end == -1:
        return TreeNode(s.strip())
    op = s[:op_end].strip()
    start = s.find('(')
    if start == -1:
        return TreeNode(op)
    count = 1
    end = start + 1
    while count > 0 and end < len(s):
        if s[end] == '(':
            count += 1
        elif s[end] == ')':
            count -= 1
        end += 1
    if count != 0:
        raise ValueError(f"Mismatched parentheses in {s}")
    child_str = s[start + 1:end - 1].strip()
    child_list = []
    level = 0
    current = ''
    for char in child_str:
        if char == ',' and level == 0:
            if current:
                child_list.append(current.strip())
                current = ''
        else:
            current += char
            if char == '(':
                level += 1
            elif char == ')':
                level -= 1
    if current:
        child_list.append(current.strip())
    children = [parse_template(child) for child in child_list]
    return TreeNode(op, children)

def tree_to_data(tree):
    def transformer(node):
        vec = np.zeros(NUM_OPERATORS)
        op_index = OP_TO_INDEX.get(node.op, 0)
        vec[op_index] = 1
        
        if node.op in operator_feature_dict:
            op_features = operator_feature_dict[node.op]
            expr_vec = np.array([
                op_features['expr_length'],
                op_features['sum_count'],
                op_features['times_count'],
                op_features['neg_count'],
                op_features['bracket_count'],
                op_features['var_count'],
                op_features['complexity']
            ])
        else:
            expr_vec = np.zeros(NUM_EXPR_FEATURES) 
        
        full_vec = np.concatenate([vec, expr_vec])
        return full_vec

    def left_child(node):
        return node.children[0] if len(node.children) > 0 else None

    def right_child(node):
        if len(node.children) > 1:
            return node.children[1]
        elif len(node.children) == 1:
            return TreeNode("Dummy")
        return None

    flat_data = prepare_trees([tree], transformer, left_child, right_child)
    return flat_data

def get_tree_vector(tree):
    flat_data = tree_to_data(tree)
    model = TBCNN(in_channels=NUM_OPERATORS + NUM_EXPR_FEATURES)  
    with torch.no_grad():
        vector = model(flat_data)
    return vector[0] 

def calculate_distance_and_similarity(v1, v2):
    dist_l2 = torch.norm(v1 - v2).item()
    cos_sim = F.cosine_similarity(v1.unsqueeze(0), v2.unsqueeze(0), dim=1).item()
    return dist_l2, cos_sim

def extract_features(rule):
    source_tree = parse_template(rule['source_template'])
    target_tree = parse_template(rule['target_template'])
    v_source = get_tree_vector(source_tree)
    v_target = get_tree_vector(target_tree)
    dist_l2, cos_sim = calculate_distance_and_similarity(v_source, v_target)
    
    source_main_op = source_tree.op
    target_main_op = target_tree.op
    source_expr_sum = np.zeros(NUM_EXPR_FEATURES)
    target_expr_sum = np.zeros(NUM_EXPR_FEATURES)
    if source_main_op in operator_feature_dict:
        source_expr_sum = np.array([operator_feature_dict[source_main_op][key] for key in ['expr_length', 'sum_count', 'times_count', 'neg_count', 'bracket_count', 'var_count', 'complexity']])
    if target_main_op in operator_feature_dict:
        target_expr_sum = np.array([operator_feature_dict[target_main_op][key] for key in ['expr_length', 'sum_count', 'times_count', 'neg_count', 'bracket_count', 'var_count', 'complexity']])
    
    expr_sum = (source_expr_sum + target_expr_sum) / 2
    
    features = {
        'dist_l2': dist_l2,
        'cos_sim': cos_sim,
        'expr_length': expr_sum[0],
        'sum_count': expr_sum[1],
        'times_count': expr_sum[2],
        'neg_count': expr_sum[3],
        'bracket_count': expr_sum[4],
        'var_count': expr_sum[5],
        'complexity': expr_sum[6]
    }
    return features

def extract_all_features(rules):
    return [extract_features(rule) for rule in rules]
