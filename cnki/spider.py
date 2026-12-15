"""Crawl orchestration and CSV output."""
import csv
import logging
from pathlib import Path
from typing import Iterable, Optional

from .client import CnkiClient
from .config import Settings
from .parser import FIELDS, parse_rows, parse_total_pages

log = logging.getLogger(__name__)


def crawl_keyword(client: CnkiClient, keyword: str, writer, max_pages: Optional[int] = None) -> int:
    """Crawl all result pages for one keyword. Returns number of rows written."""
    client.search(keyword)
    html = client.first_page()
    total_pages = parse_total_pages(html)
    if total_pages is None:
        log.warning("[%s] no results / pager not found (cookie expired or blocked?)", keyword)
        return 0
    if max_pages:
        total_pages = min(total_pages, max_pages)

    count = 0
    rows = parse_rows(html)
    writer.writerows([[keyword, *r] for r in rows])
    count += len(rows)
    log.info("[%s] page 1/%s: %s rows", keyword, total_pages, len(rows))

    for num in range(2, total_pages + 1):
        try:
            rows = parse_rows(client.page(num))
        except RuntimeError as exc:
            log.error("[%s] page %s failed, stopping this keyword: %s", keyword, num, exc)
            break
        if not rows:
            log.warning("[%s] page %s empty, stopping (likely rate-limited)", keyword, num)
            break
        writer.writerows([[keyword, *r] for r in rows])
        count += len(rows)
        log.info("[%s] page %s/%s: %s rows", keyword, num, total_pages, len(rows))
    return count


def run(keywords: Iterable[str], output: Path, settings: Optional[Settings] = None,
        max_pages: Optional[int] = None) -> int:
    settings = settings or Settings()
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    is_new = not output.exists() or output.stat().st_size == 0
    total = 0
    with output.open("a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["keyword", *FIELDS])
        for kw in keywords:
            client = CnkiClient(settings)  # fresh session per keyword
            total += crawl_keyword(client, kw, writer, max_pages)
            f.flush()
    log.info("done: %s rows -> %s", total, output)
    return total
