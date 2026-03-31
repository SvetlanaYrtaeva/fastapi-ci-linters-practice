import subprocess


def process_count(username: str) -> int:
    result = subprocess.run(
        ['pgrep', '-u', username, '-c'],
        capture_output=True,
        text=True
    )
    return int(result.stdout.strip())


def total_memory_usage(root_pid: int) -> float:
    ps_result = subprocess.run(
        ['ps', '-eo', 'pid,ppid,%mem', '--no-headers'],
        capture_output=True,
        text=True
    )

    pid_to_mem = {}
    ppid_to_children = {}

    for line in ps_result.stdout.strip().split('\n'):
        parts = line.split()
        if len(parts) >= 3:
            pid, ppid, mem = int(parts[0]), int(parts[1]), parts[2]
            pid_to_mem[pid] = float(mem.replace(',', '.'))

            if ppid not in ppid_to_children:
                ppid_to_children[ppid] = set()
            ppid_to_children[ppid].add(pid)

    total_mem = 0.0
    tree_pids = set()
    queue = [root_pid]

    while queue:
        current = queue.pop(0)
        if current in tree_pids:
            continue
        tree_pids.add(current)
        total_mem += pid_to_mem.get(current, 0.0)

        for child in ppid_to_children.get(current, set()):
            queue.append(child)

    return round(total_mem, 2)