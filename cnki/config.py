"""Configuration loaded from environment variables / .env file."""
import os
from dataclasses import dataclass, field
from pathlib import Path


def _load_dotenv(path: Path = Path(".env")) -> None:
    """Minimal .env loader (no extra dependency)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

DEFAULT_KEYWORDS = [
    "东盟", "东南亚国家联盟", "ASEAN", "Southeast Asia",
    "文莱", "柬埔寨", "印度尼西亚", "老挝", "马来西亚",
    "缅甸", "菲律宾", "新加坡", "泰国", "越南",
]


@dataclass
class Settings:
    # Optional raw Cookie header copied from a browser session.
    cookie: str = field(default_factory=lambda: os.getenv("CNKI_COOKIE", ""))
    user_agent: str = field(default_factory=lambda: os.getenv("CNKI_USER_AGENT", DEFAULT_USER_AGENT))
    # e.g. http://127.0.0.1:7890 ; empty = no proxy
    proxy: str = field(default_factory=lambda: os.getenv("CNKI_PROXY", ""))
    # Subject navigation codes used by the search request.
    navi_code: str = field(default_factory=lambda: os.getenv("CNKI_NAVI_CODE", "G107,G108,H122"))
    min_delay: float = field(default_factory=lambda: float(os.getenv("CNKI_MIN_DELAY", "8")))
    max_delay: float = field(default_factory=lambda: float(os.getenv("CNKI_MAX_DELAY", "16")))
    retry_wait: float = field(default_factory=lambda: float(os.getenv("CNKI_RETRY_WAIT", "60")))
    max_retries: int = field(default_factory=lambda: int(os.getenv("CNKI_MAX_RETRIES", "3")))
    timeout: float = field(default_factory=lambda: float(os.getenv("CNKI_TIMEOUT", "30")))

    @property
    def proxies(self):
        return {"http": self.proxy, "https": self.proxy} if self.proxy else None
