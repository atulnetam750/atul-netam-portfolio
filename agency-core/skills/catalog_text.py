"""Text, encoding, extraction and data-format skills."""
import base64
import csv
import html
import io
import json
import re
import secrets
import string
import textwrap
import unicodedata
import urllib.parse
import uuid
from collections import Counter

from .core import T, skill

C = "text"


def words(s):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", s)
    return re.findall(r"[A-Za-z0-9]+", s)


def S(id, title, fn, tests, tags=(), cat=C, desc=None, inputs="text"):
    skill(id, cat, title, desc or title + ".", fn, tests, tags, inputs)


lines = lambda t: t.split("\n")
# ---- case
S("case-upper", "UPPERCASE text", lambda t, a: t.upper(), [T("abc Def", "ABC DEF")])
S("case-lower", "lowercase text", lambda t, a: t.lower(), [T("ABC Def", "abc def")])
S("case-title", "Title Case text", lambda t, a: " ".join(w[:1].upper() + w[1:].lower() for w in t.split(" ")), [T("hello wORLD", "Hello World")])
S("case-sentence", "Sentence case", lambda t, a: t[:1].upper() + t[1:].lower(), [T("hello WORLD", "Hello world")])
S("case-camel", "camelCase", lambda t, a: (lambda w: w[0].lower() + "".join(x.capitalize() for x in w[1:]) if w else "")(words(t)), [T("hello world-foo", "helloWorldFoo"), T("HelloWorld", "helloWorld")])
S("case-pascal", "PascalCase", lambda t, a: "".join(x.capitalize() for x in words(t)), [T("hello world-foo", "HelloWorldFoo")])
S("case-snake", "snake_case", lambda t, a: "_".join(x.lower() for x in words(t)), [T("Hello World", "hello_world"), T("fooBarBaz", "foo_bar_baz")])
S("case-kebab", "kebab-case", lambda t, a: "-".join(x.lower() for x in words(t)), [T("Hello World", "hello-world")])
S("case-constant", "CONSTANT_CASE", lambda t, a: "_".join(x.upper() for x in words(t)), [T("Hello World", "HELLO_WORLD")])
S("case-dot", "dot.case", lambda t, a: ".".join(x.lower() for x in words(t)), [T("Hello World", "hello.world")])
S("case-path", "path/case", lambda t, a: "/".join(x.lower() for x in words(t)), [T("Hello World", "hello/world")])
S("case-swap", "sWAP cASE", lambda t, a: t.swapcase(), [T("aBc", "AbC")])
S("slugify", "URL slug", lambda t, a: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()).strip("-"), [T("Héllo, World! 2024", "hello-world-2024")])
# ---- order and shape
S("reverse-text", "Reverse text", lambda t, a: t[::-1], [T("abc", "cba")])
S("reverse-words", "Reverse word order", lambda t, a: " ".join(t.split()[::-1]), [T("a b c", "c b a")])
S("reverse-lines", "Reverse line order", lambda t, a: "\n".join(lines(t)[::-1]), [T("a\nb", "b\na")])
S("sort-lines", "Sort lines A-Z", lambda t, a: "\n".join(sorted(lines(t))), [T("b\na\nc", "a\nb\nc")])
S("sort-lines-desc", "Sort lines Z-A", lambda t, a: "\n".join(sorted(lines(t), reverse=True)), [T("b\na\nc", "c\nb\na")])
S("sort-lines-numeric", "Sort lines numerically", lambda t, a: "\n".join(sorted(lines(t), key=lambda x: float(x))), [T("10\n2\n33", "2\n10\n33")])
S("unique-lines", "Unique lines (sorted)", lambda t, a: "\n".join(sorted(set(lines(t)))), [T("b\na\nb", "a\nb")])
S("dedupe-lines", "Remove duplicate lines (keep order)", lambda t, a: "\n".join(dict.fromkeys(lines(t))), [T("b\na\nb", "b\na")])
S("trim-lines", "Trim whitespace on each line", lambda t, a: "\n".join(x.strip() for x in lines(t)), [T("  a \n b  ", "a\nb")])
S("remove-blank-lines", "Remove blank lines", lambda t, a: "\n".join(x for x in lines(t) if x.strip()), [T("a\n\n b\n  \nc", "a\n b\nc")])
S("number-lines", "Number lines", lambda t, a: "\n".join("%d. %s" % (i, x) for i, x in enumerate(lines(t), 1)), [T("a\nb", "1. a\n2. b")])
S("prefix-lines", "Prefix each line (arg: prefix)", lambda t, a: "\n".join(a.get("prefix", "> ") + x for x in lines(t)), [T("a\nb", "- a\n- b", prefix="- ")])
S("suffix-lines", "Suffix each line (arg: suffix)", lambda t, a: "\n".join(x + a.get("suffix", ";") for x in lines(t)), [T("a\nb", "a;\nb;")])
S("join-lines-comma", "Join lines with commas", lambda t, a: ", ".join(x for x in lines(t) if x), [T("a\nb", "a, b")])
S("split-comma-lines", "Split comma list into lines", lambda t, a: "\n".join(x.strip() for x in t.split(",")), [T("a, b ,c", "a\nb\nc")])
S("wrap-text", "Wrap text (arg: width=20)", lambda t, a: textwrap.fill(t, int(a.get("width", 20))), [T("aaa bbb ccc ddd", "aaa bbb\nccc ddd", width="8")])
S("indent-text", "Indent text (arg: spaces=4)", lambda t, a: textwrap.indent(t, " " * int(a.get("spaces", 4))), [T("a\nb", "  a\n  b", spaces="2")])
S("dedent-text", "Remove common indentation", lambda t, a: textwrap.dedent(t), [T("  a\n  b", "a\nb")])
S("tabs-to-spaces", "Tabs to 4 spaces", lambda t, a: t.replace("\t", "    "), [T("a\tb", "a    b")])
S("spaces-to-tabs", "4 spaces to tabs", lambda t, a: t.replace("    ", "\t"), [T("a    b", "a\tb")])
# ---- counting
S("count-words", "Count words", lambda t, a: str(len(t.split())), [T("a b  c", "3")])
S("count-chars", "Count characters", lambda t, a: str(len(t)), [T("abc", "3")])
S("count-lines", "Count lines", lambda t, a: str(len(t.strip("\n").split("\n")) if t.strip("\n") else 0), [T("a\nb\n", "2")])
S("count-sentences", "Count sentences", lambda t, a: str(len([x for x in re.split(r"[.!?]+", t) if x.strip()])), [T("Hi. Yo! Ok?", "3")])
S("count-unique-words", "Count unique words (case-insensitive)", lambda t, a: str(len({w.lower() for w in re.findall(r"\w+", t)})), [T("a A b", "2")])
S("word-frequency", "Word frequency", lambda t, a: "\n".join("%s: %d" % kv for kv in sorted(Counter(w.lower() for w in re.findall(r"\w+", t)).items(), key=lambda kv: (-kv[1], kv[0]))), [T("a b a", "a: 2\nb: 1")])
S("longest-line", "Longest line", lambda t, a: max(lines(t), key=len), [T("a\nabc\nab", "abc")])
S("longest-word", "Longest word", lambda t, a: max(re.findall(r"\w+", t), key=len), [T("a abc ab", "abc")])
S("vowel-count", "Count vowels", lambda t, a: str(sum(c in "aeiouAEIOU" for c in t)), [T("hello", "2")])
S("reading-time", "Reading time (230 wpm)", lambda t, a: "%d min" % max(1, round(len(t.split()) / 230)), [T("word " * 460, "2 min")])
S("palindrome-check", "Palindrome check", lambda t, a: str((lambda s: s == s[::-1])(re.sub(r"[^a-z0-9]", "", t.lower()))).lower(), [T("A man, a plan, a canal: Panama", "true"), T("hello", "false")])
S("anagram-check", "Anagram check (two lines)", lambda t, a: str((lambda p: sorted(re.sub(r"\W", "", p[0].lower())) == sorted(re.sub(r"\W", "", p[1].lower())))(lines(t))).lower(), [T("listen\nsilent", "true"), T("a\nb", "false")])
S("pangram-check", "Pangram check", lambda t, a: str(set(string.ascii_lowercase) <= set(t.lower())).lower(), [T("The quick brown fox jumps over the lazy dog", "true"), T("hello", "false")])
# ---- encoding
S("html-strip-tags", "Strip HTML tags", lambda t, a: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)).strip(), [T("<b>Hi</b> <i>x</i>", "Hi x")], cat="encoding")
S("html-escape", "HTML escape", lambda t, a: html.escape(t), [T("<a&b>", "&lt;a&amp;b&gt;")], cat="encoding")
S("html-unescape", "HTML unescape", lambda t, a: html.unescape(t), [T("&lt;a&amp;b&gt;", "<a&b>")], cat="encoding")
S("url-encode", "URL encode", lambda t, a: urllib.parse.quote(t, safe=""), [T("a b&c", "a%20b%26c")], cat="encoding")
S("url-decode", "URL decode", lambda t, a: urllib.parse.unquote(t), [T("a%20b%26c", "a b&c")], cat="encoding")
S("base64-encode", "Base64 encode", lambda t, a: base64.b64encode(t.encode()).decode(), [T("hello", "aGVsbG8=")], cat="encoding")
S("base64-decode", "Base64 decode", lambda t, a: base64.b64decode(t.strip() + "=" * (-len(t.strip()) % 4)).decode("utf-8", "replace"), [T("aGVsbG8=", "hello")], cat="encoding")
S("base64url-encode", "Base64url encode", lambda t, a: base64.urlsafe_b64encode(t.encode()).decode().rstrip("="), [T("???>>>", "Pz8_Pj4-")], cat="encoding")
S("base64url-decode", "Base64url decode", lambda t, a: base64.urlsafe_b64decode(t.strip() + "=" * (-len(t.strip()) % 4)).decode("utf-8", "replace"), [T("Pz8_Pj4-", "???>>>")], cat="encoding")
S("base32-encode", "Base32 encode", lambda t, a: base64.b32encode(t.encode()).decode(), [T("hi", "NBUQ====")], cat="encoding")
S("base32-decode", "Base32 decode", lambda t, a: base64.b32decode(t.strip()).decode(), [T("NBUQ====", "hi")], cat="encoding")
S("hex-encode", "Hex encode text", lambda t, a: t.encode().hex(), [T("hi", "6869")], cat="encoding")
S("hex-decode", "Hex decode to text", lambda t, a: bytes.fromhex(t.strip()).decode("utf-8", "replace"), [T("6869", "hi")], cat="encoding")
S("rot13", "ROT13", lambda t, a: t.translate(str.maketrans(string.ascii_letters, string.ascii_lowercase[13:] + string.ascii_lowercase[:13] + string.ascii_uppercase[13:] + string.ascii_uppercase[:13])), [T("Hello", "Uryyb")], cat="encoding")
S("caesar-cipher", "Caesar cipher (arg: shift=3)", lambda t, a: "".join(chr((ord(c) - (97 if c.islower() else 65) + int(a.get("shift", 3))) % 26 + (97 if c.islower() else 65)) if c.isalpha() and c.isascii() else c for c in t), [T("abc xyz", "def abc", shift="3"), T("def", "abc", shift="-3")], cat="encoding")
S("atbash", "Atbash cipher", lambda t, a: "".join((chr(219 - ord(c)) if c.islower() else chr(155 - ord(c))) if c.isalpha() and c.isascii() else c for c in t), [T("abc", "zyx")], cat="encoding")
MORSE = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----."}
S("morse-encode", "Text to Morse", lambda t, a: " ".join(MORSE[c] for c in t.upper() if c in MORSE), [T("SOS", "... --- ...")], cat="encoding")
S("morse-decode", "Morse to text", lambda t, a: "".join({v: k for k, v in MORSE.items()}.get(x, "?") for x in t.split()), [T("... --- ...", "SOS")], cat="encoding")
S("binary-encode", "Text to binary", lambda t, a: " ".join(format(b, "08b") for b in t.encode()), [T("A", "01000001")], cat="encoding")
S("binary-decode", "Binary to text", lambda t, a: bytes(int(x, 2) for x in t.split()).decode("utf-8", "replace"), [T("01000001 01000010", "AB")], cat="encoding")
S("ascii-codes", "Text to ASCII codes", lambda t, a: " ".join(str(ord(c)) for c in t), [T("AB", "65 66")], cat="encoding")
S("from-ascii-codes", "ASCII codes to text", lambda t, a: "".join(chr(int(x)) for x in t.split()), [T("65 66", "AB")], cat="encoding")
S("leetspeak", "Leetspeak", lambda t, a: t.lower().translate(str.maketrans("aeiolt", "431017")), [T("leet", "1337")], cat="encoding")
# ---- extraction
S("extract-emails", "Extract email addresses", lambda t, a: "\n".join(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", t)), [T("a x@y.com b", "x@y.com")], cat="extract")
S("extract-urls", "Extract URLs", lambda t, a: "\n".join(re.findall(r"https?://[^\s<>\"')]+", t)), [T("see https://a.com/x?y=1 now", "https://a.com/x?y=1")], cat="extract")
S("extract-hashtags", "Extract hashtags", lambda t, a: "\n".join(re.findall(r"#\w+", t)), [T("#a b #c", "#a\n#c")], cat="extract")
S("extract-mentions", "Extract @mentions", lambda t, a: "\n".join(re.findall(r"(?<!\w)@\w+", t)), [T("hi @bob and @amy", "@bob\n@amy")], cat="extract")
S("extract-numbers", "Extract numbers", lambda t, a: "\n".join(re.findall(r"-?\d+(?:\.\d+)?", t)), [T("a 1 b 2.5", "1\n2.5")], cat="extract")
S("extract-ips", "Extract IPv4 addresses", lambda t, a: "\n".join(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", t)), [T("ip 10.0.0.1 x", "10.0.0.1")], cat="extract")
S("extract-dates", "Extract ISO dates", lambda t, a: "\n".join(re.findall(r"\d{4}-\d{2}-\d{2}", t)), [T("on 2024-01-02 ok", "2024-01-02")], cat="extract")
S("extract-hex-colors", "Extract hex colours", lambda t, a: "\n".join(re.findall(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", t)), [T("a #fff b #00ff00", "#fff\n#00ff00")], cat="extract")
# ---- data formats
S("json-format", "Pretty-print JSON", lambda t, a: json.dumps(json.loads(t), indent=2, ensure_ascii=False), [T('{"a":1}', '{\n  "a": 1\n}')], cat="data")
S("json-minify", "Minify JSON", lambda t, a: json.dumps(json.loads(t), separators=(",", ":")), [T('{ "a": 1, "b": [1, 2] }', '{"a":1,"b":[1,2]}')], cat="data")
S("json-sort-keys", "Sort JSON keys", lambda t, a: json.dumps(json.loads(t), sort_keys=True), [T('{"b":1,"a":2}', '{"a": 2, "b": 1}')], cat="data")


def _valid(t, a):
    try:
        json.loads(t)
        return "valid"
    except ValueError as e:
        return "invalid: " + str(e)[:60]


S("json-validate", "Validate JSON", _valid, [T('{"a":1}', "valid"), T("{a:1}", "invalid", mode="contains")], cat="data")


def _keys(o, p=""):
    out = []
    if isinstance(o, dict):
        for k, v in o.items():
            out.append(p + k)
            out += _keys(v, p + k + ".")
    elif isinstance(o, list) and o:
        out += _keys(o[0], p + "[].")
    return out


S("json-keys", "List JSON key paths", lambda t, a: "\n".join(_keys(json.loads(t))), [T('{"a":1,"b":{"c":2}}', "a\nb\nb.c")], cat="data")
S("csv-to-json", "CSV to JSON", lambda t, a: json.dumps(list(csv.DictReader(io.StringIO(t)))), [T("a,b\n1,2", '[{"a": "1", "b": "2"}]')], cat="data")


def _j2c(t, a):
    rows = json.loads(t)
    cols = list(dict.fromkeys(k for r in rows for k in r))
    o = io.StringIO()
    w = csv.DictWriter(o, cols, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return o.getvalue().rstrip("\n")


S("json-to-csv", "JSON array to CSV", _j2c, [T('[{"a":1,"b":2},{"a":3,"b":4}]', "a,b\n1,2\n3,4")], cat="data")
S("csv-to-tsv", "CSV to TSV", lambda t, a: "\n".join("\t".join(r) for r in csv.reader(io.StringIO(t))), [T("a,b\n1,2", "a\tb\n1\t2")], cat="data")
S("tsv-to-csv", "TSV to CSV", lambda t, a: "\n".join(",".join(r) for r in csv.reader(io.StringIO(t), delimiter="\t")), [T("a\tb\n1\t2", "a,b\n1,2")], cat="data")


def _md(t, a):
    rows = list(csv.reader(io.StringIO(t)))
    out = ["| " + " | ".join(rows[0]) + " |", "| " + " | ".join("---" for _ in rows[0]) + " |"]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(out)


S("csv-to-markdown-table", "CSV to Markdown table", _md, [T("a,b\n1,2", "| a | b |\n| --- | --- |\n| 1 | 2 |")], cat="data")
S("query-string-parse", "Parse query string to JSON", lambda t, a: json.dumps({k: v[0] if len(v) == 1 else v for k, v in urllib.parse.parse_qs(t.lstrip("?")).items()}), [T("a=1&b=2", '{"a": "1", "b": "2"}')], cat="data")
S("query-string-build", "JSON to query string", lambda t, a: urllib.parse.urlencode(json.loads(t)), [T('{"a":1,"b":"x y"}', "a=1&b=x+y")], cat="data")


def _urlp(t, a):
    u = urllib.parse.urlparse(t.strip())
    return json.dumps({"scheme": u.scheme, "host": u.hostname, "port": u.port, "path": u.path, "query": u.query, "fragment": u.fragment})


S("url-parse", "Parse a URL", _urlp, [T("https://x.com:8080/p?q=1#f", '{"scheme": "https", "host": "x.com", "port": 8080, "path": "/p", "query": "q=1", "fragment": "f"}')], cat="data")


def _jwt(t, a):
    def d(s):
        return json.loads(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)))
    h, p = t.strip().split(".")[:2]
    return json.dumps({"header": d(h), "payload": d(p), "note": "decoded only; signature NOT verified"})


def _mk_jwt():
    e = lambda o: base64.urlsafe_b64encode(json.dumps(o, separators=(",", ":")).encode()).decode().rstrip("=")
    return e({"alg": "HS256"}) + "." + e({"sub": "1"}) + ".x"


S("jwt-decode", "Decode a JWT (no verification)", _jwt, [T(_mk_jwt(), '{"header": {"alg": "HS256"}, "payload": {"sub": "1"}, "note": "decoded only; signature NOT verified"}')], cat="data")
LOREM = "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua".split()
S("lorem-ipsum", "Lorem ipsum (arg: words=10)", lambda t, a: " ".join(LOREM[i % len(LOREM)] for i in range(int(a.get("words", t or 10)))), [T("", "lorem ipsum dolor", words="3")], cat="generate")
S("uuid-v4", "Random UUID v4", lambda t, a: str(uuid.uuid4()), [T("", r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", mode="regex")], cat="generate")
S("uuid-v5-dns", "Deterministic UUID v5 (DNS namespace)", lambda t, a: str(uuid.uuid5(uuid.NAMESPACE_DNS, t.strip())), [T("python.org", "886313e1-3b8a-5372-9b90-0c9aee199e5d")], cat="generate")
S("password-generate", "Secure random password (arg: length=20)", lambda t, a: "".join(secrets.choice(string.ascii_letters + string.digits + "!@#$%^&*-_") for _ in range(int(a.get("length", 20)))), [T("", r"^.{16}$", mode="regex", length="16")], cat="generate")
S("random-hex", "Secure random hex (arg: bytes=16)", lambda t, a: secrets.token_hex(int(a.get("bytes", 16))), [T("", r"^[0-9a-f]{32}$", mode="regex")], cat="generate")
