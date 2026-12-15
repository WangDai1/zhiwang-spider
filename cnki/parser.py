"""HTML parsing for CNKI result list pages."""
import re
from typing import List, Optional

from lxml import etree

FIELDS = ["title", "author", "source", "public_date"]


def _clean(parts: List[str]) -> str:
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def parse_rows(html: str) -> List[List[str]]:
    """Return [[title, author, source, public_date], ...] for one result page."""
    tree = etree.HTML(html.replace("TR", "tr"))
    if tree is None:
        return []
    rows = []
    for tr in tree.xpath("//table[@class='GridTableContent']//tr")[1:]:
        row = [
            _clean(tr.xpath(".//td[2]//text()")),
            _clean(tr.xpath(".//td[@class='author_flag']//text()")),
            _clean(tr.xpath(".//td[4]//text()")),
            _clean(tr.xpath(".//td[5]//text()")),
        ]
        if row[0]:
            rows.append(row)
    return rows


def parse_total_pages(html: str) -> Optional[int]:
    """Total number of result pages, or None if the page has no pager."""
    tree = etree.HTML(html)
    if tree is None:
        return None
    marks = tree.xpath("//span[@class='countPageMark']/text()")
    if not marks:
        return None
    m = re.search(r"/\s*(\d+)", marks[0])
    return int(m.group(1)) if m else None
