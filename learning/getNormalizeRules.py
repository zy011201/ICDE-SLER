from Plan import *
from Constraint import *
from RuleUtils import *

# 通过当前的模板文件生成标准化规则库
def getNormalizeRules(filepath, targetpath):
    infile = open(filepath, 'r')
    outfile = open(targetpath, 'w')

    num = 0
    for line in infile.readlines():
        if "\t" in line: # 判断是否自带序号
            num, line = line.split("\t", 1)
        else:
            num += 1
        
        rule = Rule(line)
        # 构建映射关系AttrsEq、SchemaEq、TableEq、PredicateEq
        ctrs = createInstantiation(rule)
        rule.ctrs.extend(ctrs)
        # 生成候选标准化规则
        result = GetNormalizeRules(rule)
        for r in result:
            outfile.write(r+'\n')
        
    infile.close()
    outfile.close()

filepath = "sler_data/rules/normalize/6t2n_template.txt"
targetpath = filepath.replace("6t2n_template.txt","6t2n.txt")
getNormalizeRules(filepath, targetpath)
