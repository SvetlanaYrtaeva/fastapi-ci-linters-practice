import asyncio
from pathlib import Path
import aiohttp
from crawler import extract_external_links

OUT_FILE = Path("task3/links.txt")
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)


async def fetch_html(session: aiohttp.ClientSession, url: str) -> str | None:
    try:
        async with session.get(url, timeout=20) as response:
            response.raise_for_status()
            return await response.text(errors="ignore")
    except Exception:
        return None


async def crawl(start_urls: list[str], iterations: int = 3):
    seen = set(start_urls)
    current = set(start_urls)
    found = set()

    async with aiohttp.ClientSession() as session:
        for _ in range(iterations):
            pages = await asyncio.gather(*[fetch_html(session, url) for url in current])

            next_level = set()
            for base_url, html in zip(current, pages):
                if not html:
                    continue
                links = extract_external_links(base_url, html)
                next_level.update(links)
                found.update(links)

            current = next_level - seen
            seen.update(current)

    def _write():
        with open(OUT_FILE, "w", encoding="utf-8") as f:
            for link in sorted(found):
                f.write(link + "\n")

    await asyncio.to_thread(_write)


async def main():
    start_urls = ["https://example.com"]
    await crawl(start_urls, iterations=3)


if __name__ == "__main__":
    asyncio.run(main())