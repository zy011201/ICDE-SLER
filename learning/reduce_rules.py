import subprocess
import os
import threading
import time
import random
import logging
import concurrent.futures

logger = logging.getLogger()
file_handler = logging.FileHandler('reduce.log')
logger.addHandler(file_handler)
logger.setLevel(logging.INFO)
logger.info(f"***************************************************")

sler_dir = "/home/zy/sler/"
reduce_bash = sler_dir + "click-to-run/reduce-rules.sh"
temp_dir = sler_dir+"sler_data/temp/"
input_file = sler_dir+"sler_data/rules/6t5n.txt"
output_file = sler_dir+"sler_data/rules/6t5n-time.txt"
FILE_SIZE = 10000
THREAD_NUM = 64
logger.info(f"Reduce 文件：{input_file}")
logger.info(f"最大线程数量：{THREAD_NUM}; 文件大小：{FILE_SIZE}")

current_localtime = time.localtime()
# 将时间元组格式化输出
formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", current_localtime)
program_start = time.time()
logger.info(f"开始时间：{formatted_time}")

unreduced = []
reduced = []

def split_file(infile, output_prefix, lines_per_file=10000):
    with open(infile, 'r') as infile:
        lines = infile.readlines()
        
    logger.info(f"规则数量：{len(lines)}")
    num_files = len(lines) // lines_per_file
    if len(lines)%lines_per_file != 0:
        num_files += 1
    random.shuffle(lines)
    for i in range(num_files):
        outfile = f"{output_prefix}_{i}"
        unreduced.append(outfile)
        start = i * lines_per_file
        end = (i + 1) * lines_per_file
        with open(outfile, 'w') as outfile:
            outfile.writelines(lines[start:end])

lock = threading.Lock()
def reduce_file(infile, outfile=None):
    # global reduced
    # current_thread = threading.current_thread()
    # thread_id = current_thread.ident
    if outfile == None:
        outfile = infile.replace("perpared", "reduced")
    lock.acquire()
    logger.info(f"Reduce {infile} to {outfile}!")
    lock.release()
    command = [reduce_bash, "-in" , infile, "-out", outfile]
    
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        print("标准错误:", result.stderr)
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    if result.returncode != 0:
        print("再次错误:", result.stderr)
        return
    lock.acquire()
    logger.info(f"File {infile} reduced completed and removed!")
    lock.release()
    os.remove(infile)
    return outfile

def merge_file(infile, lines):
    with open(infile, 'r') as infile:
        lines.extend(infile.readlines())
    # logger.info(f"merge file {infile}")
    os.remove(infile)

# 获取当前目录下的所有文件
files = [os.path.join(temp_dir, file) for file in os.listdir(temp_dir)]

# 遍历文件列表，输出文件名
for f in files:
    if "reduced" in f:
        # reduced.append(f)
        os.remove(f)
    elif "perpared" in f:
        # unreduced.append(f)
        os.remove(f)


split_file(input_file, temp_dir+"perpared", FILE_SIZE)

threads = []
Turn = 1
idx = len(unreduced)
count = 0
with concurrent.futures.ProcessPoolExecutor(max_workers=THREAD_NUM) as executor:
    # 提交任务给进程池
    tasks = [executor.submit(reduce_file, f) for f in unreduced]
    # 检测任务是否全部完成
    rules = []
    while len(tasks) != 0:
        completed_tasks = concurrent.futures.wait(tasks, return_when=concurrent.futures.FIRST_COMPLETED).done
        while len(completed_tasks) != 0:
            task = completed_tasks.pop()
            reduced_file = task.result()
            tasks.remove(task)
            with open(reduced_file, 'r') as f:
                rules.extend(f.readlines())
            # logger.info(f"merge file {reduced_file}")
            os.remove(reduced_file)
            count += 1
            if count >= 2 and len(rules) >= FILE_SIZE:
                perpared_file = temp_dir+f"perpared_{idx}"
                with open(perpared_file, 'w') as f:
                    f.writelines(rules)
                    rules = []
                task = executor.submit(reduce_file, perpared_file)
                tasks.append(task)
                count = 0
                idx += 1
    if count == 1:
        with open(output_file, 'w') as f:
            f.writelines(rules)
    else:
        perpared_file = temp_dir+f"perpared_{idx}"
        with open(perpared_file, 'w') as f:
            f.writelines(rules)
        reduce_file(perpared_file, outfile=output_file)

# 获取当前时间元组
current_localtime = time.localtime()
# 将时间元组格式化输出
formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", current_localtime)
program_end = time.time()
logger.info(f"结束时间：{formatted_time}")
logger.info(f"耗时：{program_end-program_start}")
logger.info(f"***************************************************\n\n\n")
