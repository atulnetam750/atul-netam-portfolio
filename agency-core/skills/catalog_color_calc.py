"""Colour and calculator skills."""
import colorsys
import json
import math
import re
import statistics

from .core import T, fmt, nums, skill


# ---------------- colour
def parse(c):
    c = c.strip().lower()
    if c in NAMED:
        c = NAMED[c]
    m = re.fullmatch(r"#?([0-9a-f]{3})", c)
    if m:
        c = "".join(ch * 2 for ch in m.group(1))
    else:
        m = re.fullmatch(r"#?([0-9a-f]{6})", c)
        if not m:
            raise ValueError("bad colour: " + c)
        c = m.group(1)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def hx(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in rgb)


def hsl(rgb):
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in rgb])
    return round(h * 360) % 360, round(s * 100), round(l * 100)


def from_hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l / 100, s / 100)
    return tuple(round(v * 255) for v in (r, g, b))


def lum(rgb):
    c = [v / 255 for v in rgb]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def cr(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + .05) / (min(la, lb) + .05)


NAMED = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "lime": "#00ff00", "blue": "#0000ff", "yellow": "#ffff00", "cyan": "#00ffff", "magenta": "#ff00ff", "gray": "#808080", "silver": "#c0c0c0", "maroon": "#800000", "olive": "#808000", "green": "#008000", "purple": "#800080", "teal": "#008080", "navy": "#000080", "orange": "#ffa500", "pink": "#ffc0cb", "brown": "#a52a2a", "gold": "#ffd700"}
CS = "color"


def K(id, title, fn, tests, tags=()):
    skill(id, CS, title, title + ".", fn, tests, tags, inputs="colour (hex or name)")


two = lambda t: [x for x in re.split(r"[\s,;]+", t.strip()) if x]
K("hex-to-rgb", "Hex to RGB", lambda t, a: "rgb(%d, %d, %d)" % parse(t), [T("#ff0000", "rgb(255, 0, 0)"), T("0f0", "rgb(0, 255, 0)")])
K("rgb-to-hex", "RGB to hex", lambda t, a: hx(nums(t)[:3]), [T("rgb(255, 128, 0)", "#ff8000")])
K("hex-to-hsl", "Hex to HSL", lambda t, a: "hsl(%d, %d%%, %d%%)" % hsl(parse(t)), [T("#ff0000", "hsl(0, 100%, 50%)"), T("#ffffff", "hsl(0, 0%, 100%)")])
K("hsl-to-hex", "HSL to hex", lambda t, a: hx(from_hsl(*nums(t)[:3])), [T("hsl(120, 100%, 50%)", "#00ff00")])
K("rgb-to-hsl", "RGB to HSL", lambda t, a: "hsl(%d, %d%%, %d%%)" % hsl(nums(t)[:3]), [T("0, 0, 255", "hsl(240, 100%, 50%)")])
K("hsl-to-rgb", "HSL to RGB", lambda t, a: "rgb(%d, %d, %d)" % from_hsl(*nums(t)[:3]), [T("0, 100, 50", "rgb(255, 0, 0)")])
def _cmyk(t, a):
    r = parse(t)
    k = 1 - max(r) / 255
    if k == 1:
        return "cmyk(0%, 0%, 0%, 100%)"
    c, m, y = [(1 - v / 255 - k) / (1 - k) for v in r]
    return "cmyk(%d%%, %d%%, %d%%, %d%%)" % (round(c * 100), round(m * 100), round(y * 100), round(k * 100))


K("hex-to-cmyk", "Hex to CMYK", _cmyk, [T("#ff0000", "cmyk(0%, 100%, 100%, 0%)"), T("#000000", "cmyk(0%, 0%, 0%, 100%)")])
K("hex-to-rgba", "Hex to rgba (arg: alpha)", lambda t, a: "rgba(%d, %d, %d, %s)" % (*parse(t), a.get("alpha", "1")), [T("#000000", "rgba(0, 0, 0, 0.5)", alpha="0.5")])
K("hex-expand", "Expand #abc to #aabbcc", lambda t, a: hx(parse(t)), [T("#abc", "#aabbcc")])
K("hex-shorten", "Shorten #aabbcc to #abc when possible", lambda t, a: (lambda h: "#" + h[1] + h[3] + h[5] if h[1] == h[2] and h[3] == h[4] and h[5] == h[6] else h)(hx(parse(t))), [T("#aabbcc", "#abc"), T("#aabbcd", "#aabbcd")])
K("color-name-to-hex", "CSS colour name to hex", lambda t, a: NAMED[t.strip().lower()], [T("Orange", "#ffa500")])
K("color-invert", "Invert colour", lambda t, a: hx(tuple(255 - v for v in parse(t))), [T("#ff0000", "#00ffff")])
K("color-grayscale", "Grayscale (luma)", lambda t, a: hx((lambda y: (y, y, y))(0.299 * parse(t)[0] + 0.587 * parse(t)[1] + 0.114 * parse(t)[2])), [T("#ffffff", "#ffffff"), T("#000000", "#000000")])
K("color-complement", "Complementary colour", lambda t, a: (lambda h: hx(from_hsl(h[0] + 180, h[1], h[2])))(hsl(parse(t))), [T("#ff0000", "#00ffff")])
K("color-lighten", "Lighten (arg: pct=10)", lambda t, a: (lambda h: hx(from_hsl(h[0], h[1], min(100, h[2] + float(a.get("pct", 10))))))(hsl(parse(t))), [T("#000000", "#1a1a1a", pct="10")])
K("color-darken", "Darken (arg: pct=10)", lambda t, a: (lambda h: hx(from_hsl(h[0], h[1], max(0, h[2] - float(a.get("pct", 10))))))(hsl(parse(t))), [T("#ffffff", "#e6e6e6", pct="10")])
K("color-saturate", "Saturate (arg: pct=10)", lambda t, a: (lambda h: hx(from_hsl(h[0], min(100, h[1] + float(a.get("pct", 10))), h[2])))(hsl(parse(t))), [T("#bf4040", "#cc3333", pct="10")])
K("color-desaturate", "Desaturate (arg: pct=10)", lambda t, a: (lambda h: hx(from_hsl(h[0], max(0, h[1] - float(a.get("pct", 10))), h[2])))(hsl(parse(t))), [T("#ff0000", "#f20d0d", pct="10")])
K("color-mix", "Mix two colours 50/50", lambda t, a: hx(tuple((x + y) / 2 for x, y in zip(parse(two(t)[0]), parse(two(t)[1])))), [T("#000000 #ffffff", "#808080"), T("#ff0000,#0000ff", "#800080")])
K("color-alpha-blend", "Blend fg over bg (arg: alpha)", lambda t, a: hx(tuple(float(a.get("alpha", .5)) * f + (1 - float(a.get("alpha", .5))) * b for f, b in zip(parse(two(t)[0]), parse(two(t)[1])))), [T("#ffffff #000000", "#808080", alpha="0.5")])
K("color-luminance", "Relative luminance", lambda t, a: "%.4f" % lum(parse(t)), [T("#ffffff", "1.0000"), T("#000000", "0.0000")])
K("contrast-ratio", "WCAG contrast ratio of two colours", lambda t, a: "%.2f:1" % cr(parse(two(t)[0]), parse(two(t)[1])), [T("#000000 #ffffff", "21.00:1"), T("#777777 #ffffff", "4.48:1")])
K("wcag-check", "WCAG AA/AAA verdict", lambda t, a: (lambda r: "ratio %.2f | AA text %s | AA large %s | AAA text %s" % (r, "pass" if r >= 4.5 else "fail", "pass" if r >= 3 else "fail", "pass" if r >= 7 else "fail"))(cr(parse(two(t)[0]), parse(two(t)[1]))), [T("#000000 #ffffff", "ratio 21.00 | AA text pass | AA large pass | AAA text pass"), T("#999999 #ffffff", "ratio 2.85 | AA text fail | AA large fail | AAA text fail")])
K("readable-text-color", "Black or white text for a background", lambda t, a: "#000000" if cr(parse(t), (0, 0, 0)) >= cr(parse(t), (255, 255, 255)) else "#ffffff", [T("#ffffff", "#000000"), T("#000080", "#ffffff")])


def pal(t, offs):
    h, s, l = hsl(parse(t))
    return " ".join(hx(from_hsl(h + o, s, l)) for o in offs)


K("palette-analogous", "Analogous palette", lambda t, a: pal(t, (-30, 0, 30)), [T("#ff0000", "#ff0080 #ff0000 #ff8000")])
K("palette-triadic", "Triadic palette", lambda t, a: pal(t, (0, 120, 240)), [T("#ff0000", "#ff0000 #00ff00 #0000ff")])
K("palette-tetradic", "Tetradic palette", lambda t, a: pal(t, (0, 90, 180, 270)), [T("#ff0000", "#ff0000 #80ff00 #00ffff #7f00ff")])
K("palette-split-complement", "Split-complementary palette", lambda t, a: pal(t, (0, 150, 210)), [T("#ff0000", "#ff0000 #00ff80", mode="contains")])
K("palette-shades", "10-step lightness scale", lambda t, a: " ".join(hx(from_hsl(hsl(parse(t))[0], hsl(parse(t))[1], l)) for l in range(95, 4, -10)), [T("#ff0000", "", mode="check", check=lambda o: len(o.split()) == 10 and o.split()[0].startswith("#"))])
for mode, m in (("protanopia", [[.567, .433, 0], [.558, .442, 0], [0, .242, .758]]), ("deuteranopia", [[.625, .375, 0], [.7, .3, 0], [0, .3, .7]]), ("tritanopia", [[.95, .05, 0], [0, .433, .567], [0, .475, .525]])):
    K("colorblind-" + mode, "Simulate " + mode, (lambda t, a, m=m: hx(tuple(sum(m[i][j] * parse(t)[j] for j in range(3)) for i in range(3)))), [T("#ffffff", "#ffffff"), T("#000000", "#000000")])
K("css-var-from-hex", "CSS custom property (arg: name)", lambda t, a: "--%s: %s;" % (a.get("name", "color"), hx(parse(t))), [T("#FFF", "--brand: #ffffff;", name="brand")])

# ---------------- calculators
Cs = "calc"


def Q(id, title, fn, tests, inputs="numbers"):
    skill(id, Cs, title, title + ".", fn, tests, [], inputs)


def N(t):
    return nums(t)


Q("percent-of", "X% of Y (two numbers)", lambda t, a: fmt(N(t)[0] / 100 * N(t)[1]), [T("20 150", "30")])
Q("percent-change", "Percent change old -> new", lambda t, a: fmt((N(t)[1] - N(t)[0]) / N(t)[0] * 100) + "%", [T("50 75", "50%"), T("200 150", "-25%")])
Q("percent-increase-by", "Increase a number by X%", lambda t, a: fmt(N(t)[0] * (1 + N(t)[1] / 100)), [T("200 10", "220")])
Q("percent-decrease-by", "Decrease a number by X%", lambda t, a: fmt(N(t)[0] * (1 - N(t)[1] / 100)), [T("200 25", "150")])
Q("ratio-simplify", "Simplify a ratio a:b", lambda t, a: "%d:%d" % (int(N(t)[0]) // math.gcd(int(N(t)[0]), int(N(t)[1])), int(N(t)[1]) // math.gcd(int(N(t)[0]), int(N(t)[1]))), [T("16 24", "2:3")])
Q("gcd", "Greatest common divisor", lambda t, a: str(math.gcd(*[int(x) for x in N(t)])), [T("48 18", "6")])
Q("lcm", "Least common multiple", lambda t, a: str(math.lcm(*[int(x) for x in N(t)]) if hasattr(math, "lcm") else __import__("functools").reduce(lambda x, y: x * y // math.gcd(x, y), [int(x) for x in N(t)])), [T("4 6", "12")])
Q("prime-check", "Is prime?", lambda t, a: str((lambda n: n > 1 and all(n % i for i in range(2, int(n ** .5) + 1)))(int(N(t)[0]))).lower(), [T("97", "true"), T("91", "false"), T("1", "false")])
def _pf(n):
    res, p = [], 2
    while p * p <= n:
        while n % p == 0:
            res.append(p)
            n //= p
        p += 1
    if n > 1:
        res.append(n)
    return res


Q("prime-factors", "Prime factorisation", lambda t, a: " x ".join(map(str, _pf(int(N(t)[0])))), [T("360", "2 x 2 x 2 x 3 x 3 x 5"), T("97", "97")])


def _pf_unused(n):
    out, p = [], 2
    while p * p <= n:
        while n % p == 0:
            out.append(p)
            n //= p
        p += 1
    if n > 1:
        out.append(n)
    return out


Q("factorial", "Factorial", lambda t, a: str(math.factorial(int(N(t)[0]))), [T("10", "3628800"), T("0", "1")])
Q("fibonacci-nth", "n-th Fibonacci number", lambda t, a: str((lambda n: (lambda f: f(f, n, 0, 1))(lambda f, k, x, y: x if k == 0 else f(f, k - 1, y, x + y)))(int(N(t)[0]))), [T("10", "55"), T("50", "12586269025")])
Q("stat-sum", "Sum", lambda t, a: fmt(sum(N(t))), [T("1 2 3.5", "6.5")])
Q("stat-mean", "Mean", lambda t, a: fmt(statistics.mean(N(t))), [T("1 2 3 4", "2.5")])
Q("stat-median", "Median", lambda t, a: fmt(statistics.median(N(t))), [T("3 1 2", "2"), T("1 2 3 4", "2.5")])
Q("stat-mode", "Mode", lambda t, a: fmt(statistics.mode(N(t))), [T("1 2 2 3", "2")])
Q("stat-min", "Minimum", lambda t, a: fmt(min(N(t))), [T("3 -1 2", "-1")])
Q("stat-max", "Maximum", lambda t, a: fmt(max(N(t))), [T("3 -1 2", "3")])
Q("stat-range", "Range", lambda t, a: fmt(max(N(t)) - min(N(t))), [T("3 -1 2", "4")])
Q("stat-variance", "Population variance", lambda t, a: fmt(statistics.pvariance(N(t))), [T("2 4 4 4 5 5 7 9", "4")])
Q("stat-stdev", "Population standard deviation", lambda t, a: fmt(statistics.pstdev(N(t))), [T("2 4 4 4 5 5 7 9", "2")])
Q("loan-payment", "Monthly loan payment (principal, annual %, years)", lambda t, a: "%.2f" % ((lambda P, r, y: P / (y * 12) if r == 0 else P * (r / 1200) / (1 - (1 + r / 1200) ** (-12 * y)))(*N(t)[:3])), [T("200000 6 30", "1199.10"), T("12000 0 1", "1000.00")])
Q("compound-interest", "Compound interest final value (P, rate %, years, n per year=12)", lambda t, a: "%.2f" % ((lambda P, r, y, n: P * (1 + r / 100 / n) ** (n * y))(*(N(t) + [12])[:4])), [T("1000 5 10 1", "1628.89")])
Q("simple-interest", "Simple interest (P, rate %, years)", lambda t, a: "%.2f" % (N(t)[0] * N(t)[1] / 100 * N(t)[2]), [T("1000 5 2", "100.00")])
Q("cagr", "Compound annual growth rate % (start, end, years)", lambda t, a: "%.2f%%" % (((N(t)[1] / N(t)[0]) ** (1 / N(t)[2]) - 1) * 100), [T("100 200 5", "14.87%")])
Q("tip-split", "Split bill with tip (bill, tip %, people)", lambda t, a: "%.2f" % (N(t)[0] * (1 + N(t)[1] / 100) / N(t)[2]), [T("120 20 4", "36.00")])
Q("discount-price", "Price after discount % (price, pct)", lambda t, a: "%.2f" % (N(t)[0] * (1 - N(t)[1] / 100)), [T("80 25", "60.00")])
Q("vat-add", "Add VAT % (net, rate)", lambda t, a: "%.2f" % (N(t)[0] * (1 + N(t)[1] / 100)), [T("100 20", "120.00")])
Q("vat-remove", "Remove VAT % (gross, rate)", lambda t, a: "%.2f" % (N(t)[0] / (1 + N(t)[1] / 100)), [T("120 20", "100.00")])
Q("roi", "Return on investment % (gain, cost)", lambda t, a: "%.1f%%" % ((N(t)[0] - N(t)[1]) / N(t)[1] * 100), [T("150 100", "50.0%")])
Q("break-even-units", "Break-even units (fixed, price, variable)", lambda t, a: fmt(math.ceil(N(t)[0] / (N(t)[1] - N(t)[2]))), [T("1000 25 15", "100")])
Q("hourly-to-annual", "Hourly wage to annual (40h x 52w)", lambda t, a: fmt(N(t)[0] * 40 * 52), [T("25", "52000")])
Q("annual-to-hourly", "Annual salary to hourly (40h x 52w)", lambda t, a: "%.2f" % (N(t)[0] / 2080), [T("52000", "25.00")])
Q("bmi", "Body-mass index (kg, m) - arithmetic only, not medical advice", lambda t, a: "%.1f" % (N(t)[0] / N(t)[1] ** 2), [T("70 1.75", "22.9")])
Q("mpg-to-l-per-100km", "mpg (US) to L/100km", lambda t, a: "%.2f" % (235.214583 / N(t)[0]), [T("30", "7.84")])
Q("l-per-100km-to-mpg", "L/100km to mpg (US)", lambda t, a: "%.2f" % (235.214583 / N(t)[0]), [T("7.84", "30.00")])
def _quad(t, a):
    A, B, C = N(t)[:3]
    d = B * B - 4 * A * C
    if d < 0:
        return "no real roots"
    roots = sorted({(-B - math.sqrt(d)) / (2 * A), (-B + math.sqrt(d)) / (2 * A)})
    return ", ".join(fmt(x) for x in roots)


Q("quadratic-solver", "Solve ax^2+bx+c=0 (a b c)", _quad, [T("1 -3 2", "1, 2"), T("1 0 1", "no real roots")])
Q("pythagoras-hypotenuse", "Hypotenuse (a b)", lambda t, a: fmt(math.hypot(*N(t)[:2])), [T("3 4", "5")])
Q("circle-area", "Circle area (radius)", lambda t, a: "%.4f" % (math.pi * N(t)[0] ** 2), [T("2", "12.5664")])
Q("circle-circumference", "Circle circumference (radius)", lambda t, a: "%.4f" % (2 * math.pi * N(t)[0]), [T("1", "6.2832")])
Q("sphere-volume", "Sphere volume (radius)", lambda t, a: "%.4f" % (4 / 3 * math.pi * N(t)[0] ** 3), [T("3", "113.0973")])
Q("triangle-area-heron", "Triangle area from 3 sides", lambda t, a: (lambda x, y, z: "%.4f" % math.sqrt(((x + y + z) / 2) * ((x + y + z) / 2 - x) * ((x + y + z) / 2 - y) * ((x + y + z) / 2 - z)))(*N(t)[:3]), [T("3 4 5", "6.0000")])
Q("distance-2d", "Distance between (x1 y1 x2 y2)", lambda t, a: fmt(math.dist(N(t)[:2], N(t)[2:4])), [T("0 0 3 4", "5")])
Q("slope", "Slope between (x1 y1 x2 y2)", lambda t, a: fmt((N(t)[3] - N(t)[1]) / (N(t)[2] - N(t)[0])), [T("0 0 2 4", "2")])
Q("luhn-checksum-digit", "Luhn check digit for a number prefix", lambda t, a: str((10 - sum((lambda d: d - 9 if d > 9 else d)(int(c) * (2 if i % 2 == 0 else 1)) for i, c in enumerate(reversed(re.sub(r"\D", "", t))) ) % 10) % 10), [T("7992739871", "3")], inputs="digits")
Q("round-to", "Round to N decimals (value, places)", lambda t, a: fmt(round(N(t)[0], int(N(t)[1]))), [T("3.14159 2", "3.14")])
Q("scientific-notation", "Scientific notation", lambda t, a: "%.4e" % N(t)[0], [T("12345", "1.2345e+04")])
