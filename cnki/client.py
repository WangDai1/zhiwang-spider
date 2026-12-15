"""HTTP client for CNKI search + result list pages."""
import logging
import random
import time
import uuid
from typing import Optional
from urllib.parse import urlencode

import requests

from .config import Settings

log = logging.getLogger(__name__)

BASE = "https://kns.cnki.net"
SEARCH_URL = f"{BASE}/kns/request/SearchHandler.ashx"
BRIEF_URL = f"{BASE}/kns/brief/brief.aspx"
REFERER = (
    f"{BASE}/kns/brief/result.aspx?dbprefix=SCDB"
    "&crossDbcodes=CJFQ,CDFD,CMFD,CPFD,IPFD,CCND,CCJD"
)
DB_CATALOG = "中国学术文献网络出版总库"


class CnkiClient:
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": self.settings.user_agent,
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                "Host": "kns.cnki.net",
            }
        )
        self.user_key = str(uuid.uuid4())

    # ------------------------------------------------------------------ utils
    def _cookie(self) -> str:
        base = self.settings.cookie.strip()
        extra = f"cnkiUserKey={self.user_key}"
        return f"{base}; {extra}" if base else extra

    def _sleep(self) -> None:
        time.sleep(random.uniform(self.settings.min_delay, self.settings.max_delay))

    def _request(self, method: str, url: str, **kwargs) -> requests.Response:
        kwargs.setdefault("timeout", self.settings.timeout)
        kwargs.setdefault("proxies", self.settings.proxies)
        last_exc: Optional[Exception] = None
        for attempt in range(1, self.settings.max_retries + 1):
            try:
                resp = self.session.request(method, url, **kwargs)
                resp.raise_for_status()
                return resp
            except requests.RequestException as exc:
                last_exc = exc
                log.warning("request failed (%s/%s): %s", attempt, self.settings.max_retries, exc)
                time.sleep(self.settings.retry_wait if attempt < self.settings.max_retries else 0)
        raise RuntimeError(f"request failed after retries: {url}") from last_exc

    # -------------------------------------------------------------- endpoints
    def search(self, keyword: str) -> None:
        """Submit a keyword search (sets server-side query state for this session)."""
        payload = {
            "action": "",
            "NaviCode": self.settings.navi_code,
            "isinEn": "1",
            "PageName": "ASP.brief_result_aspx",
            "DbPrefix": "SCDB",
            "DbCatalog": DB_CATALOG,
            "ConfigFile": "SCDB.xml",
            "db_opt": "CJFQ,CDFD,CMFD,CPFD,IPFD,CCND,CCJD",
            "txt_2_sel": "KY",
            "txt_2_value1": keyword,
            "txt_2_logical": "and",
            "txt_2_relation": "#CNKI_AND",
            "txt_2_special1": "=",
            "his": "0",
        }
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": BASE,
            "Referer": REFERER,
            "Cookie": self._cookie(),
        }
        self._request("POST", SEARCH_URL, data=urlencode(payload), headers=headers)

    def first_page(self) -> str:
        ts = int(time.time() * 1000)
        params = {
            "pagename": "ASP.brief_result_aspx",
            "isinEn": 1,
            "dbPrefix": "SCDB",
            "dbCatalog": DB_CATALOG,
            "ConfigFile": "SCDB.xml",
            "research": "off",
            "t": ts,
            "keyValue": "",
            "S": 1,
            "sorttype": "",
        }
        headers = {"Referer": REFERER, "Cookie": self._cookie()}
        return self._request("GET", BRIEF_URL, params=params, headers=headers).text

    def page(self, num: int) -> str:
        params = {
            "curpage": num,
            "RecordsPerPage": 50,
            "QueryID": 24,
            "ID": "",
            "turnpage": 1,
            "tpagemode": "L",
            "dbPrefix": "SCDB",
            "Fields": "",
            "DisplayMode": "listmode",
            "PageName": "ASP.brief_result_aspx",
            "isinEn": 1,
        }
        headers = {
            "Referer": f"{BRIEF_URL}?{urlencode(params)}",
            "Upgrade-Insecure-Requests": "1",
            "Cookie": self._cookie(),
        }
        self._sleep()
        return self._request("GET", BRIEF_URL, params=params, headers=headers).text
