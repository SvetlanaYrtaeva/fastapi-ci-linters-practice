import logging
import random
import threading
import time
from typing import List, Dict

TOTAL_TICKETS: int = 10
MAX_SEATS: int = 100
TICKET_THRESHOLD: int = 4

logging.basicConfig(level=logging.INFO)
logger: logging.Logger = logging.getLogger(__name__)


class Director(threading.Thread):
    def __init__(self, semaphore: threading.Semaphore, tickets_info: Dict[str, int]) -> None:
        super().__init__(name="Director")
        self.sem: threading.Semaphore = semaphore
        self.tickets_info: Dict[str, int] = tickets_info
        self.printed_tickets: int = 0
        logger.info('Director started work')

    def run(self) -> None:
        global TOTAL_TICKETS
        while self.tickets_info["total"] < MAX_SEATS:
            if self.tickets_info["available"] <= TICKET_THRESHOLD:
                with self.sem:
                    if TOTAL_TICKETS <= TICKET_THRESHOLD:
                        add_tickets = random.randint(5, 10)
                        TOTAL_TICKETS += add_tickets
                        self.tickets_info["available"] += add_tickets
                        self.tickets_info["total"] += add_tickets
                        self.printed_tickets += add_tickets
                        logger.info(f'Director printed +{add_tickets} tickets. '
                                    f'Total available: {TOTAL_TICKETS}')
                        time.sleep(1)

        logger.info(f'Director finished. Printed total: {self.printed_tickets}')


class Seller(threading.Thread):
    def __init__(self, semaphore: threading.Semaphore, tickets_info: Dict[str, int]) -> None:
        super().__init__()
        self.sem: threading.Semaphore = semaphore
        self.tickets_info: Dict[str, int] = tickets_info
        self.tickets_sold: int = 0
        logger.info('Seller started work')

    def run(self) -> None:
        global TOTAL_TICKETS
        is_running: bool = True
        while is_running:
            self.random_sleep()
            with self.sem:
                if TOTAL_TICKETS <= 0:
                    break
                self.tickets_sold += 1
                TOTAL_TICKETS -= 1
                self.tickets_info["available"] -= 1
                logger.info(f'{self.name} sold one; {TOTAL_TICKETS} left')
            is_running = self.tickets_info["total"] < MAX_SEATS
        logger.info(f'Seller {self.name} sold {self.tickets_sold} tickets')

    def random_sleep(self) -> None:
        time.sleep(random.randint(0, 1))


def main() -> None:
    semaphore: threading.Semaphore = threading.Semaphore(3)
    tickets_info: Dict[str, int] = {"available": TOTAL_TICKETS, "total": TOTAL_TICKETS}

    director = Director(semaphore, tickets_info)
    director.start()

    sellers: List[Seller] = []
    for _ in range(4):
        seller = Seller(semaphore, tickets_info)
        seller.start()
        sellers.append(seller)

    director.join()
    for seller in sellers:
        seller.join()

    logger.info("Cinema closed!")


if __name__ == '__main__':
    main()