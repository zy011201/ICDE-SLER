import subprocess
import os
import threading
import time
import shutil
import logging

from Plan import *
from Constraint import *
from RuleUtils import *


sler_dir = "/root/sler/"
verify_bash = sler_dir + "click-to-run/verify-rules.sh"
temp_dir = sler_dir+"sler_data/temp/"
input_file = sler_dir+"sler_data/temp/4t4n_reduce.txt"
node_count = 4 ########################## 记得改这个

filter_file = input_file.replace(".txt", "_filter.txt")
filter_verfied_file = input_file.replace(".txt", "_filter_verfied.txt")
proj_file = input_file.replace(".txt", "_proj.txt")
proj_verfied_file = input_file.replace(".txt", "_proj_verfied.txt")
mixed_file = input_file.replace(".txt", "_mixed.txt")
mixed_verfied_file = input_file.replace(".txt", "_mixed_verfied.txt")
output_file = input_file.replace(".txt", "_total.txt")

logger = logging.getLogger()
file_handler = logging.FileHandler('discover.log')
logger.addHandler(file_handler)
logger.setLevel(logging.INFO)
logger.info(f"***************************************************")

current_localtime = time.localtime()
# 将时间元组格式化输出
formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", current_localtime)
program_start = time.time()
proj_end, filter_end, mixed_end = 0,0,0
logger.info(f"开始时间：{formatted_time}")


with open(input_file, 'r') as infile:
    lines = infile.readlines()

# lock = threading.Lock()

def rules_removeDistinct(lines):
    global node_count, proj_end, mixed_end
    
    outfile = open(proj_file, 'w')
    num = 0
    
    for line in lines:
        if "Unique" not in line:
            continue
        rule = Rule(line)
        result = removeDistinct(rule)
        for r in result:
            outfile.write(r)
            outfile.write("\n")
        num += len(result)
    outfile.close()
    
    # lock.acquire()
    logger.info(f"Get {num} possible proj rules")
    # lock.release()
    
    command = [verify_bash, "-in" , proj_file, "-out", proj_verfied_file]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    proj_end = time.time()
    
    with open(proj_verfied_file, "r") as f:
        lines = f.readlines()
        
    outfile = open(mixed_file, 'w')
    num = 0
    for line in lines:
        rule = Rule(line)
        result = addFilter(rule, node_count)
        for r in result:
            outfile.write(r)
            outfile.write("\n")
        num += len(result)
    outfile.close()
    
    # lock.acquire()
    logger.info(f"Get {num} possible mixed rules")
    # lock.release()
    
    command = [verify_bash, "-in" , mixed_file, "-out", mixed_verfied_file]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    mixed_end = time.time()

def rules_addFilter(lines):
    global node_count, filter_end
    
    outfile = open(filter_file, 'w')
    num = 0
    for line in lines:
        rule = Rule(line)
        result = addFilter(rule, node_count)
        for r in result:
            outfile.write(r)
            outfile.write("\n")
        num += len(result)
    outfile.close()
    # lock.acquire()
    logger.info(f"Get {num} possible filter rules")
    # lock.release()
    
    command = [verify_bash, "-in" , filter_file, "-out", filter_verfied_file]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    filter_end = time.time()

def collect_rule(inpath, out):
    with open(inpath, "r") as infile:
        lines = infile.readlines()
        logger.info(f"Get {len(lines)} eq rules from {inpath}")
        for l in lines:
            out.write(l)

rules_removeDistinct(lines)
rules_addFilter(lines)

# threads = []
# threads.append(threading.Thread(target=rules_addDistinct, args=(lines,)))
# threads[0].start()
# threads.append(threading.Thread(target=rules_addFilter, args=(lines,)))
# threads[1].start()
# for thread in threads:
#     thread.join()

out = open(output_file, "w")
collect_rule(input_file, out)
collect_rule(proj_verfied_file, out)
logger.info(f"Proj总耗时：{proj_end - program_start}")
collect_rule(filter_verfied_file, out)
logger.info(f"Filter总耗时：{filter_end - mixed_end}")
collect_rule(mixed_verfied_file, out)
logger.info(f"Mixed总耗时：{mixed_end - proj_end}")
out.close()

# 获取当前时间元组
current_localtime = time.localtime()
# 将时间元组格式化输出
formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", current_localtime)
program_end = time.time()
logger.info(f"结束时间：{formatted_time}")
logger.info(f"耗时：{program_end - program_start}")
logger.info(f"***************************************************")
logger.info("")
logger.info("")
