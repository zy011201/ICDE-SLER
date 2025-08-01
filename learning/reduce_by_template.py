import subprocess
import os
import threading
import time
import shutil
import logging

logger = logging.getLogger()
file_handler = logging.FileHandler('reduce.log')
logger.addHandler(file_handler)
logger.setLevel(logging.INFO)
logger.info(f"***************************************************")

sler_dir = "/root/sler/"
reduce_bash = sler_dir + "click-to-run/reduce-rules.sh"
temp_dir = sler_dir+"sler_data/temp/"
input_file = sler_dir+"sler_data/rules/result/4t2n_base.txt"
output_file = sler_dir+"sler_data/rules/reduce/4t2n_base.txt"
num_threads = 64
logger.info(f"Reduce By Template 文件：{input_file}")

current_localtime = time.localtime()
# 将时间元组格式化输出
formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", current_localtime)
program_start = time.time()
logger.info(f"开始时间：{formatted_time}")

unreduced = []
reduced = []

def split_file(input_file, output_prefix):
    with open(input_file, 'r') as infile:
        last = "|"
        idx = 0
        outfile = None
        lines = infile.readlines()
        logger.info(f"规则数量：{len(lines)}")
        for line in lines:
            src, dest, ctrs = line.strip().split('|')
            outpath = f"{output_prefix}_{idx}"
            if f"{src}|{dest}" != last:
                if outfile != None:
                    outfile.close()
                outfile = open(outpath, 'w')
                unreduced.append(outpath)
                idx += 1
                last = f"{src}|{dest}"
            outfile.write(line)
        if outfile != None:
            outfile.close()

lock = threading.Lock()
def reduce_file(fs):
    global reduced    
    current_thread = threading.current_thread()
    thread_id = current_thread.ident
    for f in fs:
        output_file = f.replace("perpared", "reduced")
        lock.acquire()
        # logger.info(f"thread {thread_id} reduce {f} to {output_file}")
        lock.release()
        command = [reduce_bash, "-in" , f, "-out", output_file]
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        lock.acquire()
        reduced.append(output_file)
        # logger.info(f"thread {thread_id} remove file {f}")
        lock.release()
        os.remove(f)

def merge_file(input_file, lines):
    with open(input_file, 'r') as infile:
        lines.extend(infile.readlines())
    # logger.info(f"merge file {input_file}")
    os.remove(input_file)


split_file(input_file, temp_dir+"perpared")

threads = []
batchsize = (len(unreduced)+num_threads-1) // num_threads
for i in range(num_threads):
    batch = unreduced[i*batchsize:min((i+1)*batchsize,len(unreduced))]
    if len(batch)==0: break
    thread = threading.Thread(target=reduce_file, args=(batch,))
    threads.append(thread)
    thread.start()
for thread in threads:
    thread.join()
    
idx, total, num = 0, 0, 0
prefix = temp_dir + "output"
lines = []
for path in reduced:
    merge_file(path, lines)

# logger.info(f"to file {prefix}_{idx}")
perpared_file = f"{prefix}_{idx}"
with open(perpared_file, 'w') as outfile:
    outfile.writelines(lines)

# command = [reduce_bash, "-in" , perpared_file, "-out", output_file]
# result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

# 获取当前时间元组
current_localtime = time.localtime()
# 将时间元组格式化输出
formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", current_localtime)
program_end = time.time()
logger.info(f"结束时间：{formatted_time}")
logger.info(f"耗时：{program_end-program_start}")
logger.info(f"***************************************************\n\n\n")
