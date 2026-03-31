import requests
import time
import sqlite3
import logging
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
from typing import Tuple, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db(db_name: str = 'starwars.db') -> None:
    conn = sqlite3.connect(db_name)
    conn.execute('''CREATE TABLE IF NOT EXISTS characters
                  (name TEXT, birth_year TEXT, gender TEXT)''')
    conn.execute('DELETE FROM characters')
    conn.commit()
    conn.close()


def fetch_character(i: int) -> Tuple[str, str, str] | None:
    url = f'https://swapi.dev/api/people/{i}/'
    try:
        response = requests.get(url)
        if response.status_code == 404:
            logger.warning(f"Персонаж {i} не найден")
            return None
        response.raise_for_status()
        data = response.json()
        return (data['name'], data.get('birth_year', 'unknown'), data.get('gender', 'unknown'))
    except requests.RequestException as e:
        logger.error(f"Ошибка {i}: {e}")
        return None


def save_to_db(items: List[Tuple[str, str, str]], db_name: str = 'starwars.db') -> None:
    valid_items = [item for item in items if item is not None]
    if valid_items:
        conn = sqlite3.connect(db_name)
        conn.executemany('INSERT INTO characters VALUES (?, ?, ?)', valid_items)
        conn.commit()
        conn.close()
        logger.info(f"Сохранено {len(valid_items)} персонажей")


def process_pool_solution() -> float:
    init_db()
    start_time = time.time()

    with Pool(processes=10) as pool:
        characters = pool.map(fetch_character, range(1, 21))

    save_to_db(characters)
    elapsed = time.time() - start_time
    valid_count = len([c for c in characters if c])
    logger.info(f"ProcessPool: {elapsed:.2f}с | {valid_count}/20 персонажей")
    return elapsed


def thread_pool_solution() -> float:
    init_db()
    start_time = time.time()

    with ThreadPoolExecutor(max_workers=20) as executor:
        characters = list(executor.map(fetch_character, range(1, 21)))

    save_to_db(characters)
    elapsed = time.time() - start_time
    valid_count = len([c for c in characters if c])
    logger.info(f"ThreadPool: {elapsed:.2f}с | {valid_count}/20 персонажей")
    return elapsed


def main() -> None:
    print("=== ЗАДАЧА 1: ЗВЁЗДНЫЕ ВОЙНЫ 2 ===\n")

    proc_time = process_pool_solution()
    thread_time = thread_pool_solution()

    print("\n" + "=" * 50)
    print(f"Процессы (Pool):        {proc_time:.2f}с")
    print(f"Потоки (ThreadPool):    {thread_time:.2f}с")
    print(f"Ускорение потоков:      {proc_time / thread_time:.1f}x")

    conn = sqlite3.connect('starwars.db')
    count = conn.execute('SELECT COUNT(*) FROM characters').fetchone()[0]
    print(f"\nВ БД: {count} записей")


if __name__ == "__main__":
    main()