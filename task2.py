import subprocess
import os

def process_count(username: str) -> int:
    """pgrep -u username -c (без заголовка)"""
    result = subprocess.run(['pgrep', '-u', username, '-c'], 
                          capture_output=True, text=True)
    return int(result.stdout.strip())

def get_child_pids(pid: int) -> list[int]:
    """ps --ppid PID -o pid= (рекурсивно)"""
    result = subprocess.run(['ps', '--ppid', str(pid), '-o', 'pid='], 
                          capture_output=True, text=True)
    pids = [int(p) for p in result.stdout.strip().split() if p]
    all_pids = pids[:]
    for child in pids:
        all_pids.extend(get_child_pids(child))
    return all_pids

def total_memory_usage(root_pid: int) -> float:
    """ps -o %mem= --pid для всех PID древа"""
    tree_pids = [root_pid] + get_child_pids(root_pid)
    if not tree_pids:
        return 0.0
    
    cmd = ['ps', '-o', '%mem=', '--pid'] + [str(p) for p in tree_pids]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    mem_lines = [line.strip() for line in result.stdout.splitlines()[1:] if line.strip()]
    return sum(float(mem) for mem in mem_lines)

if __name__ == "__main__":
    print("=== ЗАДАЧА 2: АНАЛИЗ ПРОЦЕССОВ ===\n")
    
    username = os.getenv('USER')
    count = process_count(username)
    print(f"Процессов '{username}': {count}")
    
    my_pid = os.getpid()
    memory = total_memory_usage(my_pid)
    print(f"Память PID {my_pid}: {memory:.2f}%")
