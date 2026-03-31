import threading
import queue
import time
import requests

log_queue = queue.PriorityQueue()
log_file = 'logs.txt'

def get_date_from_server(ts):
    url = f"http://127.0.0.1:8080/timestamp/{int(ts)}"
    resp = requests.get(url, timeout=5)
    return resp.text.strip()

def writer_thread():
    with open(log_file, 'w') as f:
        while True:
            try:
                ts_str, date_str = log_queue.get(timeout=30)
                f.write(f"{ts_str} {date_str}\n")
                f.flush()
                log_queue.task_done()
            except queue.Empty:
                break

def worker_thread(thread_id):
    for i in range(20):
        ts = time.time()
        date_str = get_date_from_server(ts)
        log_entry = (ts, f"{ts:.6f} {date_str}")
        time.sleep(1)

writer = threading.Thread(target=writer_thread, daemon=True)
writer.start()

threads = []
for i in range(10):
    t = threading.Thread(target=worker_thread, args=(i,))
    t.start()
    threads.append(t)
    time.sleep(1)

for t in threads:
    t.join()
log_queue.join()

print(f"Готово! {log_queue.qsize()} логов в {log_file}")