import asyncio
from pathlib import Path

import aiohttp

SAVE_DIR = Path("task1/cats")
SAVE_DIR.mkdir(parents=True, exist_ok=True)


async def save_file(path: Path, data: bytes):
    def _write():
        with open(path, "wb") as f:
            f.write(data)

    await asyncio.to_thread(_write)


async def download_cat(session: aiohttp.ClientSession, index: int):
    url = "https://placehold.co/600x400.jpg"
    try:
        async with session.get(url) as response:
            response.raise_for_status()
            data = await response.read()

        file_path = SAVE_DIR / f"cat_{index}.jpg"
        await save_file(file_path, data)
        print(f"saved cat_{index}.jpg")

    except asyncio.TimeoutError:
        print(f"timeout while downloading cat_{index}")
    except Exception as e:
        print(f"error while downloading cat_{index}: {e}")


async def main():
    timeout = aiohttp.ClientTimeout(total=60, sock_read=60)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        await download_cat(session, 1)


if __name__ == "__main__":
    asyncio.run(main())