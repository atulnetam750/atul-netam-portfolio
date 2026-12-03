"""Hashing, number bases, roman numerals, dates and time zones."""
import calendar
import datetime as dt
import hashlib
import hmac
import re
import zlib

from .core import Skip, T, skill

# ---- hashes
ALGOS = ["md5", "sha1", "sha224", "sha256", "sha384", "sha512", "sha3_256", "sha3_512", "blake2b", "blake2s"]
KNOWN = {"md5": "900150983cd24fb0d6963f7d28e17f72", "sha1": "a9993e364706816aba3e25717850c26c9cd0d89d",
         "sha256": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"}
for al in ALGOS:
    tests = [T("abc", hashlib.new(al, b"abc").hexdigest())] + ([T("abc", KNOWN[al])] if al in KNOWN else [])
    skill("hash-%s-text" % al.replace("_", "-"), "hash", "%s of text" % al.upper(), "Hex digest of the input text using %s." % al,
          (lambda t, a, al=al: hashlib.new(al, t.encode()).hexdigest()), tests, [al, "digest"])

    def _file(t, a, al=al):
        h = hashlib.new(al)
        with open(t.strip(), "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    skill("hash-%s-file" % al.replace("_", "-"), "hash", "%s of a file" % al.upper(), "Hex digest of a file (input = path) using %s." % al, _file,
          [T(__file__, hashlib.new(al, open(__file__, "rb").read()).hexdigest())], [al, "file", "checksum"], inputs="file path")
skill("hash-crc32", "hash", "CRC32", "CRC32 checksum (hex).", lambda t, a: format(zlib.crc32(t.encode()) & 0xffffffff, "08x"), [T("123456789", "cbf43926")], ["crc"])
skill("hash-adler32", "hash", "Adler-32", "Adler-32 checksum (hex).", lambda t, a: format(zlib.adler32(t.encode()) & 0xffffffff, "08x"), [T("Wikipedia", "11e60398")], ["adler"])
for al in ("sha1", "sha256", "sha512"):
    skill("hmac-%s" % al, "hash", "HMAC-%s" % al.upper(), "HMAC of text with arg key.", (lambda t, a, al=al: hmac.new(a["key"].encode(), t.encode(), al).hexdigest()),
          [T("The quick brown fox jumps over the lazy dog", hmac.new(b"key", b"The quick brown fox jumps over the lazy dog", al).hexdigest(), key="key")], ["hmac", "mac"])
skill("hmac-sha256-verify", "hash", "Verify HMAC-SHA256 (constant time)", "Input: text on line 1, hex mac on line 2; arg key.",
      lambda t, a: str(hmac.compare_digest(hmac.new(a["key"].encode(), t.split("\n")[0].encode(), "sha256").hexdigest(), t.split("\n")[1].strip())).lower(),
      [T("msg\n" + hmac.new(b"k", b"msg", "sha256").hexdigest(), "true", key="k"), T("msg\n00", "false", key="k")], ["hmac", "verify"])

# ---- bases
BASES = {"bin": 2, "oct": 8, "dec": 10, "hex": 16, "b36": 36}
DIG = "0123456789abcdefghijklmnopqrstuvwxyz"


def _to(n, b):
    if n == 0:
        return "0"
    s, neg = "", n < 0
    n = abs(n)
    while n:
        s = DIG[n % b] + s
        n //= b
    return ("-" if neg else "") + s


def _clean(t, base):
    t = t.strip().lower().replace("_", "")
    return re.sub(r"^(-?)0[xbo]", r"\1", t) if base in (2, 8, 16) else t


for a_, ba in BASES.items():
    for b_, bb in BASES.items():
        if a_ != b_:
            tests = [T(_to(255, ba), _to(255, bb))]
            skill("base-%s-to-%s" % (a_, b_), "number-base", "%s to %s" % (a_, b_), "Convert integers from base %d to base %d." % (ba, bb),
                  (lambda t, a, ba=ba, bb=bb: _to(int(_clean(t, ba), ba), bb)), tests, ["base", a_, b_])
# exact anchors for the most used pairs (checked via direct calls)
from .core import REGISTRY  # noqa: E402
REGISTRY["base-dec-to-hex"].tests = [T("255", "ff"), T("0", "0"), T("4096", "1000")]
REGISTRY["base-hex-to-dec"].tests = [T("ff", "255"), T("0xFF", "255")]
REGISTRY["base-dec-to-bin"].tests = [T("10", "1010")]
REGISTRY["base-bin-to-dec"].tests = [T("1010", "10"), T("0b1111", "15")]
REGISTRY["base-dec-to-oct"].tests = [T("8", "10")]
REGISTRY["base-oct-to-dec"].tests = [T("17", "15")]
REGISTRY["base-dec-to-b36"].tests = [T("35", "z"), T("36", "10")]
REGISTRY["base-hex-to-bin"].tests = [T("f", "1111")]
REGISTRY["base-bin-to-hex"].tests = [T("11111111", "ff")]
ROM = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def _roman(n):
    n, s = int(n), ""
    assert 0 < n < 4000
    for v, r in ROM:
        while n >= v:
            s, n = s + r, n - v
    return s


def _unroman(r):
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    t = 0
    for i, c in enumerate(r.strip().upper()):
        v = vals[c]
        t += -v if i + 1 < len(r.strip()) and vals[r.strip().upper()[i + 1]] > v else v
    return str(t)


skill("int-to-roman", "number-base", "Integer to Roman numeral", "1-3999.", lambda t, a: _roman(t), [T("1994", "MCMXCIV"), T("4", "IV")], ["roman"])
skill("roman-to-int", "number-base", "Roman numeral to integer", "Parse a Roman numeral.", lambda t, a: _unroman(t), [T("MCMXCIV", "1994"), T("IX", "9")], ["roman"])
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def _words(n):
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000:
        return ONES[n // 100] + " hundred" + (" " + _words(n % 100) if n % 100 else "")
    if n < 10**6:
        return _words(n // 1000) + " thousand" + (" " + _words(n % 1000) if n % 1000 else "")
    return _words(n // 10**6) + " million" + (" " + _words(n % 10**6) if n % 10**6 else "")


skill("number-to-words", "number-base", "Number to English words", "0 to 999,999,999.", lambda t, a: _words(int(t)), [T("1234", "one thousand two hundred thirty-four"), T("0", "zero"), T("2000000", "two million")], ["words"])

# ---- dates
D = lambda s: dt.date.fromisoformat(s.strip()[:10])
skill("iso-to-epoch", "datetime", "ISO time to Unix epoch", "Seconds since 1970 (UTC if no zone).", lambda t, a: str(int(dt.datetime.fromisoformat(t.strip().replace("Z", "+00:00")).replace(tzinfo=dt.datetime.fromisoformat(t.strip().replace("Z", "+00:00")).tzinfo or dt.timezone.utc).timestamp())), [T("1970-01-02T00:00:00Z", "86400")], ["epoch"])
skill("epoch-to-iso", "datetime", "Unix epoch (s) to ISO", "UTC ISO-8601.", lambda t, a: dt.datetime.fromtimestamp(int(float(t)), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), [T("86400", "1970-01-02T00:00:00Z")], ["epoch"])
skill("epoch-ms-to-iso", "datetime", "Unix epoch (ms) to ISO", "UTC ISO-8601.", lambda t, a: dt.datetime.fromtimestamp(int(float(t)) / 1000, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z", [T("86400500", "1970-01-02T00:00:00.500Z")], ["epoch"])
skill("unix-time-now", "datetime", "Current Unix time", "Seconds.", lambda t, a: str(int(dt.datetime.now(dt.timezone.utc).timestamp())), [T("", r"^\d{10}$", mode="regex")], ["now"])
skill("day-of-week", "datetime", "Day of week for a date", "Name of the weekday.", lambda t, a: D(t).strftime("%A"), [T("2024-02-29", "Thursday")], ["weekday"])
skill("days-between", "datetime", "Days between two dates (two lines)", "Absolute days.", lambda t, a: str(abs((D(t.split("\n")[1]) - D(t.split("\n")[0])).days)), [T("2024-01-01\n2024-03-01", "60")], ["diff"])
skill("add-days", "datetime", "Add days to a date (arg: days)", "Date arithmetic.", lambda t, a: (D(t) + dt.timedelta(days=int(a.get("days", 1)))).isoformat(), [T("2024-01-31", "2024-02-01", days="1"), T("2024-03-01", "2024-02-29", days="-1")], ["add"])


def _addm(t, a):
    d = D(t)
    m = d.month - 1 + int(a.get("months", 1))
    y, mo = d.year + m // 12, m % 12 + 1
    return dt.date(y, mo, min(d.day, calendar.monthrange(y, mo)[1])).isoformat()


skill("add-months", "datetime", "Add months (arg: months), clamped to month end", "Calendar-safe.", _addm, [T("2024-01-31", "2024-02-29", months="1"), T("2024-11-30", "2025-02-28", months="3")], ["add"])
skill("is-weekend", "datetime", "Is the date a weekend?", "true/false.", lambda t, a: str(D(t).weekday() >= 5).lower(), [T("2024-03-02", "true"), T("2024-03-04", "false")], ["weekend"])
skill("iso-week-number", "datetime", "ISO week number", "1-53.", lambda t, a: str(D(t).isocalendar()[1]), [T("2024-01-01", "1"), T("2021-01-03", "53")], ["week"])
skill("quarter-of-date", "datetime", "Calendar quarter", "Q1-Q4.", lambda t, a: "Q%d" % ((D(t).month - 1) // 3 + 1), [T("2024-05-10", "Q2")], ["quarter"])
skill("days-in-month", "datetime", "Days in a month (YYYY-MM)", "28-31.", lambda t, a: str(calendar.monthrange(int(t.strip()[:4]), int(t.strip()[5:7]))[1]), [T("2024-02", "29"), T("2023-02", "28")], ["calendar"])
skill("is-leap-year", "datetime", "Leap year check", "true/false.", lambda t, a: str(calendar.isleap(int(t.strip()[:4]))).lower(), [T("2024", "true"), T("1900", "false"), T("2000", "true")], ["leap"])


def _age(t, a):
    b, on = D(t), D(a["on"]) if a.get("on") else dt.date.today()
    return str(on.year - b.year - ((on.month, on.day) < (b.month, b.day)))


skill("age-from-birthdate", "datetime", "Age in years (arg: on=YYYY-MM-DD)", "Whole years.", _age, [T("2000-02-29", "23", on="2024-02-28"), T("2000-02-29", "24", on="2024-02-29")], ["age"])
skill("format-date", "datetime", "Format a date (arg: fmt strftime)", "Custom format.", lambda t, a: D(t).strftime(a.get("fmt", "%d %b %Y")), [T("2024-07-04", "04 Jul 2024"), T("2024-07-04", "2024/07/04", fmt="%Y/%m/%d")], ["strftime"])
FIELDS = ["minute", "hour", "day-of-month", "month", "day-of-week"]
skill("cron-explain", "datetime", "Explain a 5-field cron expression", "Plain-language breakdown.", lambda t, a: "\n".join("%s: %s" % (n, "every" if f == "*" else ("every %s" % f[2:] if f.startswith("*/") else f)) for n, f in zip(FIELDS, t.split())) if len(t.split()) == 5 else "invalid: need 5 fields", [T("*/5 0 * * 1", "minute: every 5\nhour: 0\nday-of-month: every\nmonth: every\nday-of-week: 1"), T("* *", "invalid", mode="contains")], ["cron"])

# ---- time zones (40 cities)
ZONES = {"utc": "UTC", "london": "Europe/London", "paris": "Europe/Paris", "berlin": "Europe/Berlin", "madrid": "Europe/Madrid", "rome": "Europe/Rome", "amsterdam": "Europe/Amsterdam", "stockholm": "Europe/Stockholm", "athens": "Europe/Athens", "istanbul": "Europe/Istanbul", "moscow": "Europe/Moscow", "cairo": "Africa/Cairo", "lagos": "Africa/Lagos", "nairobi": "Africa/Nairobi", "johannesburg": "Africa/Johannesburg", "dubai": "Asia/Dubai", "karachi": "Asia/Karachi", "delhi": "Asia/Kolkata", "dhaka": "Asia/Dhaka", "bangkok": "Asia/Bangkok", "jakarta": "Asia/Jakarta", "singapore": "Asia/Singapore", "hong-kong": "Asia/Hong_Kong", "shanghai": "Asia/Shanghai", "seoul": "Asia/Seoul", "tokyo": "Asia/Tokyo", "sydney": "Australia/Sydney", "auckland": "Pacific/Auckland", "honolulu": "Pacific/Honolulu", "anchorage": "America/Anchorage", "los-angeles": "America/Los_Angeles", "denver": "America/Denver", "chicago": "America/Chicago", "new-york": "America/New_York", "toronto": "America/Toronto", "mexico-city": "America/Mexico_City", "bogota": "America/Bogota", "lima": "America/Lima", "sao-paulo": "America/Sao_Paulo", "buenos-aires": "America/Argentina/Buenos_Aires"}


def _zi(name):
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name)
    except Exception:
        raise Skip("no tz database")


for city, zone in ZONES.items():
    skill("time-now-" + city, "timezone", "Current time in " + city.replace("-", " ").title(), "Local ISO time (%s)." % zone,
          (lambda t, a, zone=zone: dt.datetime.now(_zi(zone)).isoformat(timespec="seconds")),
          [T("", r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$", mode="regex")], ["time", "zone", city])


def _tzc(t, a):
    naive = dt.datetime.fromisoformat(t.strip())
    return naive.replace(tzinfo=_zi(a.get("from", "UTC"))).astimezone(_zi(a.get("to", "UTC"))).isoformat(timespec="seconds")


skill("timezone-convert", "timezone", "Convert time between zones (args: from, to)", "IANA zone names.", _tzc, [T("2024-06-01T12:00", "2024-06-01T21:00:00+09:00", **{"from": "UTC", "to": "Asia/Tokyo"})], ["convert"])
