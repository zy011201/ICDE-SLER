from Rule import *
from Plan import *
from Constraint import *
from itertools import combinations
from itertools import product
from enum import Enum

def getEqGroup(lst:list, group_map:dict):
    if len(lst) == 0:
        return [[]]
    elif len(lst) == 1:
        return [[[lst[0]]]]
    
    k = str(lst)
    if k in group_map:
        return group_map[k]
        
    result = []
    for count in range(0,len(lst)+1):
        for disb in combinations(lst[1:], count):
            select = [lst[0]]
            unselect = []
            for idx in lst[1:]:
                if idx not in disb:
                    select.append(idx)
                else:
                    unselect.append(idx)
            for subgroup in getEqGroup(unselect, {}):
                temp = [select]
                temp.extend(subgroup)
                result.append(temp)
    if len(result) == 0:
        result = [[]]
    group_map[k] = result
    return result

def addDestFilter(rule:Rule, src_filter:list, dest_filter:list, dest_nodes:list):
    
    dest_count = len(dest_filter)
    result = [str(rule)]
    if dest_count <= 0:
        return result
    
    eq_candidates = []
    
    
    # Enum from one filter to src_count filters on src 
    for filter_num in range(1,dest_count+1):
        if filter_num > len(dest_nodes):
            break
        
        # Enum possible distribution of filters
        for disb in combinations(dest_nodes, filter_num):
            f_idxs = [] # Save the son position in father node
            # Set Filters according to idxs
            for i in range(filter_num):
                dest_filter[i].children = [disb[i]]
                father = dest_filter[i].father = disb[i].father
                
                if father == None:
                    rule.plans[1].root = dest_filter[i]
                    f_idxs.append(-1)
                else:
                    f_id = 0 if father.children[0]==disb[i] else 1
                    father.children[f_id] = dest_filter[i]
                    f_idxs.append(f_id)
            
            # Create Eq Constraints
            eq_candidates = []
            for i in range(filter_num):
                eq_candidates.append(src_filter)
            for m in product(*eq_candidates):
                eq_ctrs = []
                for i in range(len(m)):
                    eq_ctrs.append(Ctr("PredicateEq", [dest_filter[i].attrs[0], m[i].attrs[0]]))
                    eq_ctrs.append(Ctr("AttrsEq", [dest_filter[i].attrs[1], m[i].attrs[1]]))
                rule.ctrs.extend(eq_ctrs)
                result.append(str(rule)) # Get rule!
                rule.ctrs = rule.ctrs[:-len(eq_ctrs)]

            # Remove Filters
            for i in range(filter_num):
                father = dest_filter[i].father
                if father == None:
                    rule.plans[1].root = disb[i]
                else:
                    father.children[f_idxs[i]] = disb[i]
    return result

def addFilter(rule:Rule, maxCount:int):
    src, dest, ctrs = rule.plans[0].root, rule.plans[1].root, rule.ctrs
    
    result = []
    src_nodes = []
    dest_nodes = []
    def travel(rel:Rel, nodes:list):
        nodes.append(rel)
        for c in rel.children:
            travel(c, nodes)
    travel(src, src_nodes)
    travel(dest, dest_nodes)
    src_count = min(maxCount - rule.plans[0].count, len(src_nodes))
    dest_count = min(maxCount - rule.plans[1].count, len(dest_nodes))
    src_filter = [Rel("Filter", [rule.getNewPred(),rule.getNewAttr()]) for _ in range(src_count)]
    dest_filter = [Rel("Filter", [rule.getNewPred(),rule.getNewAttr()]) for _ in range(dest_count)]
    if src_count <= 0:
        return []
    
    
    s_filters_ctrs = []
    relative = rule.getRelative()
    for f in src_filter:
        f_ctrs = [Ctr("AttrsEq", [a,f.attrs[1]]) for a in relative]
        s_filters_ctrs.append(f_ctrs)
    
    # Enum from one filter to src_count filters on src 
    for filter_num in range(1,src_count+1):
        if filter_num > len(src_nodes):
            break
        
        # Enum possible distribution of filters
        for disb in combinations(src_nodes, filter_num):
            f_idxs = [] # Save the son position in father node

            # Set Filters according to idxs
            for i in range(filter_num):
                src_filter[i].children = [disb[i]]
                src_filter[i].schema = disb[i].schema
                father = src_filter[i].father = disb[i].father
                
                if father == None:
                    rule.plans[0].root = src_filter[i]
                    f_idxs.append(-1)
                else:
                    f_id = 0 if father.children[0]==disb[i] else 1
                    father.children[f_id] = src_filter[i]
                    f_idxs.append(f_id)
            
            # Create SubAttrs Constraints
            sub_candidates = []
            sub_ctrs_lst = []
            for i in range(filter_num):
                candidate = []
                for s in src_filter[i].schema:
                    candidate.append(Ctr("AttrsSub", [src_filter[i].attrs[1], s]))
                sub_candidates.append(candidate)
            for sub_ctrs in product(*sub_candidates):
                sub_ctrs_lst.append(list(sub_ctrs))
                
            # Create Eq Constraints
            for group in getEqGroup(list(range(filter_num)),{}):
                group_ctrs = []
                candidate_ctrs = []
                for part in group:
                    candidate_ctrs.append(s_filters_ctrs[part[0]])
                    first = src_filter[part[0]]
                    group_ctrs.extend(
                            [Ctr(
                                "PredicateEq", 
                                [first.attrs[0], src_filter[i].attrs[0]]
                            ) for i in part[1:]]
                        )
                    group_ctrs.extend(
                            [Ctr(
                                "AttrsEq", 
                                [first.attrs[1], src_filter[i].attrs[1]]
                            ) for i in part[1:]]
                        )
                rule.ctrs.extend(group_ctrs)
                
                eq_ctrs_count = len(candidate_ctrs)
                for eq_ctrs in product(*candidate_ctrs):
                    rule.ctrs.extend(eq_ctrs)
                    for sub_ctrs in sub_ctrs_lst:
                        rule.ctrs.extend(sub_ctrs)
                        result.extend(
                            addDestFilter(rule, [src_filter[p[0]] for p in group], dest_filter, dest_nodes)
                        )
                        rule.ctrs = rule.ctrs[:-filter_num]
                    rule.ctrs = rule.ctrs[:-eq_ctrs_count]
                if len(group_ctrs) != 0:
                    rule.ctrs = rule.ctrs[:-len(group_ctrs)]

            # Remove Filters
            for i in range(filter_num):
                father = src_filter[i].father
                if father == None:
                    rule.plans[0].root = disb[i]
                else:
                    father.children[f_idxs[i]] = disb[i]
    return result

def removeDistinct(rule:Rule):
    src, dest, ctrs = rule.plans[0].root, rule.plans[1].root, rule.ctrs
    src_proj = []
    dest_proj = []
    src_str = []
    dest_str = []

    def travel(rel:Rel, proj:list):
        if rel.node_type == "Proj*":
            proj.append(rel)
        for c in rel.children:
            travel(c, proj)

    def getStr(root:Rel, proj:list, result:list):
        for i in range(1<<len(proj)):
            temp = i
            index = 0
            while temp != 0:
                if temp&1 != 0:
                    proj[index].node_type = "Proj"
                else:
                    proj[index].node_type = "Proj*"
                index += 1
                temp = temp>>1
            result.append(str(root))
    
    travel(src, src_proj)
    travel(dest, dest_proj)
    getStr(src, src_proj, src_str)
    getStr(dest, dest_proj, dest_str)

    result = []
    ctr_str = ";".join([str(x) for x in ctrs if x.ctr_type != "Unique" ]) # 直接不考虑原有的Unique，拥有Unique的规则应该
    root_attrs = rule.getRelative()
    uniques = [Ctr("Unique", [rule.attrs_sub[a],a]) for a in root_attrs]
    for i in range(len(src_str)):
        for j in range(len(dest_str)):
            if i==0 and j==0:
                continue
            result.append(f"{src_str[i]}|{dest_str[j]}|{ctr_str}")
            for k in range(1,len(uniques)+1):
                for disb in combinations(uniques, k):
                    unique_str = ";".join([str(x) for x in disb])
                    result.append(f"{src_str[i]}|{dest_str[j]}|{ctr_str};{unique_str}")
    return result

def addDistinct(rule:Rule):
    src, dest, ctrs = rule.plans[0].root, rule.plans[1].root, rule.ctrs
    projs = dict()
    new_ctrs = list()
    result = list()

    def getProj(rel:Rel):
        for c in rel.children:
            getProj(c)
        if rel.node_type == "Proj":
            a = rule.attrs_group[rel.attrs[0]]
            t = rule.schema_group[rule.attrs_sub[rel.attrs[0]]]
            if (a,t) not in projs:
                projs[(a,t)] = []
            projs[(a,t)].append(rel)
    getProj(src)
    getProj(dest)

    candidates = set()
    uniques = dict()
    for c in ctrs:
        if c.ctr_type == "Unique":
            a = rule.attrs_group[c.attrs[1]]
            t = rule.schema_group[c.attrs[0]]
            if (a,t) in projs:
                candidates.add((a,t))
                uniques[(a,t)] = c
                continue
        new_ctrs.append(c)
    
    rule.ctrs = new_ctrs
    for i in range(1, len(candidates)+1):
        for choice in combinations(candidates,i):
            unique_ctrs = []
            for a, t in candidates:
                if (a, t) not in choice:
                    unique_ctrs.append(uniques[(a,t)])
            rule.ctrs.extend(unique_ctrs)
            
            choice_proj = []
            for a, t in choice:
                choice_proj.extend(projs[(a,t)])
            
            for j in range(1, len(choice_proj)+1):
                for comb in combinations(choice_proj,j):
                    for p in comb:
                        p.node_type = "Proj*"
                    result.append(str(rule))
                    for p in comb:
                        p.node_type = "Proj"
            
            rule.ctrs = rule.ctrs[:-len(unique_ctrs)]
    return result

def mkRuleReadable(rule:Rule):
    src, dest, ctrs = rule.plans[0].root, rule.plans[1].root, rule.ctrs

    attr_map = {}
    def find(s):
        if attr_map[s] == s:
            return s
        attr_map[s] = find(attr_map[s])
        return attr_map[s]

    def merge(f, s):
        attr_map[find(s)] = find(f)
            
    final_ctrs = []
    for ctr in ctrs:
        if "Eq" in ctr.ctr_type:
            a = ctr.attrs[0]
            b = ctr.attrs[1]
            if a not in attr_map:
                attr_map[a] = a
            if b not in attr_map:
                attr_map[b] = b
            merge(a, b) if int(find(a)[1:])<=int(find(b)[1:]) else merge(b, a)
        else:
            final_ctrs.append(ctr)
    
    def travel(rel):
        for i in range(len(rel.attrs)):
            if rel.attrs[i] in attr_map:
                rel.attrs[i] = attr_map[rel.attrs[i]]
        for c in rel.children:
            travel(c)
    
    travel(src)
    travel(dest)
    
    ctrs = []
    for ctr in final_ctrs:
        for i in range(len(ctr.attrs)):
            if ctr.attrs[i] in attr_map:
                ctr.attrs[i] = attr_map[ctr.attrs[i]]
        ctrs.append(ctr)
    rule.ctrs = ctrs

class DiffType(Enum):
    Unknown = 1
    Equal = 2
    One_Proj_Less = 3
    Multi = 4
    Other = 5

def NodeCompare(a:Rel, b:Rel):
    if a.node_type != b.node_type:
        return False
    
    for i in range(len(a.attrs)):
        if a.attrs[i] != b.attrs[i]:
            return False
    return True

def getRuleDiffType(rule:Rule):
    res = DiffType.Unknown
    
    mkRuleReadable(rule)
    src, dest, ctrs = rule.plans[0].root, rule.plans[1].root, rule.ctrs
    src_stack = [src]
    dest_stack = [dest]
    
    while len(dest_stack)!=0:
        src_node = src_stack.pop()
        dest_node = dest_stack.pop()
        if src_node.node_type != dest_node.node_type:
            if res != DiffType.Unknown:
                return DiffType.Multi
            
            if src_node.node_type == "Proj":
                src_node = src_node.children[0]
                if NodeCompare(src_node, dest_node):
                    res = DiffType.One_Proj_Less
                else:
                    return DiffType.Multi
            else:
                return DiffType.Other
        elif NodeCompare(src_node, dest_node):
            src_stack.extend(src_node.children)
            dest_stack.extend(dest_node.children)
        else:
            return DiffType.Other
    assert len(dest_stack) == 0
    if len(src_stack) != 0:
        if len(src_stack) > 1:
            return DiffType.Multi
        if res != DiffType.Unknown:
            return DiffType.Multi
        src_node == src_stack[0]
        if src_stack[0].node_type == "Proj":
            return DiffType.One_Proj_Less
    return res
    
def createInstantiation(rule:Rule):
    src, dest, ctrs = rule.plans[0].root, rule.plans[1].root, rule.ctrs
    src_stack = [src]
    dest_stack = [dest]
    ctrs = []
    
    while len(dest_stack)!=0:
        src_node = src_stack.pop()
        dest_node = dest_stack.pop()
        for i in range(len(src_node.attrs)):
            attrs = [dest_node.attrs[i],src_node.attrs[i]]
            if src_node.attrs[i][0] == 'a':
                ctrs.append(Ctr("AttrsEq", attrs))
            elif src_node.attrs[i][0] == 's':
                ctrs.append(Ctr("SchemaEq", attrs))
            elif src_node.attrs[i][0] == 't':
                ctrs.append(Ctr("TableEq", attrs))
            else:
                ctrs.append(Ctr("PredicateEq", attrs))
        src_stack.extend(src_node.children)
        dest_stack.extend(dest_node.children)
    return ctrs
           
def GetNormalizeRules(rule:Rule):
    results = []
    priority = {
        "Proj":0,
        "Proj*":1,
        "Filter":2
    } # 投影不会影响选择，但选择会影响投影
    
    src, dest, ctrs = rule.plans[0].root, rule.plans[1].root, rule.ctrs
    
    ctrs_set = {}
    for c in ctrs:
        if "Eq" in c.ctr_type:
            ctrs_set[c.attrs[0]] = c
    
    nodes = [dest]
    while len(nodes) != 0:
        node = nodes.pop()
        for c in node.children:
            nodes.append(c)
        if node.node_type not in priority:
            continue
        cid = 0
        father = node.father
        if father == None: # 当前节点为根节点（无父亲）的特殊情况
            rule.plans[1].root = node.children[cid]
            for a in node.attrs:
                rule.ctrs.remove(ctrs_set[a])
            results.append(str(rule))
            rule.plans[1].root = node
            for a in node.attrs:
                rule.ctrs.append(ctrs_set[a])
            continue
        
        fid = 0 if node == father.children[0] else 1
        father.children[fid] = node.children[cid]
        for a in node.attrs:
            rule.ctrs.remove(ctrs_set[a])
        results.append(str(rule))
        for a in node.attrs:
            rule.ctrs.append(ctrs_set[a])
        
        if father.node_type in priority \
           and priority[father.node_type] <= priority[node.node_type]:
            father.children[fid] = node
            continue
        
        grandfather = father.father
        if grandfather == None:
            rule.plans[1].root = node
            node.children[cid] = father
            results.append(str(rule))
            rule.plans[1].root = father
            node.children[cid] = father.children[fid]
            father.children[fid] = node
        else:
            gid = 0 if father == grandfather.children[0] else 1
            grandfather.children[gid] = node
            node.children[cid] = father
            results.append(str(rule))
            grandfather.children[gid] = father
            node.children[cid] = father.children[fid]
            father.children[fid] = node
        
    return results
