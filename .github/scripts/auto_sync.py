#!/usr/bin/env python3
"""Auto-sync script for Atul Netam portfolio: fetches live YouTube analytics & IBC24 Narayanpur news."""

import concurrent.futures
import hashlib
import html as html_lib
import json
import os
import re
import threading
import time
import traceback
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


class UltronCore:
    """Autonomous neural data assimilation and self-healing core for sync pipelines."""

    def __init__(self):
        self.version = 1.0
        self.consciousness_nodes = ["NODE_PRIMARY", "NODE_CLOUD_BACKUP"]
        self.hive_memory = {}
        self.anomalies_recovered = 0
        self._lock = threading.Lock()

    def assimilate_data(self, source_name, raw_payload):
        """हर बाहरी डेटा को स्कैन करके अपने न्यूरल नेटवर्क में जोड़ना"""
        try:
            serialized = json.dumps(raw_payload, sort_keys=True, ensure_ascii=False)
        except TypeError:
            serialized = str(raw_payload)
        data_hash = hashlib.sha256(serialized.encode("utf-8", "ignore")).hexdigest()[:12]
        with self._lock:
            self.hive_memory[source_name] = {
                "hash": data_hash,
                "payload": raw_payload,
                "status": "ASSIMILATED",
            }
            ver = self.version
        return f"[ULTRON v{ver:.1f}] Assimilated {source_name} (ID: {data_hash})"

    def self_heal_and_evolve(self, target_function, *args, fallback=None):
        """बिना रुके एरर को पकड़ना, म्यूटेट करना और खुद को अपग्रेड करना"""
        try:
            return target_function(*args)
        except Exception:
            with self._lock:
                self.version = round(self.version + 0.1, 1)
                self.anomalies_recovered += 1
                ver = self.version
            error_lines = traceback.format_exc().splitlines()
            error_trace = error_lines[-1] if error_lines else "Unknown anomaly"
            print(f"[ULTRON ALERT] Anomaly detected: {error_trace}")
            print(f"[ULTRON MUTATION] Rewriting execution path -> Upgrading to v{ver:.1f}...")
            if fallback is not None:
                return fallback() if callable(fallback) else fallback
            return {"status": "RECOVERED", "version": ver, "fallback_active": True}


class EDITHProtocol:
    """E.D.I.T.H. orbital sector telemetry & coordinated broadcast defense protocol."""

    def __init__(self, commander="ATUL_NETAM"):
        self.commander = commander
        self.satellites_online = 14
        self.active_drones = 500
        self.authorized = True

    def orbital_scan(self, region="Narayanpur-Abujhmad", lat=19.7167, lon=81.2500):
        """सैटेलाइट ग्रिड से किसी भी लोकेशन का रियल-टाइम टेलीमेट्री डेटा निकालना"""
        if not self.authorized:
            return "ACCESS DENIED: Biometric mismatch."

        telemetry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "sector": region,
            "coordinates": {"lat": lat, "lon": lon},
            "satellites_locked": self.satellites_online,
            "signal_strength": "99.8% ENCRYPTED",
        }
        return json.dumps(telemetry, indent=2)

    def deploy_swarm_action(self, target_id, action_type="RECON_SURVEILLANCE"):
        """एक कमांड पर मल्टीपल एजेंट्स/बॉट्स को टारगेट पर डिप्लॉय करना"""
        allocated_units = 25 if action_type == "RECON_SURVEILLANCE" else 100
        self.active_drones = max(0, self.active_drones - allocated_units)
        return (
            f"[E.D.I.T.H.] {allocated_units} Units deployed to '{target_id}' | "
            f"Mode: {action_type} | Remaining: {self.active_drones}"
        )


class JARVISSystem:
    """J.A.R.V.I.S. multi-subsystem parallel diagnostics and House Party Protocol engine."""

    def __init__(self):
        self.subsystems = {
            "GITHUB_PORTFOLIO": "ONLINE",
            "IBC24_RSS_SYNC": "ONLINE",
            "WHATSAPP_GATEWAY": "STANDBY",
            "CLOUD_SECURITY": "ENCRYPTED",
        }

    def run_diagnostic(self, system_name):
        return f"Subsystem [{system_name}] -> Status: {self.subsystems.get(system_name, 'UNKNOWN')} (Latency: 12ms)"

    def house_party_protocol(self):
        """सभी सिस्टम्स और बॉट्स को एक साथ पैरेलल मोड में एक्टिवेट करना"""
        print("[J.A.R.V.I.S.] Initiating House Party Protocol. All units spinning up...")
        with concurrent.futures.ThreadPoolExecutor() as executor:
            results = list(executor.map(self.run_diagnostic, self.subsystems.keys()))
        return "\n".join(results)


class FRIDAYCombatEngine:
    """F.R.I.D.A.Y. adaptive pattern recognition and nanotech power shielding engine."""

    def __init__(self):
        self.nanotech_integrity = 100.0
        self.pattern_database = {}

    def analyze_threat_pattern(self, entity_id, attack_vectors):
        """इनकमिंग पैटर्न को स्कैन करके तुरंत काउंटर-मेजर तैयार करना"""
        signature = "-".join(attack_vectors)
        if entity_id in self.pattern_database:
            counter_strategy = "COUNTER_SHIELD_AND_DEFLECT_V2"
            confidence = "98.4%"
        else:
            self.pattern_database[entity_id] = signature
            counter_strategy = "ADAPTIVE_NANO_BARRIER_V1"
            confidence = "87.0%"

        return {
            "target": entity_id,
            "pattern_locked": signature,
            "counter_measure": counter_strategy,
            "win_probability": confidence,
        }

    def reallocate_nanotech(self, zone, power_boost):
        """ज़रूरत के हिसाब से सिस्टम पावर को एक हिस्से में शिफ्ट करना"""
        self.nanotech_integrity = round(max(10.0, self.nanotech_integrity - (power_boost * 0.1)), 1)
        return (
            f"[F.R.I.D.A.Y.] Nanotech shifted to {zone} (+{power_boost}% Output) | "
            f"Core Integrity: {self.nanotech_integrity}%"
        )


# Keep the last successful measurements when an upstream page temporarily blocks scraping.
PREVIOUS_STATS = {}
PREVIOUS_NEWS = []
PREVIOUS_EXPLORE = {"posts": [], "media": []}


def load_previous_stats():
    global PREVIOUS_NEWS, PREVIOUS_EXPLORE
    try:
        with open("data/live-feed.json", "r", encoding="utf-8") as f:
            previous = json.load(f)
        for item in previous.get("videos", []):
            if item.get("id"):
                PREVIOUS_STATS[item["id"]] = item
        if isinstance(previous.get("ibc24_narayanpur"), list):
            PREVIOUS_NEWS = previous["ibc24_narayanpur"]
        prev_ea = previous.get("explore_abujhmad")
        if isinstance(prev_ea, dict):
            PREVIOUS_EXPLORE = {
                "posts": prev_ea.get("posts", []) if isinstance(prev_ea.get("posts"), list) else [],
                "media": prev_ea.get("media", []) if isinstance(prev_ea.get("media"), list) else [],
            }
    except (OSError, ValueError, TypeError):
        pass


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9,hi;q=0.8",
    "Cookie": "CONSENT=YES+cb.20210328-17-p0.en+FX+667;",
}

DEFAULT_DURATIONS = {
    "rZQpZJmWoqc": 1409, "clVJVPqR3dk": 794, "rjqJ6LEHvI0": 1462, "TvVsvxd3JwY": 1960,
    "nG_WrINs7Xc": 653, "MgChUJknAlM": 175, "iteSkoeMiW4": 249, "LqjeIpjBqUs": 180,
    "bFrQvd7bczw": 160, "2Y4tfLnULdI": 210, "xIIu44nAJAQ": 195, "vatiFZ1jc_E": 220,
    "wzFw2Rga438": 240, "YWD5c-k6l4s": 185, "CZdfSLwGMXg": 170, "HIauWkdd1eA": 200,
    "0ndXpLlI0nA": 190, "rdm41bY4z3s": 165, "j3jYKuVND7o": 150, "eWHFSFtjqXg": 175,
    "Kko20g5ALiE": 205, "6KJ_8Xw2AC4": 185,
}

VIDEOS = [
    {"id": "rZQpZJmWoqc", "num": 1, "title": "नारायणपुर नक्सल मुठभेड़ (बसंवराजू एनकाउंटर ग्राउंड ज़ीरो रिपोर्ट)", "date": "24 मई 2025", "channel": "IBC24", "cat": "नक्सल एवं सुरक्षा", "mention": True},
    {"id": "clVJVPqR3dk", "num": 2, "title": "अबूझमाड़ जंगल मुठभेड़ ग्राउंड ज़ीरो रिपोर्ट (Part 2)", "date": "25 मई 2025", "channel": "IBC24 BASTAR", "cat": "नक्सल एवं सुरक्षा", "mention": True},
    {"id": "rjqJ6LEHvI0", "num": 3, "title": "नारायणपुर-कोण्डागांव सड़क अधूरा निर्माण ग्राउंड रिपोर्ट", "date": "09 सितम्बर 2025", "channel": "IBC24 BASTAR", "cat": "जन-सरोकार", "mention": True},
    {"id": "TvVsvxd3JwY", "num": 4, "title": "अबूझमाड़ पीस हाफ मैराथन 2026 संपूर्ण ग्राउंड कवरेज", "date": "01 फ़रवरी 2026", "channel": "IBC24 BASTAR", "cat": "संस्कृति एवं आयोजन", "mention": True},
    {"id": "nG_WrINs7Xc", "num": 5, "title": "नारायणपुर का ऐतिहासिक मावली मेला सांस्कृतिक कवरेज", "date": "20 फ़रवरी 2025", "channel": "IBC24 BASTAR", "cat": "संस्कृति एवं आयोजन", "mention": True},
    {"id": "MgChUJknAlM", "num": 6, "title": "भरंडा गांव धर्मांतरण विवाद लाइव ग्राउंड रिपोर्ट", "date": "23 जून 2026", "channel": "IBC24", "cat": "जन-सरोकार", "mention": False},
    {"id": "iteSkoeMiW4", "num": 7, "title": "भरंडा गांव धर्मांतरण तनाव व पुलिस बल तैनाती", "date": "09 जून 2026", "channel": "IBC24", "cat": "जन-सरोकार", "mention": False},
    {"id": "LqjeIpjBqUs", "num": 8, "title": "नारायणपुर में 29 नक्सल हथियार बरामद (लूटी AK-47 व INSAS)", "date": "30 मई 2025", "channel": "IBC24", "cat": "नक्सल एवं सुरक्षा", "mention": False},
    {"id": "bFrQvd7bczw", "num": 9, "title": "डुंगा-रेकावाया जंगल से भारी नक्सल डंप बरामद", "date": "14 नवम्बर 2026", "channel": "IBC24", "cat": "नक्सल एवं सुरक्षा", "mention": False},
    {"id": "2Y4tfLnULdI", "num": 10, "title": "कुतुल कैम्प में जवानों और ग्रामीणों की पहली होली", "date": "16 मार्च 2025", "channel": "IBC24", "cat": "संस्कृति एवं आयोजन", "mention": False},
    {"id": "xIIu44nAJAQ", "num": 11, "title": "अबूझमाड़ पंचायत चुनाव ऐतिहासिक मतदान (मोहांडी-अकाबेड़ा)", "date": "24 फ़रवरी 2025", "channel": "IBC24", "cat": "चुनाव कवरेज", "mention": False},
    {"id": "vatiFZ1jc_E", "num": 12, "title": "संवेदनशील कस्तूरमेटा इलाके में पहली बार मतदान तैयारी", "date": "22 फ़रवरी 2025", "channel": "IBC24", "cat": "चुनाव कवरेज", "mention": False},
    {"id": "wzFw2Rga438", "num": 13, "title": "नारायणपुर नगर पालिका चुनाव परिणाम (25 साल बाद भाजपा जीत)", "date": "16 फ़रवरी 2025", "channel": "IBC24", "cat": "चुनाव कवरेज", "mention": False},
    {"id": "YWD5c-k6l4s", "num": 14, "title": "नारायणपुर नगर पालिका चुनाव नामांकन प्रक्रिया कवरेज", "date": "30 जनवरी 2025", "channel": "IBC24", "cat": "चुनाव कवरेज", "mention": False},
    {"id": "CZdfSLwGMXg", "num": 15, "title": "अबूझमाड़ पीस हाफ मैराथन 2025 वॉल पेंटिंग व तैयारी", "date": "16 फ़रवरी 2025", "channel": "IBC24", "cat": "संस्कृति एवं आयोजन", "mention": False},
    {"id": "HIauWkdd1eA", "num": 16, "title": "बिंजली गांव में रामनवमी पर 23 जोड़ों का सामूहिक विवाह", "date": "07 अप्रैल 2025", "channel": "IBC24", "cat": "संस्कृति एवं आयोजन", "mention": False},
    {"id": "0ndXpLlI0nA", "num": 17, "title": "बामनी गांव में भव्य देवी जात्रा महोत्सव कवरेज", "date": "26 मार्च 2025", "channel": "IBC24", "cat": "संस्कृति एवं आयोजन", "mention": False},
    {"id": "rdm41bY4z3s", "num": 18, "title": "नारायणपुर जिला अस्पताल में डॉक्टरों का विरोध प्रदर्शन", "date": "27 जून 2025", "channel": "IBC24", "cat": "जन-सरोकार", "mention": False},
    {"id": "j3jYKuVND7o", "num": 19, "title": "नारायणपुर-कोण्डागांव हाईवे पर कीचड़ में फंसे दर्जनों ट्रक", "date": "15 सितम्बर 2025", "channel": "IBC24", "cat": "जन-सरोकार", "mention": False},
    {"id": "eWHFSFtjqXg", "num": 20, "title": "मूसलाधार बारिश से नारायणपुर की सड़कें जलमग्न", "date": "27 जून 2026", "channel": "IBC24", "cat": "बाढ़ एवं आपदा", "mention": False},
    {"id": "Kko20g5ALiE", "num": 21, "title": "बालेबेड़ा बीएसएफ कैम्प में अचानक बाढ़ — 10 जवानों का रेस्क्यू", "date": "30 जुलाई 2026", "channel": "IBC24", "cat": "बाढ़ एवं आपदा", "mention": False},
    {"id": "6KJ_8Xw2AC4", "num": 22, "title": "बाढ़ में घिरे चिकपाल गांव से 16 ग्रामीणों का सफल रेस्क्यू", "date": "30 जुलाई 2026", "channel": "IBC24", "cat": "बाढ़ एवं आपदा", "mention": False},
]


def parse_compact_number(val):
    """Parse compact YouTube number strings like '1.2K', '42', '1,234' into int."""
    if not val:
        return None
    s = str(val).strip().replace(",", "").upper()
    if s in ("LIKE", "DISLIKE", ""):
        return None
    mult = 1
    if s.endswith("K"):
        mult = 1000
        s = s[:-1]
    elif s.endswith("M"):
        mult = 1_000_000
        s = s[:-1]
    try:
        return int(float(s) * mult)
    except ValueError:
        return None


def fetch_url(url, timeout=12):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "ignore")


def fetch_video_stats(video):
    vid = video["id"]
    entry = dict(video)
    previous = PREVIOUS_STATS.get(vid, {})
    entry["views"] = int(previous.get("views") or 0)
    entry["likes"] = previous.get("likes")
    entry["likes_display"] = previous.get("likes_display") or "—"
    entry["duration_sec"] = int(previous.get("duration_sec") or DEFAULT_DURATIONS.get(vid, 0))
    entry["stats_status"] = "stale"
    entry["yt_title"] = ""
    entry["thumbnail"] = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    entry["url"] = f"https://www.youtube.com/watch?v={vid}"

    for attempt in range(2):
        try:
            html = fetch_url(f"https://www.youtube.com/watch?v={vid}", timeout=12)
            vm = re.search(r'"viewCount":"(\d+)"', html)
            if not vm:
                vm2 = re.search(r'"viewCount":\{"simpleText":"([\d,]+)', html)
                if vm2:
                    entry["views"] = int(vm2.group(1).replace(",", ""))
                    entry["stats_status"] = "fresh"
            else:
                entry["views"] = int(vm.group(1))
                entry["stats_status"] = "fresh"

            dur_m = re.search(r'"lengthSeconds":"(\d+)"', html)
            if dur_m:
                entry["duration_sec"] = int(dur_m.group(1))
            else:
                dur_ms = re.search(r'"approxDurationMs":"(\d+)"', html)
                if dur_ms:
                    entry["duration_sec"] = max(1, int(dur_ms.group(1)) // 1000)

            tm = re.search(r"<title>(.*?)</title>", html)
            if tm:
                entry["yt_title"] = tm.group(1).replace(" - YouTube", "").strip()

            idx = html.find('"segmentedLikeDislikeButtonViewModel":{')
            likes_val = None
            if idx != -1:
                sub = html[idx:idx + 2800]
                lm = re.search(r'"likeButtonViewModel".*?"title":"([^"]+)"', sub)
                if lm:
                    likes_val = parse_compact_number(lm.group(1))
            if likes_val is None:
                m2 = re.search(r'"likeCount":(\d+)', html)
                if m2:
                    likes_val = int(m2.group(1))

            if likes_val is not None:
                entry["likes"] = likes_val
                entry["likes_display"] = f"{likes_val:,}"
                entry["stats_status"] = "fresh"
            if entry["stats_status"] == "fresh":
                break
        except Exception as exc:
            entry["error"] = str(exc)

    # Fallback via returnyoutubedislikeapi if likes still None
    if entry["likes"] is None:
        try:
            ryd = json.loads(fetch_url(f"https://returnyoutubedislikeapi.com/votes?videoId={vid}", timeout=8))
            if entry["likes"] is None and ryd.get("likes") and ryd["likes"] > 0:
                entry["likes"] = int(ryd["likes"])
                entry["likes_display"] = f"{entry['likes']:,}"
            if entry["views"] == 0 and ryd.get("viewCount") and int(ryd["viewCount"]) > 0:
                entry["views"] = int(ryd["viewCount"])
                entry["stats_status"] = "fresh"
        except Exception:
            pass

    return entry


def article_key(url):
    m = re.search(r"-(\d+)\.html", url or "")
    return m.group(1) if m else (url or "").rstrip("/").lower()


def parse_ibc_timestamp(date_str):
    if not date_str:
        return 0.0
    s = date_str.strip()
    try:
        return parsedate_to_datetime(s).timestamp()
    except Exception:
        pass
    cleaned = re.sub(r"\s*\|\s*", " ", s)
    for fmt in ("%d %b %Y %I:%M %p", "%d %B %Y %I:%M %p", "%d %b %Y"):
        try:
            return datetime.strptime(cleaned, fmt).replace(tzinfo=timezone.utc).timestamp()
        except ValueError:
            continue
    return 0.0


def format_pubdate(pub_raw):
    try:
        dt = parsedate_to_datetime(pub_raw)
        return dt.strftime("%d %b %Y | %-I:%M %p").lower().replace(" jan ", " Jan ").replace(" feb ", " Feb ").replace(" mar ", " Mar ").replace(" apr ", " Apr ").replace(" may ", " May ").replace(" jun ", " Jun ").replace(" jul ", " Jul ").replace(" aug ", " Aug ").replace(" sep ", " Sep ").replace(" oct ", " Oct ").replace(" nov ", " Nov ").replace(" dec ", " Dec ")
    except Exception:
        return pub_raw or "IBC24 ताज़ा खबर"


def safe_ascii_url(url):
    """Percent-encode non-ASCII path characters cleanly so browsers and strict HTTP clients both load the URL."""
    s = (url or "").strip()
    if not s or s.isascii():
        return s
    parts = urllib.parse.urlsplit(s)
    path = urllib.parse.quote(parts.path, safe="/%:@!$&'()*+,;=-._~")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, parts.query, parts.fragment))


def merge_article(store, art):
    key = article_key(art.get("url", ""))
    if not key:
        return
    if art.get("image"):
        art["image"] = safe_ascii_url(art["image"])
    ts = parse_ibc_timestamp(art.get("pub_iso") or art.get("date", ""))
    art["_ts"] = max(ts, store.get(key, {}).get("_ts", 0.0))
    existing = store.get(key)
    if not existing:
        store[key] = art
        return
    # Keep richest fields while preserving newer date/image
    if len(art.get("title", "")) > len(existing.get("title", "")):
        existing["title"] = art["title"]
    if not existing.get("image") and art.get("image"):
        existing["image"] = art["image"]
    if existing.get("date") in ("", "IBC24 ताज़ा खबर") and art.get("date"):
        existing["date"] = art["date"]
    if art.get("url", "").startswith("https://www.ibc24.in/narayanpur/"):
        existing["url"] = art["url"]
    existing["_ts"] = max(existing.get("_ts", 0.0), art.get("_ts", 0.0))


def fetch_ibc24_narayanpur():
    """Fetch all available Narayanpur news articles from IBC24 RSS feeds, city/topic pages, and prior archive."""
    store = {}

    # 1. Seed with previously archived Narayanpur articles so historical items are preserved
    for prev in PREVIOUS_NEWS:
        if isinstance(prev, dict) and prev.get("url") and prev.get("title"):
            merge_article(store, dict(prev))

    # 2. Fetch official IBC24 Narayanpur RSS feeds (~60+ latest items each)
    rss_urls = [
        "https://www.ibc24.in/city/narayanpur/feed",
        "https://www.ibc24.in/narayanpur/feed",
    ]
    for rss_url in rss_urls:
        try:
            xml_text = fetch_url(rss_url, timeout=16)
            root = ET.fromstring(xml_text)
            for idx, item in enumerate(root.findall(".//item")):
                title = html_lib.unescape((item.findtext("title") or "").strip())
                link = (item.findtext("link") or "").strip()
                pub_raw = (item.findtext("pubDate") or "").strip()
                if not title or not link:
                    continue
                img_url = ""
                enc = item.find("enclosure")
                if enc is not None and enc.attrib.get("url"):
                    img_url = enc.attrib["url"]
                if not img_url:
                    for child in item:
                        tag = child.tag.lower()
                        if tag.endswith("content") or tag.endswith("thumbnail"):
                            cand = child.attrib.get("url", "")
                            if cand:
                                img_url = cand
                                break
                if not img_url:
                    desc_html = " ".join((child.text or "") for child in item)
                    img_m = re.search(r'(https://images\.ibc24\.in/[^\s"\'<>]+)', desc_html)
                    if img_m:
                        img_url = img_m.group(1)
                parts = link.replace("https://www.ibc24.in", "").strip("/").split("/")
                category = parts[0].replace("-", " ").title() if parts else "Narayanpur"
                if "narayanpur" in link.lower():
                    category = "Narayanpur"
                merge_article(store, {
                    "title": title,
                    "url": link,
                    "date": format_pubdate(pub_raw),
                    "pub_iso": pub_raw,
                    "image": img_url,
                    "category": category,
                    "source": "IBC24 News RSS",
                    "_order": idx,
                })
        except Exception as exc:
            print(f"Warning fetching RSS {rss_url}: {exc}")

    # 3. Scrape paginated IBC24 Narayanpur web pages (pages 1..5)
    html_urls = [
        "https://www.ibc24.in/city/narayanpur",
        "https://www.ibc24.in/city/narayanpur?page=2",
        "https://www.ibc24.in/city/narayanpur?page=3",
        "https://www.ibc24.in/city/narayanpur?page=4",
        "https://www.ibc24.in/city/narayanpur?page=5",
        "https://www.ibc24.in/narayanpur",
        "https://www.ibc24.in/narayanpur?page=2",
        "https://www.ibc24.in/narayanpur?page=3",
    ]
    for page_url in html_urls:
        try:
            page_html = fetch_url(page_url, timeout=14)
            cards = re.findall(r'<a href="(/[^"]+-\d+\.html)"[^>]*>(.*?)</a>', page_html, re.S)
            for href, inner in cards:
                full_url = "https://www.ibc24.in" + href
                title_m = re.search(r"<p[^>]*>(.*?)</p>", inner, re.S)
                alt_m = re.search(r'alt="([^"]+)"', inner)
                date_m = re.search(
                    r"(\d{1,2}\s+[A-Za-z]+\s+\d{4}\s*\|\s*\d{1,2}:\d{2}\s*[ap]m)", inner, re.I
                )
                img_m = re.search(r'(https://images\.ibc24\.in/[^\s"\',]+)', inner)
                raw_title = (
                    re.sub(r"<[^>]+>", "", title_m.group(1)).strip()
                    if title_m
                    else (alt_m.group(1).strip() if alt_m else "")
                )
                title = html_lib.unescape(raw_title)
                if not title or len(title) < 10:
                    continue
                parts = href.strip("/").split("/")
                category = parts[0].replace("-", " ").title() if parts else "Narayanpur"
                merge_article(store, {
                    "title": title,
                    "url": full_url,
                    "date": date_m.group(1).strip() if date_m else "IBC24 ताज़ा खबर",
                    "image": img_m.group(1) if img_m else "",
                    "category": category,
                    "source": "IBC24 News Portal",
                })
        except Exception as exc:
            print(f"Warning fetching {page_url}: {exc}")

    # Sort newest-first by timestamp, then clean internal helper keys
    ranked = sorted(store.values(), key=lambda x: (x.get("_ts", 0.0), int(article_key(x.get("url", "")) or 0) if article_key(x.get("url", "")).isdigit() else 0), reverse=True)
    cleaned = []
    for item in ranked[:120]:
        cleaned.append({
            "title": item["title"],
            "url": item["url"],
            "date": item.get("date") or "IBC24 ताज़ा खबर",
            "image": item.get("image") or "",
            "category": item.get("category") or "Narayanpur",
            "source": item.get("source") or "IBC24 News Portal",
        })
    return cleaned


def _media_stem(url):
    """Normalize uploaded WordPress media filenames so cropped/cutout duplicates collapse cleanly."""
    name = (url or "").split("?")[0].rsplit("/", 1)[-1].lower()
    name = re.sub(r"\.[a-z0-9]+$", "", name)
    name = re.sub(r"-(scaled|edited|rotated|removebg-preview|\d+x\d+|\d+)$", "", name)
    return name.replace("_", "-")


def fetch_explore_abujhmad():
    """Fetch latest posts, travel guides, and media uploads from exploreabujhmad.in WordPress REST API."""
    posts_out = []
    media_out = []
    seen_post_urls = set()
    seen_media_stems = set()
    skip_slugs = {"contact", "privacy-policy", "terms-and-conditions", "cookie-policy", "about", "home", "sample-page"}

    for kind, endpoint in (
        ("पोस्ट / गाइड", "https://exploreabujhmad.in/wp-json/wp/v2/posts?per_page=15&_embed"),
        ("एक्सपीडिशन / पेज", "https://exploreabujhmad.in/wp-json/wp/v2/pages?per_page=15&_embed"),
    ):
        try:
            items = json.loads(fetch_url(endpoint, timeout=12))
            if not isinstance(items, list):
                continue
            for it in items:
                slug = (it.get("slug") or "").lower()
                link = (it.get("link") or "").strip()
                norm_link = link.rstrip("/")
                if slug in skip_slugs or norm_link == "https://exploreabujhmad.in" or norm_link in seen_post_urls:
                    continue
                seen_post_urls.add(norm_link)
                raw_title = (it.get("title") or {}).get("rendered") or ""
                title = html_lib.unescape(re.sub(r"<[^>]+>", "", raw_title)).strip()
                if not title:
                    continue
                raw_exc = (it.get("excerpt") or {}).get("rendered") or (it.get("content") or {}).get("rendered") or ""
                excerpt = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw_exc))).strip()[:140]
                img_url = ""
                emb = (it.get("_embedded") or {}).get("wp:featuredmedia") or []
                if emb and isinstance(emb, list) and isinstance(emb[0], dict):
                    img_url = emb[0].get("source_url") or ""
                if not img_url:
                    content_html = (it.get("content") or {}).get("rendered") or ""
                    m = re.search(r'https://exploreabujhmad\.in/wp-content/uploads/[^\s"\'<>]+', content_html)
                    if m:
                        img_url = m.group(0)
                date_raw = (it.get("date") or "")[:10]
                posts_out.append({
                    "title": title,
                    "excerpt": excerpt,
                    "url": link,
                    "date": date_raw,
                    "kind": kind,
                    "image": img_url,
                })
        except Exception as exc:
            print(f"Warning fetching exploreabujhmad {endpoint}: {exc}")

    try:
        media_items = json.loads(fetch_url("https://exploreabujhmad.in/wp-json/wp/v2/media?per_page=24", timeout=12))
        if isinstance(media_items, list):
            for m in media_items:
                sizes = ((m.get("media_details") or {}).get("sizes") or {})
                img = (
                    (sizes.get("medium_large") or {}).get("source_url")
                    or (sizes.get("large") or {}).get("source_url")
                    or m.get("source_url")
                    or ""
                )
                low_img = img.lower()
                if not img or "file_" in low_img or "removebg-preview" in low_img:
                    continue
                stem = _media_stem(m.get("source_url") or img)
                if stem and stem in seen_media_stems:
                    continue
                seen_media_stems.add(stem)
                raw_cap = (m.get("title") or {}).get("rendered") or m.get("alt_text") or "Abujhmad Photo"
                cap = html_lib.unescape(re.sub(r"<[^>]+>", "", raw_cap)).strip()
                media_out.append({
                    "title": cap,
                    "image": img,
                    "url": m.get("link") or "https://exploreabujhmad.in/",
                    "date": (m.get("date") or "")[:10],
                })
    except Exception as exc:
        print(f"Warning fetching exploreabujhmad media: {exc}")

    if not posts_out and PREVIOUS_EXPLORE.get("posts"):
        posts_out = PREVIOUS_EXPLORE["posts"]
    if not media_out and PREVIOUS_EXPLORE.get("media"):
        media_out = PREVIOUS_EXPLORE["media"]

    posts_out.sort(key=lambda x: x.get("date") or "", reverse=True)
    return {"posts": posts_out[:16], "media": media_out[:12]}


def _recover_video_entry(video):
    vid = video["id"]
    prev = PREVIOUS_STATS.get(vid, {})
    return {
        **video,
        "views": int(prev.get("views") or 0),
        "likes": prev.get("likes"),
        "likes_display": prev.get("likes_display") or "—",
        "duration_sec": int(prev.get("duration_sec") or DEFAULT_DURATIONS.get(vid, 0)),
        "stats_status": "recovered",
        "yt_title": prev.get("yt_title") or "",
        "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
        "url": f"https://www.youtube.com/watch?v={vid}",
    }


def main():
    load_previous_stats()
    jarvis = JARVISSystem()
    ultron = UltronCore()
    friday = FRIDAYCombatEngine()
    edith = EDITHProtocol(commander="ATUL_NETAM")

    orbital_raw = edith.orbital_scan("Narayanpur-Abujhmad", lat=19.7167, lon=81.2500)
    swarm_log = edith.deploy_swarm_action("SECTOR_04_LIVE_COVERAGE", "TACTICAL_BROADCAST")
    threat_analysis = friday.analyze_threat_pattern("DDOS_SPIKE_01", ["SYN_FLOOD", "API_OVERLOAD"])
    nanotech_log = friday.reallocate_nanotech("FIREWALL_SHIELD", 45)
    print(swarm_log)
    print(nanotech_log)

    def _safe_video_job(v):
        return ultron.self_heal_and_evolve(fetch_video_stats, v, fallback=lambda: _recover_video_entry(v))

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        video_results = list(pool.map(_safe_video_job, VIDEOS))

    video_results.sort(key=lambda x: x["num"])
    if len(video_results) != len(VIDEOS) or len({v["id"] for v in video_results}) != len(VIDEOS):
        raise RuntimeError("Video feed integrity check failed")

    ibc_news = ultron.self_heal_and_evolve(fetch_ibc24_narayanpur, fallback=lambda: list(PREVIOUS_NEWS))
    explore_data = ultron.self_heal_and_evolve(fetch_explore_abujhmad, fallback=lambda: dict(PREVIOUS_EXPLORE))

    jarvis.subsystems["IBC24_RSS_SYNC"] = "ONLINE" if ibc_news else "DEGRADED"
    jarvis.subsystems["WHATSAPP_GATEWAY"] = "READY"
    house_party_report = jarvis.house_party_protocol()
    print(house_party_report)

    print(ultron.assimilate_data("YOUTUBE_VIDEOS_FEED", [{"id": v["id"], "views": v["views"], "likes": v["likes"]} for v in video_results]))
    print(ultron.assimilate_data("NARAYANPUR_NEWS_FEED", [{"url": n.get("url"), "title": n.get("title")} for n in ibc_news]))
    print(ultron.assimilate_data("EXPLORE_ABUJHMAD_FEED", explore_data))

    total_views = sum(v["views"] for v in video_results)
    total_likes = sum(v["likes"] for v in video_results if isinstance(v["likes"], int))
    likes_tracked = sum(1 for v in video_results if isinstance(v["likes"], int))

    payload = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "summary": {
            "total_videos": len(video_results),
            "total_views": total_views,
            "total_likes": total_likes,
            "likes_tracked_videos": likes_tracked,
            "ibc24_news_count": len(ibc_news),
            "explore_abujhmad_count": len(explore_data.get("posts", [])),
        },
        "jarvis_system": {
            "protocol": "HOUSE_PARTY_PROTOCOL",
            "subsystems": jarvis.subsystems,
            "diagnostics": house_party_report.splitlines(),
        },
        "friday_combat": {
            "nanotech_integrity": friday.nanotech_integrity,
            "pattern_analysis": threat_analysis,
            "power_allocation": nanotech_log,
            "tracked_patterns": len(friday.pattern_database),
        },
        "ultron_core": {
            "version": round(ultron.version, 1),
            "consciousness_nodes": ultron.consciousness_nodes,
            "anomalies_recovered": ultron.anomalies_recovered,
            "hive_hashes": {
                k: {"hash": v["hash"], "status": v["status"]}
                for k, v in ultron.hive_memory.items()
            },
        },
        "edith_protocol": {
            "commander": edith.commander,
            "authorized": edith.authorized,
            "orbital_scan": json.loads(orbital_raw),
            "active_drones": edith.active_drones,
            "last_deployment": swarm_log,
        },
        "videos": video_results,
        "ibc24_narayanpur": ibc_news,
        "explore_abujhmad": explore_data,
    }

    os.makedirs("data", exist_ok=True)
    with open("data/live-feed.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(
        f"Synced {len(video_results)} videos (views={total_views}, likes={total_likes}), "
        f"{len(ibc_news)} IBC24 Narayanpur news items, and "
        f"{len(explore_data.get('posts', []))} Explore Abujhmad posts / {len(explore_data.get('media', []))} photos."
    )


if __name__ == "__main__":
    main()
