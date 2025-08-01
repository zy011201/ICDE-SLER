import os
import shutil

rules_file_name = "6t3n.txt"
data_dir = "/root/sler/sler_data/enumeration"
result_dir = "/root/sler/sler_data/rules"
enum_log_dir = "/root/sler/enum_log"

rules = []
for d in os.listdir(data_dir):
    with open(os.path.join(data_dir,d,"success.txt"),'r') as f:
        rules.extend(f.readlines())
with open(os.path.join(result_dir,rules_file_name),'w') as f:
    f.writelines(rules)
for d in os.listdir(data_dir):
    temp = os.path.join(data_dir,d)
    for f in os.listdir(temp):
        os.remove(os.path.join(temp,f))
    os.rmdir(temp)

new_log_dir = os.path.join(result_dir,"enum_log")
os.mkdir(os.path.join(result_dir,"enum_log"))

for d in os.listdir(enum_log_dir):
    log_path = os.path.join(enum_log_dir,d)
    shutil.move(log_path, new_log_dir)

dirpath = new_log_dir
stat = {"Output Rules Count":[len(rules)]}
total_time = 0
logfiles = os.listdir(dirpath)
key_order = ["Output Rules Count"]

for filename in logfiles:
    if filename == "stat.txt":
        continue
    f = open(os.path.join(dirpath, filename), "r")
    lines = f.readlines()
    idx = 0
    while "Statistics" not in lines[idx]:
        idx += 1
    idx += 1
    while idx < len(lines):
        if lines[idx][0] != '#':
            idx += 1
            continue
        
        if "constraint sets" in lines[idx]:
            prefix, data = lines[idx].split('constraint sets', 1)
            prefix += "constraint sets"
        else:
            prefix, data = lines[idx].split(':', 1)
        if ',' in data:
            data = [int(x.strip()) for x in data[:-3].split(',')] # 格式为 " 数字, 数字ms\n"
        else:
            data = [int(data.strip())]
        if prefix not in stat:
            stat[prefix] = data
            key_order.append(prefix)
        else:
            for i in range(len(data)):
                stat[prefix][i] += data[i]
        idx += 1
    _, t = lines[-2].split("in", 1)
    t = t.strip().split()
    for num in t:
        if "s" == num[-1]:
            total_time += int(num[:-1])
        elif "m" == num[-1]:
            total_time += int(num[:-1])*60
        else:
            total_time += int(num[:-1])*3600
    f.close()
average_time = total_time // len(logfiles)
with open(os.path.join(result_dir, "stat.txt"), "w") as out:
    for k in key_order:
        if len(stat[k]) == 1:
            out.write(k + f": {stat[k][0]}\n")
        else:
            out.write(k + f": {stat[k][0]}, {stat[k][1]}ms\n")
    out.write(f"Total Time: {total_time//3600}h {total_time%3600//60}m {total_time%60}s\n")
    out.write(f"Average Time: {average_time//3600}h {average_time%3600//60}m {average_time%60}s\n")
