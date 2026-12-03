"""Reference lookups (HTTP, ports, MIME) and validators."""
import ipaddress
import re

from .core import T, skill

HTTP = {100: "Continue", 101: "Switching Protocols", 102: "Processing", 103: "Early Hints", 200: "OK", 201: "Created", 202: "Accepted", 203: "Non-Authoritative Information", 204: "No Content", 205: "Reset Content", 206: "Partial Content", 207: "Multi-Status", 208: "Already Reported", 226: "IM Used", 300: "Multiple Choices", 301: "Moved Permanently", 302: "Found", 303: "See Other", 304: "Not Modified", 305: "Use Proxy", 307: "Temporary Redirect", 308: "Permanent Redirect", 400: "Bad Request", 401: "Unauthorized", 402: "Payment Required", 403: "Forbidden", 404: "Not Found", 405: "Method Not Allowed", 406: "Not Acceptable", 407: "Proxy Authentication Required", 408: "Request Timeout", 409: "Conflict", 410: "Gone", 411: "Length Required", 412: "Precondition Failed", 413: "Content Too Large", 414: "URI Too Long", 415: "Unsupported Media Type", 416: "Range Not Satisfiable", 417: "Expectation Failed", 418: "I'm a teapot", 421: "Misdirected Request", 422: "Unprocessable Content", 423: "Locked", 424: "Failed Dependency", 425: "Too Early", 426: "Upgrade Required", 428: "Precondition Required", 429: "Too Many Requests", 431: "Request Header Fields Too Large", 451: "Unavailable For Legal Reasons", 500: "Internal Server Error", 501: "Not Implemented", 502: "Bad Gateway", 503: "Service Unavailable", 504: "Gateway Timeout", 505: "HTTP Version Not Supported", 506: "Variant Also Negotiates", 507: "Insufficient Storage", 508: "Loop Detected", 510: "Not Extended", 511: "Network Authentication Required"}
CLASS = {1: "informational: the request is in progress", 2: "success: the request worked", 3: "redirection: the client must take another step", 4: "client error: the request is wrong; fix it before retrying", 5: "server error: the server failed; retry later or report it"}
HINT = {401: "Authenticate (missing or invalid credentials).", 403: "Authenticated but not allowed; check permissions.", 404: "Resource does not exist (or is hidden).", 409: "State conflict, e.g. duplicate or version clash.", 422: "Syntax OK but semantically invalid; fix the data.", 429: "Slow down and honour Retry-After.", 301: "Permanent: update links and caches.", 302: "Temporary redirect; keep using the original URL.", 304: "Use your cached copy.", 500: "Unexpected bug on the server; check its logs.", 502: "Upstream returned a bad response.", 503: "Overloaded or down for maintenance.", 504: "Upstream did not answer in time.", 201: "Resource created; see the Location header.", 204: "Success with no body."}
for code, name in HTTP.items():
    skill("http-%d" % code, "reference", "HTTP %d %s" % (code, name), "Meaning of HTTP status %d." % code,
          (lambda t, a, code=code, name=name: "%d %s - %s%s" % (code, name, CLASS[code // 100], (". " + HINT[code]) if code in HINT else "")),
          [T("", "%d %s" % (code, name), mode="contains")], ["http", "status", str(code)], inputs="none")
skill("http-status-lookup", "reference", "Look up any HTTP status code", "Input: a code.", lambda t, a: "%s %s" % (t.strip(), HTTP.get(int(t), "unknown")), [T("404", "404 Not Found"), T("999", "999 unknown")], ["http"])
PORTS = {20: "FTP data", 21: "FTP control", 22: "SSH", 23: "Telnet (insecure; avoid)", 25: "SMTP", 53: "DNS", 67: "DHCP server", 68: "DHCP client", 69: "TFTP", 80: "HTTP", 110: "POP3", 119: "NNTP", 123: "NTP", 143: "IMAP", 161: "SNMP", 389: "LDAP", 443: "HTTPS", 445: "SMB", 465: "SMTPS", 514: "Syslog", 587: "SMTP submission", 636: "LDAPS", 873: "rsync", 993: "IMAPS", 995: "POP3S", 1433: "Microsoft SQL Server", 1521: "Oracle DB", 1883: "MQTT", 2049: "NFS", 2181: "ZooKeeper", 2375: "Docker daemon (unencrypted; never expose)", 3000: "Common dev server", 3306: "MySQL", 3389: "RDP", 4222: "NATS", 5432: "PostgreSQL", 5601: "Kibana", 5672: "AMQP (RabbitMQ)", 5900: "VNC", 6379: "Redis (never expose unauthenticated)", 6443: "Kubernetes API", 8080: "HTTP alternate", 8443: "HTTPS alternate", 8883: "MQTT over TLS", 9090: "Prometheus", 9092: "Kafka", 9200: "Elasticsearch", 11211: "Memcached", 27017: "MongoDB"}
for p, name in PORTS.items():
    skill("port-%d" % p, "reference", "Port %d: %s" % (p, name), "What commonly listens on TCP/UDP %d." % p, (lambda t, a, p=p, name=name: "%d = %s" % (p, name)), [T("", name, mode="contains")], ["port", str(p)], inputs="none")
skill("port-lookup", "reference", "Look up a port number", "Input: a port.", lambda t, a: "%s = %s" % (t.strip(), PORTS.get(int(t), "unknown / not in table")), [T("443", "443 = HTTPS"), T("1", "1 = unknown / not in table")], ["port"])
MIME = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif", "webp": "image/webp", "svg": "image/svg+xml", "ico": "image/vnd.microsoft.icon", "avif": "image/avif", "bmp": "image/bmp", "tiff": "image/tiff", "html": "text/html", "css": "text/css", "js": "text/javascript", "mjs": "text/javascript", "json": "application/json", "xml": "application/xml", "txt": "text/plain", "csv": "text/csv", "md": "text/markdown", "pdf": "application/pdf", "zip": "application/zip", "gz": "application/gzip", "tar": "application/x-tar", "7z": "application/x-7z-compressed", "mp3": "audio/mpeg", "wav": "audio/wav", "ogg": "audio/ogg", "flac": "audio/flac", "aac": "audio/aac", "mp4": "video/mp4", "webm": "video/webm", "mov": "video/quicktime", "avi": "video/x-msvideo", "mkv": "video/x-matroska", "woff": "font/woff", "woff2": "font/woff2", "ttf": "font/ttf", "otf": "font/otf", "wasm": "application/wasm", "yaml": "application/yaml", "toml": "application/toml", "doc": "application/msword", "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "xls": "application/vnd.ms-excel", "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "ppt": "application/vnd.ms-powerpoint", "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation", "epub": "application/epub+zip", "rtf": "application/rtf", "ics": "text/calendar", "apk": "application/vnd.android.package-archive", "jsonld": "application/ld+json", "webmanifest": "application/manifest+json", "sh": "application/x-sh", "bin": "application/octet-stream"}
for ext, m in MIME.items():
    skill("mime-" + ext, "reference", "MIME type for .%s" % ext, "Content-Type for .%s files." % ext, (lambda t, a, ext=ext, m=m: m), [T("", m)], ["mime", ext], inputs="none")
skill("mime-lookup", "reference", "MIME type from a filename", "Input: filename.", lambda t, a: MIME.get(t.strip().rsplit(".", 1)[-1].lower(), "application/octet-stream"), [T("photo.PNG", "image/png"), T("x.unknownext", "application/octet-stream")], ["mime"])


def V(id, title, rx_or_fn, good, bad):
    fn = (lambda t, a: "valid" if rx_or_fn(t.strip()) else "invalid") if callable(rx_or_fn) else (lambda t, a: "valid" if re.fullmatch(rx_or_fn, t.strip()) else "invalid")
    skill("validate-" + id, "validate", "Validate " + title, "Returns valid or invalid.", fn, [T(good, "valid"), T(bad, "invalid")], ["validate", id])


def _ip(v, kind):
    try:
        return isinstance(ipaddress.ip_address(v), kind)
    except ValueError:
        return False


def _luhn(v):
    d = re.sub(r"[ -]", "", v)
    if not d.isdigit() or len(d) < 8:
        return False
    s = sum((lambda x: x - 9 if x > 9 else x)(int(c) * (2 if i % 2 else 1)) for i, c in enumerate(reversed(d)))
    return s % 10 == 0


V("email", "email address", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}", "a.b+c@example.co.uk", "a@b")
V("url", "http(s) URL", r"https?://[^\s/$.?#][^\s]*", "https://example.com/a?b=1", "example.com")
V("ipv4", "IPv4 address", lambda v: _ip(v, ipaddress.IPv4Address), "192.168.0.1", "256.1.1.1")
V("ipv6", "IPv6 address", lambda v: _ip(v, ipaddress.IPv6Address), "2001:db8::1", "12345::")
V("uuid", "UUID", r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", "886313e1-3b8a-5372-9b90-0c9aee199e5d", "886313e1-3b8a")
V("semver", "semantic version", r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?", "1.2.3-rc.1+build5", "1.2")
V("hex-color", "hex colour", r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", "#1a2B3c", "#12345")
V("slug", "URL slug", r"[a-z0-9]+(-[a-z0-9]+)*", "my-cool-post-2", "My Post")
V("e164-phone", "E.164 phone number", r"\+[1-9]\d{6,14}", "+14155550123", "04155550123")
V("iso-datetime", "ISO date-time", r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})?", "2024-02-29T12:30:00Z", "2024-02-29 12:30")
V("luhn", "Luhn-valid number (test numbers only)", _luhn, "4539 1488 0343 6467", "4539 1488 0343 6468")
V("mac-address", "MAC address", r"([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}", "00:1A:2b:3C:4d:5E", "00:1A:2b:3C:4d")
V("domain", "domain name", r"([A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,}", "sub.example.com", "-bad.com")
V("github-repo", "GitHub owner/repo", r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/[A-Za-z0-9._-]{1,100}", "octocat/Hello-World", "octocat")
V("docker-image", "Docker image reference", r"[a-z0-9]+([._/-][a-z0-9]+)*(:[A-Za-z0-9_.-]{1,128})?(@sha256:[0-9a-f]{64})?", "ghcr.io/org/app:1.2.3", "Bad Image")
V("cron-5field", "5-field cron expression", r"(\S+\s+){4}\S+", "*/5 * * * *", "* * *")
V("base64", "Base64 string", r"(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?", "aGVsbG8=", "aGVsbG8")
V("hex-string", "hex string", r"([0-9a-fA-F]{2})+", "deadBEEF", "abc")
V("ascii-only", "ASCII-only text", lambda v: all(ord(c) < 128 for c in v), "hello", "héllo")
V("time-24h", "24-hour time", r"([01]\d|2[0-3]):[0-5]\d(:[0-5]\d)?", "23:59", "24:00")
V("us-zip", "US ZIP code", r"\d{5}(-\d{4})?", "94105-1234", "9410")
V("hashtag", "hashtag", r"#[A-Za-z0-9_]+", "#Hello_1", "#bad tag")
V("username", "username (3-30, a-z 0-9 _)", r"[a-z0-9_]{3,30}", "arjun_k", "A")
V("positive-int", "positive integer", r"[1-9]\d*", "42", "0")
V("decimal", "decimal number", r"-?\d+(\.\d+)?", "-3.14", "3.")
V("npm-package-name", "npm package name", r"(@[a-z0-9-~][a-z0-9-._~]*/)?[a-z0-9-~][a-z0-9-._~]*", "@scope/pkg", "Bad Name")
V("android-package", "Android application id", r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", "com.example.app", "Example")
V("ios-bundle-id", "iOS bundle id", r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", "com.example.App", "example")


def _pw(t, a):
    s = sum([len(t) >= 12, len(t) >= 16, bool(re.search(r"[a-z]", t)), bool(re.search(r"[A-Z]", t)), bool(re.search(r"\d", t)), bool(re.search(r"[^A-Za-z0-9]", t))])
    return "%d/6 %s" % (s, "strong" if s >= 5 else "medium" if s >= 3 else "weak")


skill("password-strength", "validate", "Password strength heuristic", "Heuristic only; length matters most.", _pw, [T("abc", "weak", mode="contains"), T("Tr0ub4dor&3-horse-battery", "strong", mode="contains")], ["password"])
