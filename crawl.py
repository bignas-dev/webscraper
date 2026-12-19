from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import requests
import asyncio
import aiohttp


def normalize_url(url: str) -> str:
    split_url = urlsplit(url)
    return split_url.netloc + split_url.path


def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    h1_tag = soup.find("h1")
    if h1_tag is not None:
        return h1_tag.get_text()

    h2_tag = soup.find("h2")
    if h2_tag is not None:
        return h2_tag.get_text()

    return ""


def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    main_tag = soup.find("main")
    if main_tag is not None:
        p_tag = main_tag.find("p")
        if p_tag is not None:
            return p_tag.get_text()

    p_tag = soup.find("p")
    if p_tag is not None:
        return p_tag.get_text()

    return ""


def get_urls_from_html(html: str, base_url: str) -> list[str]:
    if not base_url:
        return []
    if base_url[-1] == "/":
        base_url = base_url[:-1]

    soup = BeautifulSoup(html, "html.parser")
    a_tags = soup.find_all("a")

    urls = []
    for tag in a_tags:
        url = tag.get("href")
        if url:
            split_url = urlsplit(url)
            if not split_url.scheme or not split_url.netloc:
                path = split_url.path.removeprefix("/")
                if not path:
                    continue
                urls.append(f"{base_url}/{path}")
            else:
                urls.append(url)

    return urls


def get_images_from_html(html, base_url):
    if not base_url:
        return []
    if base_url[-1] == "/":
        base_url = base_url[:-1]

    soup = BeautifulSoup(html, "html.parser")
    img_tags = soup.find_all("img")

    urls = []
    for tag in img_tags:
        url = tag.get("src")
        if url:
            split_url = urlsplit(url)
            if not split_url.scheme or not split_url.netloc:
                path = split_url.path.removeprefix("/")
                if not path:
                    continue
                urls.append(f"{base_url}/{path}")
            else:
                urls.append(url)

    return urls


def extract_page_data(html: str, page_url: str) -> dict:
    return {
        "url": page_url,
        "heading": get_heading_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, page_url),
        "image_urls": get_images_from_html(html, page_url),
    }


def get_html(url):
    try:
        resp = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
        resp.raise_for_status()
        print(resp.headers)
        assert "text/html" in resp.headers.get("Content-Type").lower(), (
            "invalid mimetype"
        )
        return resp.text
    except Exception as e:
        print(e)
        return ""


def crawl_page(base_url, current_url=None, page_data=None):
    if current_url is None:
        current_url = base_url

    if page_data is None:
        page_data = {}

    base_split_url = urlsplit(base_url)
    current_split_url = urlsplit(current_url)

    if base_split_url.netloc != current_split_url.netloc:
        return

    normalized_url = normalize_url(current_url)
    if normalized_url in page_data:
        return

    html = get_html("https://" + normalized_url)
    print(html)
    data = extract_page_data(html, normalized_url)
    print(data)
    page_data[normalized_url] = data
    print(f"crawled {normalized_url}")

    for url in data.get("outgoing_links", []):
        crawl_page(base_url, url, page_data)

    return page_data


class AsyncCrawler:
    def __init__(self, base_url, base_domain, max_concurrency, max_pages):
        self.base_url = base_url
        self.base_domain = base_domain
        self.page_data = {}
        self.visited = set()
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None
        self.max_pages = max_pages
        self.should_stop = False
        self.all_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop or normalized_url in self.visited:
                return False

            if len(self.visited) >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                return False

            self.visited.add(normalized_url)
            return True

    async def get_html(self, url):
        try:
            async with self.session.get(url) as resp:
                resp.raise_for_status()
                assert "text/html" in resp.headers.get("Content-Type", "").lower(), (
                    "invalid mimetype"
                )
                return await resp.text()
        except Exception as e:
            print(e)
            return ""

    async def crawl_page(self, base_url, current_url=None, page_data=None):
        if self.should_stop:
            return

        if current_url is None:
            current_url = base_url

        if page_data is None:
            page_data = {}

        normalized_url = normalize_url(current_url)
        if normalized_url.split("/", 1)[0] != self.base_domain:
            return

        if not await self.add_page_visit(normalized_url):
            return

        async with self.semaphore:
            html = await self.get_html("https://" + normalized_url)

        data = extract_page_data(html, normalized_url)

        async with self.lock:
            page_data[normalized_url] = data

        print(f"crawled {normalized_url}")

        tasks = []
        for url in data.get("outgoing_links", []):
            tasks.append(asyncio.create_task(self.crawl_page(base_url, url, page_data)))

        return await asyncio.gather(*tasks)

    async def crawl(self):
        await self.crawl_page(self.base_url, self.base_url, self.page_data)
        return self.page_data


async def crawl_site_async(base_url, max_concurrency=5, max_pages=100):
    normalized_base = normalize_url(base_url)
    domain = normalized_base.split("/", 1)[0]
    async with AsyncCrawler(
        normalized_base, domain, max_concurrency, max_pages
    ) as crawler:
        return await crawler.crawl()
