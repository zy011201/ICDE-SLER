import re

# 约束对象
class Ctr:
    ctr_type = ""
    attrs = []
    def __init__(self, ctr_type="", attrs=[]):
        self.ctr_type = ctr_type
        self.attrs = attrs

    def __str__(self):
        s = self.ctr_type
        if len(self.attrs) != 0:
            s += "(" + ",".join(self.attrs) + ")"
        return s

# 将约束字符串转换为Ctr列表
# 输入字符串格式如 “AttrsSub(a0,t0);AttrsSub(a1,s0);TableEq(t1,t0)”
def getCtrs(s):
    ctrs_str = [x.strip() for x in s.strip().split(";")]
    ctrs_str = ctrs_str[:-1] if ctrs_str[-1] == "" else ctrs_str
    ctrs_str.sort()
    type_pattern = r'\w+(?=\()'
    attrs_pattern = r"\w+"
    ctrs = []
    for i in range(len(ctrs_str)):
        if "null" in ctrs_str[i]:
            continue
        matches = re.search(type_pattern, ctrs_str[i])
        attrs = re.findall(attrs_pattern, ctrs_str[i][matches.end():])
        ctrs.append(Ctr(matches.group(), attrs))
    return ctrs
