from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup


def normalize_link(base_url: str, href: str) -> str | None:
    if not href:
        return None
    if href.startswith("#") or href.startswith("mailto:") or href.startswith("tel:"):
        return None
    return urljoin(base_url, href)


def is_external(base_url: str, link: str) -> bool:
    return urlparse(base_url).netloc != urlparse(link).netloc


def extract_external_links(base_url: str, html: str) -> set[str]:
    soup = BeautifulSoup(html, "html.parser")
    links = set()

    for tag in soup.find_all("a", href=True):
        href = normalize_link(base_url, tag.get("href"))
        if href and is_external(base_url, href):
            links.add(href)

    return links