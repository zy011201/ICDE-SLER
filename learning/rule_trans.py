from Plan import *
from Constraint import *
from RuleUtils import *

def ruleSimplify(filepath, targetpath):
    infile = open(filepath, 'r')
    outfile = open(targetpath, 'w')

    # lines = list(set(infile.readlines()))
    # lines.sort()
    # for l in lines:
    #     outfile.write(l)

    num = 0
    for line in infile.readlines():
        if "\t" in line: # 判断是否自带序号
            num, line = line.split("\t", 1)
        else:
            num += 1
        rule = Rule(line)
        mkRuleReadable(rule)
        
        s = str(rule)
        src, dest, ctrs = s.split("|")
        outfile.write(f"{num}\n")
        outfile.write(f"{src}\n")
        outfile.write(f"{dest}\n")
        outfile.write(f"{ctrs}\n\n")
    
    infile.close()
    outfile.close()

def rules_addDistinct(filepath, targetpath):
    infile = open(filepath, 'r')
    outfile = open(targetpath, 'w')


    # pattern = r'(\w+),(\w+)'
    num = 0
    for line in infile.readlines():
        if "Unique" not in line:
            continue
        if "\t" in line: # 判断是否自带序号
            num, line = line.split("\t", 1)
        else:
            num += 1
        rule = Rule(line)
        addDistinct(rule)
        
        outfile.write(f"{str(rule)}\n")
    
    infile.close()
    outfile.close()

def rules_removeDistinct(filepath, targetpath):
    infile = open(filepath, 'r')
    outfile = open(targetpath, 'w')


    # pattern = r'(\w+),(\w+)'
    num = 0
    for line in infile.readlines():
        if "\t" in line: # 判断是否自带序号
            num, line = line.split("\t", 1)
        else:
            num += 1
        rule = Rule(line)
        result = removeDistinct(rule)
        for s in result:
            outfile.write(f"{s}\n")
    
    infile.close()
    outfile.close()

def rules_addFilter(filepath, targetpath):
    infile = open(filepath, 'r')
    outfile = open(targetpath, 'w')
    num = 0
    
    for line in infile.readlines():
        if "\t" in line: # 判断是否自带序号
            num, line = line.split("\t", 1)
        else:
            num += 1
        
        rule = Rule(line)
        result = addFilter(rule, 4)
        for r in result:
            outfile.write(r)
            outfile.write("\n")
        
    infile.close()
    outfile.close()
  
def rules_addDistinct(filepath, targetpath):
    infile = open(filepath, 'r')
    outfile = open(targetpath, 'w')
    num = 0
    
    for line in infile.readlines():
        if "\t" in line: # 判断是否自带序号
            num, line = line.split("\t", 1)
        else:
            num += 1
        
        rule = Rule(line)
        result = addDistinct(rule)
        for r in result:
            outfile.write(r)
            outfile.write("\n")
        
    infile.close()
    outfile.close()

def getVerify(filepath, verifypath):
    infile = open(filepath, 'r')
    verify = open(verifypath, 'r')
    eq_file = open("EQ.txt", "w")
    neq_file = open("NEQ.txt", "w")
    err_file = open("ERROR.txt", "w")
    unknown_file = open("UNKNOWN.txt", "w")
    other_file = open("OHTER.txt", "w")
    file_map = {
        "EQ": eq_file,
        "NEQ": neq_file,
        "ERROR": err_file,
        "UNKNOWN": unknown_file
    }
    
    rules = infile.readlines()
    for line in verify.readlines():
        if "Rule-" in line:
            num, result = line[5:].strip().split(": ")
            r = rules[int(num)-1]
            if result in file_map:
                file_map[result].write(r)
            else:
                other_file.write(r)
    
    infile.close()
    verify.close()
    eq_file.close()
    neq_file.close()
    err_file.close()
    unknown_file.close()
    other_file.close()


ruleSimplify("/home/zy/sler/sler_data/rules/4nRules.txt", "/home/zy/sler/sler_data/rules/4nRulestran.txt")

# ruleSimplify("SQLSolver-code/sler_data/rules/more rules/6t4n_normal_reduce.txt", "SQLSolver-code/sler_data/rules/more rules/6t4n_simp.txt")
# rules_addFilter("sler_data/rules/rules.4t.4n.txt", "sler_data/rules/addFilter_rules.4t.4n.txt")
# getVerify("sler_data/rules/rules.0218221749.txt", "sler_data/rules/rules.0218224113.txt")

# rules_addDistinct("sler_data/temp/4t4n_base.txt", "result.txt")
# rules_addDistinct("test.txt", "result.txt")

# file1 = open("sler_data/rules/new_rules.6t.4n.txt", "r")
# file2 = open("sler_data/rules/nodes_4/rules.6t.4n.txt", "r")
# output = open("sler_data/rules/nodes_4/test_rules.6t.4n.txt", "w")

# for line in file1.readlines():
#     output.write(line)
# for line in file2.readlines():
#     output.write(line)

# file1.close()
# file2.close()
# output.close()
