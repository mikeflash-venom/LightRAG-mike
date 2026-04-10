import os
import threading
from multiprocessing import Queue
import subprocess
import sys

status_log = []
result_output = []

def log(msg):
    status_log.append(msg)
    print(msg)

def run_script(script_path, query, queue):
    try:
        # 设置环境变量强制 UTF-8
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        command = [sys.executable, script_path, query]
        print(f"Running script: {' '.join(command)}")
        result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='ignore', env=env, check=True)
        queue.put({"result": result.stdout.strip() if result.stdout else ""})
    except subprocess.CalledProcessError as e:
        queue.put({"error": f"脚本 {script_path} 执行失败: {e.stderr}"})
    except Exception as e:
        queue.put({"error": f"未知错误: {e}"})