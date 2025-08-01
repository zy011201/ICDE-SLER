from Plan import *
from Constraint import *
from RuleUtils import *

file1 = "sler_data/rules/reduce/6t2n_base.txt"
file2 = "sler_data/temp/output.txt"
with open(file1, 'r') as infile:
    lines1=infile.readlines()
with open(file2, 'r') as infile:
    lines2=infile.readlines()

set1 = set()
set2 = set()

new_lines1 = []
new_lines2 = []
for l in lines1:
    rule = Rule(l)
    mkRuleReadable(rule)
    s = str(rule)
    if s not in set1:
        new_lines1.append(l)
        set1.add(s)

for l in lines2:
    rule = Rule(l)
    mkRuleReadable(rule)
    s = str(rule)
    if s not in set2:
        new_lines2.append(l)
        set2.add(s)
    

diff1 = []
diff2 = []
for l in lines1:
    rule = Rule(l)
    mkRuleReadable(rule)
    s = str(rule)
    if s not in set2:
        diff1.append(l)
for l in lines2:
    rule = Rule(l)
    mkRuleReadable(rule)
    s = str(rule)
    if s not in set1:
        diff2.append(l)

print(f"Only in {file1}:")
for l in diff1:
    print(l.strip())
print(f"\n\nOnly in {file2}:")
for l in diff2:
    print(l.strip())

# s = set()
# count = 0
# for l in lines1:
#     if l not in s:
#         s.add(l)
#     else:
#         count += 1
# print(f"\nTotal rule: {len(lines1)}\nRepeat rule: {count}\n")
