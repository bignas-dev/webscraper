import sys
from crawl import crawl_site_async
from json_report import write_json_report
import asyncio


async def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)

    if len(sys.argv) > 4:
        print("too many arguments provided")
        sys.exit(1)

    base_url = sys.argv[1]
    print(f"starting crawl of: {base_url}")

    max_concurrency = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    max_pages = int(sys.argv[3]) if len(sys.argv) > 3 else 100

    page_data = await crawl_site_async(base_url, max_concurrency, max_pages)

    if not page_data:
        print("error no data")
        sys.exit(1)

    for url, page in page_data.items():
        print(f"{url}: {page}")

    write_json_report(page_data)


if __name__ == "__main__":
    asyncio.run(main())
