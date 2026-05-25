import asyncio
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from pathlib import Path
from PIL import Image
import io

SAVE_DIR = Path("task2/cats")
SAVE_DIR.mkdir(parents=True, exist_ok=True)
COUNTS = [10, 50, 100]


def make_image_bytes(index: int) -> bytes:
    img = Image.new("RGB", (300, 200), (index * 13 % 255, index * 29 % 255, index * 47 % 255))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def save_bytes(path: Path, data: bytes) -> None:
    with open(path, "wb") as f:
        f.write(data)


def download_sync(index: int) -> tuple[float, float, bool]:
    try:
        download_start = time.perf_counter()
        data = make_image_bytes(index)
        download_time = time.perf_counter() - download_start

        write_start = time.perf_counter()
        path = SAVE_DIR / f"sync_{index}.jpg"
        save_bytes(path, data)
        write_time = time.perf_counter() - write_start

        return download_time, write_time, True
    except Exception as e:
        print(f"Ошибка sync {index}: {e}")
        return 0.0, 0.0, False


def run_threads(count: int) -> dict:
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(download_sync, range(count)))
    total_time = time.perf_counter() - start
    return {
        "approach": "threads",
        "count": count,
        "download_time": sum(r[0] for r in results),
        "write_time": sum(r[1] for r in results),
        "total_time": total_time,
        "success": sum(1 for r in results if r[2]),
    }


def run_processes(count: int) -> dict:
    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(download_sync, range(count)))
    total_time = time.perf_counter() - start
    return {
        "approach": "processes",
        "count": count,
        "download_time": sum(r[0] for r in results),
        "write_time": sum(r[1] for r in results),
        "total_time": total_time,
        "success": sum(1 for r in results if r[2]),
    }


async def download_async(index: int) -> tuple[float, float, bool]:
    try:
        download_start = time.perf_counter()
        data = await asyncio.to_thread(make_image_bytes, index)
        download_time = time.perf_counter() - download_start

        path = SAVE_DIR / f"async_{index}.jpg"
        write_start = time.perf_counter()
        await asyncio.to_thread(save_bytes, path, data)
        write_time = time.perf_counter() - write_start

        return download_time, write_time, True
    except Exception as e:
        print(f"Ошибка async {index}: {e}")
        return 0.0, 0.0, False


async def run_async(count: int) -> dict:
    start = time.perf_counter()
    results = await asyncio.gather(*(download_async(i) for i in range(count)))
    total_time = time.perf_counter() - start
    return {
        "approach": "coroutines",
        "count": count,
        "download_time": sum(r[0] for r in results),
        "write_time": sum(r[1] for r in results),
        "total_time": total_time,
        "success": sum(1 for r in results if r[2]),
    }


def format_row(row: dict) -> str:
    return (
        f"| {row['approach']} | {row['count']} | "
        f"{row['download_time']:.3f} | {row['write_time']:.3f} | "
        f"{row['total_time']:.3f} | {row['success']} |"
    )


async def main():
    results = []

    for count in COUNTS:
        results.append(await run_async(count))
        results.append(run_threads(count))
        results.append(run_processes(count))

    print("| Approach | Images | Sum download time, sec | Sum write time, sec | Total elapsed, sec | Success |")
    print("|---|---:|---:|---:|---:|---:|")
    for row in results:
        print(format_row(row))


if __name__ == "__main__":
    asyncio.run(main())