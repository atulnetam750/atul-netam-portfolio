"""534 unit-conversion skills generated from exact definitions."""
import math
import re

from .core import T, fmt, nums, run, skill

# unit -> factor to the category's base unit
CATS = {
    "length": {"m": 1, "km": 1000, "cm": .01, "mm": .001, "mi": 1609.344, "yd": .9144, "ft": .3048, "in": .0254, "nmi": 1852},
    "mass": {"kg": 1, "g": .001, "mg": 1e-6, "lb": .45359237, "oz": .028349523125, "st": 6.35029318, "t": 1000},
    "volume": {"l": 1, "ml": .001, "gal": 3.785411784, "qt": .946352946, "pt": .473176473, "cup": .2365882365, "floz": .0295735295625, "tbsp": .01478676478125, "tsp": .00492892159375, "m3": 1000},
    "area": {"m2": 1, "km2": 1e6, "ha": 1e4, "acre": 4046.8564224, "ft2": .09290304, "in2": .00064516, "mi2": 2589988.110336, "yd2": .83612736},
    "speed": {"mps": 1, "kph": 1 / 3.6, "mph": .44704, "knot": 1852 / 3600, "fps": .3048},
    "data": {"bit": .125, "byte": 1, "kb": 1e3, "mb": 1e6, "gb": 1e9, "tb": 1e12, "pb": 1e15, "kib": 1024, "mib": 1024 ** 2, "gib": 1024 ** 3, "tib": 1024 ** 4},
    "time": {"ms": .001, "s": 1, "min": 60, "h": 3600, "day": 86400, "week": 604800, "yr": 31557600},
    "energy": {"j": 1, "kj": 1000, "cal": 4.184, "kcal": 4184, "wh": 3600, "kwh": 3.6e6, "btu": 1055.05585262},
    "pressure": {"pa": 1, "kpa": 1000, "bar": 1e5, "psi": 6894.757293168, "atm": 101325, "mmhg": 133.322387415},
    "power": {"w": 1, "kw": 1000, "hp": 745.69987158227, "btuh": 0.29307107},
    "angle": {"deg": 1, "rad": 180 / math.pi, "grad": .9, "turn": 360},
}
TEMP = {"c": (lambda c: c, lambda c: c), "f": (lambda f: (f - 32) * 5 / 9, lambda c: c * 9 / 5 + 32), "k": (lambda k: k - 273.15, lambda c: c + 273.15)}
ANCHORS = {  # exact, independently known values: (from, to, input) -> output text
    ("km", "m", "1"): "1 km = 1000 m", ("mi", "km", "1"): "1 mi = 1.609344 km", ("ft", "in", "1"): "1 ft = 12 in",
    ("kg", "lb", "1"): "1 kg = 2.2046226 lb", ("c", "f", "100"): "100 c = 212 f", ("c", "k", "0"): "0 c = 273.15 k",
    ("f", "c", "32"): "32 f = 0 c", ("gb", "mb", "1"): "1 gb = 1000 mb", ("gib", "mib", "1"): "1 gib = 1024 mib",
    ("h", "min", "1"): "1 h = 60 min", ("day", "h", "1"): "1 day = 24 h", ("atm", "pa", "1"): "1 atm = 101325 pa",
    ("kwh", "kj", "1"): "1 kwh = 3600 kj", ("deg", "rad", "180"): "180 deg = 3.1415927 rad", ("hp", "w", "1"): "1 hp = 745.69987 w",
    ("acre", "m2", "1"): "1 acre = 4046.8564 m2", ("gal", "l", "1"): "1 gal = 3.7854118 l", ("mph", "kph", "1"): "1 mph = 1.609344 kph",
}


def _make(a, b, conv):
    def fn(text, args):
        xs = nums(text)
        if not xs:
            raise ValueError("give a number")
        return "\n".join("%s %s = %s %s" % (fmt(x), a, fmt(conv(x)), b) for x in xs)
    return fn


def _roundtrip(inv):
    def chk(out):
        x, y = out.split(" = ")[0].split()[0], out.split(" = ")[1].split()[0]
        back = float(run(inv, y).split(" = ")[1].split()[0])
        return abs(back - float(x)) <= 1e-5 * max(1.0, abs(float(x)))
    return chk


def _reg(cat, a, b, conv, inv_id):
    tests = [T("2.5", check=_roundtrip(inv_id))]
    if (a, b, "1") in ANCHORS or (a, b, "100") in ANCHORS or (a, b, "0") in ANCHORS or (a, b, "32") in ANCHORS or (a, b, "180") in ANCHORS:
        for (x, y, v), exp in ANCHORS.items():
            if (x, y) == (a, b):
                tests.append(T(v, exp))
    skill("convert-%s-to-%s" % (a, b), "units-" + cat, "Convert %s to %s" % (a, b), "Convert numbers from %s to %s (%s)." % (a, b, cat), _make(a, b, conv), tests, tags=[cat, a, b, "convert"], inputs="number(s)")


def _build():
    for cat, units in CATS.items():
        for a in units:
            for b in units:
                if a != b:
                    fa, fb = units[a], units[b]
                    _reg(cat, a, b, (lambda x, fa=fa, fb=fb: x * fa / fb), "convert-%s-to-%s" % (b, a))
    for a in TEMP:
        for b in TEMP:
            if a != b:
                _reg("temperature", a, b, (lambda x, a=a, b=b: TEMP[b][1](TEMP[a][0](x))), "convert-%s-to-%s" % (b, a))


_build()
