import torch
import torch.nn as nn
import torch.nn.functional as F
import re
import numpy as np
from TreeConvolution.tcnn import BinaryTreeConv, TreeActivation, TreeLayerNorm, DynamicPooling
from TreeConvolution.util import prepare_trees

# 定义操作符
OPERATORS = ['Input', 'Proj', 'Proj*', 'Filter', 'InnerJoin', 'LeftJoin', 'InSubFilter']
NUM_OPERATORS = len(OPERATORS)
OP_TO_INDEX = {op: i for i, op in enumerate(OPERATORS)}
CONSTRAINT_TYPES = ['AttrsSub', 'Unique', 'NotNull', 'Reference']

# 定义树节点类
class TreeNode:
    def __init__(self, op, children=None):
        self.op = op
        self.children = children if children is not None else []
        self.index = -1

# 定义新的 TBCNN 类
class TBCNN(nn.Module):
    def __init__(self, in_channels=NUM_OPERATORS, hidden_channels=50, out_channels=100):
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

# 从文件中解析 SQL 规则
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

# 将模板字符串解析为树节点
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

# 将树转换为 TCNN 所需的数据（严格二叉树）
def tree_to_data(tree):
    def transformer(node):
        vec = np.zeros(NUM_OPERATORS)
        op_index = OP_TO_INDEX.get(node.op, 0)
        vec[op_index] = 1
        return vec

    def left_child(node):
        return node.children[0] if len(node.children) > 0 else None

    def right_child(node):
        if len(node.children) > 1:
            return node.children[1]  # 已有第二个子节点
        elif len(node.children) == 1:
            return TreeNode("Dummy")  # 补充空节点
        return None  # 叶子节点无子节点

    flat_data = prepare_trees([tree], transformer, left_child, right_child)
    return flat_data

# 使用 TCNN 获取树的向量表示
def get_tree_vector(tree):
    flat_data = tree_to_data(tree)
    model = TBCNN()
    with torch.no_grad():
        vector = model(flat_data)
    return vector[0]  # 取批次中的第一个向量

# 计算 L2 距离和余弦相似度
def calculate_distance_and_similarity(v1, v2):
    dist_l2 = torch.norm(v1 - v2).item()
    cos_sim = F.cosine_similarity(v1.unsqueeze(0), v2.unsqueeze(0), dim=1).item()
    return dist_l2, cos_sim

# 获取约束特征
def get_constraint_features(constraints_str):
    constraints = [p.strip() for p in constraints_str.split(';') if p.strip()]
    features = {ct: 0 for ct in CONSTRAINT_TYPES}
    for c in constraints:
        for ct in CONSTRAINT_TYPES:
            if c.startswith(ct):
                features[ct] = 1
                break
    return [features[ct] for ct in CONSTRAINT_TYPES]

# 获取 Z3 asserts 数量
def get_z3_asserts(rule):
    return rule['z3_asserts']

# 获取 Z3 callCount 数量
def get_z3_callcount(rule):
    return rule['z3_callcount']

# 为单个规则提取特征
def extract_features(rule):
    source_tree = parse_template(rule['source_template'])
    target_tree = parse_template(rule['target_template'])
    v_source = get_tree_vector(source_tree)
    v_target = get_tree_vector(target_tree)
    dist_l2, cos_sim = calculate_distance_and_similarity(v_source, v_target)
    constraint_features = get_constraint_features(rule['constraints'])
    features = {
        'dist_l2': dist_l2,
        'cos_sim': cos_sim,
        'has_AttrsSub': constraint_features[0],
        'has_Unique': constraint_features[1],
        'has_NotNull': constraint_features[2],
        'has_Reference': constraint_features[3],
        'z3_asserts': get_z3_asserts(rule),
        'z3_callcount': get_z3_callcount(rule)
    }
    return features

# 为所有规则提取特征
def extract_all_features(rules):
    return [extract_features(rule) for rule in rules]