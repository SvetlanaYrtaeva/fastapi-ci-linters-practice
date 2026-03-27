import logging
import threading
import queue
import random
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

task_counter = 0
total_tasks = 14


class Task:
    def __init__(self, priority: int, func, *args):
        self.priority = priority
        self.func = func
        self.args = args
        global task_counter
        self.queue_item = (priority, task_counter, self)
        task_counter += 1

    def execute(self):
        result = self.func(*self.args)
        logger.info(f">running Task(priority={self.priority}). sleep({result})")


def sleep_task(seconds: float) -> float:
    time.sleep(seconds)
    return seconds


class Producer(threading.Thread):
    def __init__(self, priority_queue: queue.PriorityQueue, stop_queue: queue.Queue):
        super().__init__(name="Producer")
        self.pq = priority_queue
        self.stop_queue = stop_queue

    def run(self):
        logger.info("Producer: Running")

        global task_counter, total_tasks
        task_counter = 0

        for priority in range(7):
            for _ in range(2):
                sleep_time = random.random()
                task = Task(priority, sleep_task, sleep_time)
                self.pq.put(task.queue_item)

        self.stop_queue.put("STOP")
        logger.info("Producer: Done")


class Consumer(threading.Thread):
    def __init__(self, priority_queue: queue.PriorityQueue, stop_queue: queue.Queue):
        super().__init__(name="Consumer")
        self.pq = priority_queue
        self.stop_queue = stop_queue

    def run(self):
        logger.info("Consumer: Running")
        completed = 0

        while completed < total_tasks:
            try:
                item = self.pq.get(timeout=1)
                task = item[2]
                task.execute()
                self.pq.task_done()
                completed += 1
            except queue.Empty:
                continue

        self.stop_queue.get()
        logger.info("Consumer: Done")


def main():
    pq = queue.PriorityQueue()
    stop_queue = queue.Queue()

    producer = Producer(pq, stop_queue)
    consumer = Consumer(pq, stop_queue)

    producer.start()
    consumer.start()

    producer.join()
    pq.join()
    consumer.join()

    logger.info("All tasks completed!")


if __name__ == "__main__":
    main()