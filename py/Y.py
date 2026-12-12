# Author: K仔
import json
import re
import time

try:
    import requests
except Exception:
    requests = None

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider:
        pass

M3U_URL = "https://kb.t4tv.hz.cz/live.m3u"
SITE_URL = "https://bbmm3388.github.io/yogurttv-live/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36",
    "Referer": SITE_URL,
}
GROUPS = [
    "全部", "回看", "SGMY", "SGMY_PLUS", "大陸", "台灣", "港澳", "美国", "印尼",
    "英国", "印度", "日本", "韓國", "越南", "泰國", "菲律宾", "加拿大", "澳大利亞",
    "綜合", "音樂", "新聞", "電影", "體育", "NBA", "紀實", "娛樂", "美食", "少兒",
]
PAGE_SIZE = 60


class Spider(BaseSpider):
    def __init__(self):
        self._channels = None
        self._fetched_at = 0

    def getName(self):
        return "YogurtTV"

    def getDependence(self):
        return []

    def init(self, extend=""):
        self.extend = extend

    def destroy(self):
        self._channels = None

    def _fetch_m3u(self):
        last_error = None
        for _ in range(3):
            try:
                if requests is not None:
                    resp = requests.get(M3U_URL, headers=HEADERS, timeout=15)
                    resp.raise_for_status()
                    resp.encoding = "utf-8"
                    return resp.text
                import urllib.request
                req = urllib.request.Request(M3U_URL, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    return resp.read().decode("utf-8", "replace")
            except Exception as exc:
                last_error = exc
                time.sleep(1)
        raise last_error

    def _load_channels(self):
        now = time.time()
        if self._channels is not None and now - self._fetched_at < 600:
            return self._channels
        body = self._fetch_m3u()
        channels = []
        info = None
        for raw in body.splitlines():
            line = raw.strip()
            if not line:
                continue
            if line.startswith("#EXTINF"):
                def attr(key, _line=line):
                    match = re.search(key + r'="([^"]*)"', _line)
                    return match.group(1) if match else ""
                name = line.rsplit(",", 1)[-1].strip() or attr("tvg-name")
                info = {
                    "name": name,
                    "group": attr("group-title") or "其他",
                    "logo": attr("tvg-logo"),
                }
            elif not line.startswith("#") and info:
                info["url"] = line
                if info["name"] and info["url"].startswith("http"):
                    channels.append(info)
                info = None
        if channels:
            self._channels = channels
            self._fetched_at = now
        return channels

    def _vod_item(self, channel):
        return {
            "vod_id": channel["group"] + "|" + channel["url"],
            "vod_name": channel["name"],
            "vod_pic": channel["logo"],
            "vod_remarks": channel["group"],
        }

    def homeContent(self, filter):
        return {
            "class": [{"type_id": group, "type_name": group} for group in GROUPS],
            "filters": {},
        }

    def homeVideoContent(self):
        return self.categoryContent("大陸", "1", False, {})

    def categoryContent(self, tid, pg, filter, extend):
        try:
            page = max(1, int(pg))
        except Exception:
            page = 1
        try:
            channels = self._load_channels()
        except Exception:
            return {"page": page, "pagecount": 1, "limit": PAGE_SIZE, "total": 0, "list": []}
        if tid and tid != "全部":
            channels = [c for c in channels if c["group"] == tid]
        total = len(channels)
        pagecount = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
        start = (page - 1) * PAGE_SIZE
        items = [self._vod_item(c) for c in channels[start:start + PAGE_SIZE]]
        return {
            "page": page,
            "pagecount": pagecount,
            "limit": PAGE_SIZE,
            "total": total,
            "list": items,
        }

    def detailContent(self, ids):
        vod_id = ids[0] if ids else ""
        group_hint, _, play_url = vod_id.partition("|")
        if not play_url:
            play_url = vod_id
            group_hint = ""
        channel = None
        try:
            for item in self._load_channels():
                if item["url"] == play_url and (not group_hint or item["group"] == group_hint):
                    channel = item
                    break
        except Exception:
            channel = None
        if channel is None:
            channel = {"name": "直播频道", "group": group_hint, "logo": "", "url": play_url}
        return {
            "list": [{
                "vod_id": channel["group"] + "|" + channel["url"],
                "vod_name": channel["name"],
                "vod_pic": channel["logo"],
                "vod_remarks": channel["group"],
                "vod_content": channel["group"],
                "vod_play_from": "YogurtTV",
                "vod_play_url": "直播$" + channel["url"],
            }]
        }

    def searchContent(self, key, quick, pg="1"):
        keyword = (key or "").strip().lower()
        try:
            channels = self._load_channels()
        except Exception:
            return {"list": []}
        if keyword:
            channels = [
                c for c in channels
                if keyword in c["name"].lower() or keyword in c["group"].lower()
            ]
        return {"list": [self._vod_item(c) for c in channels[:100]]}

    def playerContent(self, flag, id, vipFlags):
        if not id:
            return {"parse": 0, "playUrl": "", "url": "", "header": dict(HEADERS), "msg": "empty play url"}
        return {
            "parse": 0,
            "playUrl": "",
            "url": id,
            "header": dict(HEADERS),
        }

    def localProxy(self, param):
        return None

    def isVideoFormat(self, url):
        return ".m3u8" in (url or "")

    def manualVideoCheck(self):
        return False

    def action(self, action):
        return ""
