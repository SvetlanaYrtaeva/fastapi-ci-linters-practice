import os
import signal
import subprocess
import time
from typing import List
from flask import Flask

app = Flask(__name__)


def get_pids(port: int) -> List[int]:
    if not isinstance(port, int):
        raise ValueError("port must be int")

    pids: List[int] = []
    try:
        result = subprocess.run(
            ['lsof', '-ti', f':{port}'],
            capture_output=True,
            text=True,
            check=False
        )
        output = result.stdout.strip()
        if output:
            for line in output.splitlines():
                line = line.strip()
                if line:
                    pids.append(int(line))
    except (ValueError, FileNotFoundError):
        pass
    return pids


def free_port(port: int) -> None:
    pids = get_pids(port)
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    time.sleep(0.2)


def run(port: int) -> None:
    free_port(port)
    app.run(port=port, debug=False)


if __name__ == '__main__':
    run(5000)
