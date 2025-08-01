from Plan import *
from Constraint import *

class Rule:
    plans = []
    ctrs = []
    attrs_sub = {}
    attrs_group = {}
    pred_group = {}
    schema_group = {}
    groupRoots = []
    max_attr = -1
    max_pred = -1
    max_table = -1
    max_schema = -1

    def getGroupTop(self, id):
        if self.attrs_group[id] == id:
            return id
        self.attrs_group[id] = self.getGroupTop(self.attrs_group[id])
        return self.attrs_group[id]
    
    def setGroup(self):
        self.attrs_sub = dict()
        self.attrs_group = dict()
        self.pred_group = dict()
        self.schema_group = dict()
        
        # 初始化等价类表group
        for i in range(self.max_attr+1):
            self.attrs_group[f"a{i}"] = f"a{i}"
        for i in range(self.max_pred+1):
            self.pred_group[f"p{i}"] = f"p{i}"
        for i in range(self.max_schema+1):
            self.schema_group[f"s{i}"] = f"s{i}"
        for i in range(self.max_table+1):
            self.schema_group[f"t{i}"] = f"t{i}"
        
        group = self.attrs_group
        def find(a):
            if group[a] == a:
                return a
            group[a] = find(group[a])
            return group[a]
        def merge(a, b):
            group[find(b)] = find(a)
        
        # 先构建Src中的Sub关系
        for c in self.ctrs:
            if c.ctr_type == "AttrsSub":
                attr = c.attrs[0]
                table = c.attrs[1]
                self.attrs_sub[attr] = table
        
        for c in self.ctrs:
            if "Eq" not in c.ctr_type:
                continue
            elif c.ctr_type == "AttrsEq":
                group = self.attrs_group
            elif c.ctr_type == "TableEq":
                group = self.schema_group
            elif c.ctr_type == "SchemaEq":
                group = self.schema_group
            elif c.ctr_type == "PredicateEq":
                group = self.pred_group
            a = c.attrs[0]
            b = c.attrs[1]
            merge(a, b) if int(find(a)[1:])<=int(find(b)[1:]) else merge(b, a)
            
            # 解决Sub关系中不包含映射后Dest的attr的问题
            if c.ctr_type == "AttrsEq":
                if a not in self.attrs_sub:
                    self.attrs_sub[a] = self.attrs_sub[b]
                elif b not in self.attrs_sub:
                    self.attrs_sub[b] = self.attrs_sub[a]
        
    def setStat(self):
        self.max_attr, self.max_pred, self.max_schema, self.max_table = getStat()

    def __init__(self, s):
        self.plans = []
        self.ctrs = []
        self.groupRoots = []

        src, dest, ctrs_str = s.split("|")
        cleanStat()
        self.plans.append(getPlan(src))
        self.plans.append(getPlan(dest))
        self.ctrs = getCtrs(ctrs_str)
        self.setStat()
        self.setGroup()

    
    def __str__(self):
        ctrs_set = set()
        for ctr in self.ctrs:
            ctrs_set.add(str(ctr))
        ctrs = list(ctrs_set)
        ctrs.sort()
        ctrs_str = ";".join(ctrs)
        return f"{str(self.plans[0].root)}|{str(self.plans[1].root)}|{ctrs_str}"
    
    def getNewPred(self):
        self.max_pred += 1
        return f"p{self.max_pred}"
    
    def getNewAttr(self):
        self.max_attr += 1
        return f"a{self.max_attr}"
    
    def getRelative(self):
        if len(self.groupRoots) == 0:
            for k in self.attrs_group.keys():
                root = self.getGroupTop(k)
                if root not in self.groupRoots:
                    self.groupRoots.append(root)
        return self.groupRoots