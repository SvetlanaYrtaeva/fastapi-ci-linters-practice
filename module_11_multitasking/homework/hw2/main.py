import requests
import time
import sqlite3
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect('starwars.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS characters
                  (name TEXT, birth_year TEXT, gender TEXT)''')
    conn.commit()
    return conn


def sequential_requests() -> float:
    start_time = time.time()
    conn = init_db()
    cursor = conn.cursor()

    for i in range(1, 21):
        try:
            response = requests.get(f'https://swapi.dev/api/people/{i}/')
            response.raise_for_status()
            data = response.json()

            name = data['name']
            birth_year = data.get('birth_year', 'unknown')
            gender = data.get('gender', 'unknown')

            cursor.execute(
                "INSERT INTO characters (name, birth_year, gender) VALUES (?, ?, ?)",
                (name, birth_year, gender)
            )
            logger.info(f"Sequential: {name}")

        except requests.RequestException as e:
            logger.error(f"Ошибка {i}: {e}")

    conn.commit()
    conn.close()
    elapsed = time.time() - start_time
    logger.info(f"Sequential: {elapsed:.2f} сек")
    return elapsed


def parallel_requests() -> float:
    start_time = time.time()
    conn = init_db()
    cursor = conn.cursor()

    def fetch_person(person_id: int) -> Tuple[str, str, str] | None:
        try:
            response = requests.get(f'https://swapi.dev/api/people/{person_id}/')
            response.raise_for_status()
            data = response.json()
            return (data['name'], data.get('birth_year', 'unknown'), data.get('gender', 'unknown'))
        except:
            return None

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(fetch_person, range(1, 21)))

    for result in results:
        if result:
            cursor.execute("INSERT INTO characters VALUES (?, ?, ?)", result)
            logger.info(f"Parallel: {result[0]}")

    conn.commit()
    conn.close()
    elapsed = time.time() - start_time
    logger.info(f"Parallel: {elapsed:.2f} сек")
    return elapsed


def main() -> None:
    print("=== ТЕСТИРОВАНИЕ ===")
    seq_time = sequential_requests()

    conn = sqlite3.connect('starwars.db')
    conn.execute("DELETE FROM characters")
    conn.commit()
    conn.close()

    par_time = parallel_requests()

    print(f"\nИТОГО:")
    print(f"Последовательные: {seq_time:.2f}с")
    print(f"Параллельные:     {par_time:.2f}с")
    print(f"Ускорение:        {seq_time / par_time:.1f}x")


if __name__ == "__main__":
    main()