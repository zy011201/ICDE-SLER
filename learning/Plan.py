
PLANSIZE = 0
MAX_ATTR = -1
MAX_PRED = -1
MAX_TABLE = -1
MAX_SCHEMA = -1

# 代表计划模板上的单个节点
# node_type：节点类型
# father：父节点，默认为None
# attrs：节点直接相关的名字，如 Proj*<a0 s0> -> [a0, s0]
# children：子节点
# schema：节点所有可选的schema，用于创建节点时枚举AttrsSub约束
class Rel:
    node_type = ""
    father = None
    attrs = []
    children = []
    schema = []
    def __init__(self, node_type="", attrs=[]):
        self.node_type = node_type
        self.attrs = attrs
        self.children = []
        self.schema = []

    def setAttrs(self, attrs):
        self.attrs = attrs

    def addChild(self, child):
        child.father = self
        self.children.append(child)
        self.schema.extend(child.schema)
    
    def setSchema(self, schema):
        self.schema = schema

    def __str__(self):
        s = self.node_type
        if len(self.attrs) != 0:
            s += "<" + " ".join(self.attrs) + ">"
        if len(self.children) != 0:
            s += "(" + ",".join([str(x) for x in self.children]) + ")"
        return s

# 代表计划模板
# root：保存模板的根节点，类型为Rel
# count：保存当前计划中结点的个数
class Plan:
    root = None
    count = 0
    def __init__(self, rel, node_count):
        self.root = rel
        self.count = node_count

## 三个函数cleanStat、getStat、updateStat用于管理当前属性名、谓词名、表名、模式名的最大数字
## 若计划中存在[t0,t1,t3,t4]，那么表名最大数字 MAX_TABLE=4
def cleanStat():
    global MAX_ATTR
    global MAX_PRED
    global MAX_SCHEMA
    global MAX_TABLE
    MAX_ATTR = -1
    MAX_PRED = -1
    MAX_SCHEMA = -1
    MAX_TABLE = -1

def getStat():
    global MAX_ATTR
    global MAX_PRED
    global MAX_SCHEMA
    global MAX_TABLE
    return MAX_ATTR, MAX_PRED, MAX_SCHEMA, MAX_TABLE

def updateStat(node:Rel):
    global MAX_ATTR
    global MAX_PRED
    global MAX_SCHEMA
    global MAX_TABLE
    for a in node.attrs:
        if a[0] == 'a':
            MAX_ATTR = max(MAX_ATTR, int(a[1:]))
        elif a[0] == 'p':
            MAX_PRED = max(MAX_PRED, int(a[1:]))
        elif a[0] == 's':
            MAX_SCHEMA = max(MAX_SCHEMA, int(a[1:]))
        elif a[0] == 't':
            MAX_TABLE = max(MAX_TABLE, int(a[1:]))

# 生成单孩子节点
def getSingleRel(node:Rel, s:str, idx:int):
    global PLANSIZE
    PLANSIZE += 1
    if s[idx] == '<':
        i = idx = idx+1
        while s[i]!='>':
            i += 1
        node.setAttrs([x for x in s[idx:i].split()])
        idx = i+1
    if s[idx] == '(':
        idx += 1
        child, idx = getNextNode(s, idx)
        node.addChild(child)
        assert s[idx] == ')'
        idx += 1
    return node, idx

def getBiRel(node:Rel, s:str, idx:int):
    global PLANSIZE
    PLANSIZE += 1
    if s[idx] == '<':
        i = idx = idx+1
        while s[i]!='>':
            i += 1
        node.setAttrs([x for x in s[idx:i].split()])
        idx = i+1

    if s[idx] == '(':
        idx += 1
        child, idx = getNextNode(s, idx)
        node.addChild(child)
        assert s[idx] == ','
        idx += 1
        child, idx = getNextNode(s, idx)
        node.addChild(child)
        assert s[idx] == ')'
        idx += 1
    return node, idx

def getNextNode(s:str, idx:int):
    node = Rel()
    if s[idx:idx+5] == "Input":
        node.node_type = "Input"
        assert s[idx+5] == '<'
        i = idx = idx + 6
        while s[i]!='>':
            i += 1
        node.setAttrs([s[idx:i]])
        node.setSchema([s[idx:i]])
        idx = i+1
    elif s[idx:idx+5] == "Proj*":
        node.node_type = "Proj*"
        assert s[idx+5] == '<'
        node, idx = getSingleRel(node, s, idx+5)
        node.schema = [node.attrs[1]]
    elif s[idx:idx+4] == "Proj":
        node.node_type = "Proj"
        assert s[idx+4] == '<'
        node, idx = getSingleRel(node, s, idx+4)
        node.schema = [node.attrs[1]]
    elif s[idx:idx+8] == "LeftJoin":
        node.node_type = "LeftJoin"
        assert s[idx+8] == '<'
        node, idx = getBiRel(node, s, idx+8)
    elif s[idx:idx+9] == "InnerJoin":
        node.node_type = "InnerJoin"
        assert s[idx+9] == '<'
        node, idx = getBiRel(node, s, idx+9)
    elif s[idx:idx+11] == "InSubFilter":
        node.node_type = "InSubFilter"
        assert s[idx+11] == '<'
        node, idx = getBiRel(node, s, idx+11)
    elif s[idx:idx+6] == "Filter":
        node.node_type = "Filter"
        assert s[idx+6] == '<'
        node, idx = getSingleRel(node, s, idx+6)
    
    updateStat(node)
    return node, idx

def getPlan(s:str):
    global PLANSIZE
    PLANSIZE = 0
    relNode, _ = getNextNode(s, 0)
    return Plan(relNode, PLANSIZE)

