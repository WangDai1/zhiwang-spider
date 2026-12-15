"""CLI: python -m cnki --keywords 东盟 越南 -o output/cnki.csv"""
import argparse
import logging
from pathlib import Path

from .config import DEFAULT_KEYWORDS, Settings
from .spider import run


def main() -> None:
    p = argparse.ArgumentParser(prog="cnki", description="CNKI literature list crawler")
    p.add_argument("-k", "--keywords", nargs="+", default=DEFAULT_KEYWORDS,
                   help="keywords to search (default: ASEAN-related list)")
    p.add_argument("-o", "--output", type=Path, default=Path("output/cnki.csv"))
    p.add_argument("--max-pages", type=int, default=None, help="limit pages per keyword")
    p.add_argument("--proxy", default=None, help="override CNKI_PROXY")
    p.add_argument("-v", "--verbose", action="store_true")
    args = p.parse_args()

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    settings = Settings()
    if args.proxy:
        settings.proxy = args.proxy
    run(args.keywords, args.output, settings, args.max_pages)


if __name__ == "__main__":
    main()
