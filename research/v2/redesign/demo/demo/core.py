import functools, os

_CACHE = {}
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "_build")


def heavy(x):
    return x * 2


def compute(x):
    if x not in _CACHE:
        _CACHE[x] = heavy(x)
    return _CACHE[x]


def impl(s):
    return s.upper()


@functools.lru_cache(maxsize=None)
def parse(s):
    return impl(s)


def render():
    return "page"


def build():
    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, "index.txt")
    if not os.path.exists(p):
        with open(p, "w") as f:
            f.write(render())
    return p


def read_output():
    with open(os.path.join(OUT_DIR, "index.txt")) as f:
        return f.read()


class Registry:
    items = []

    @classmethod
    def register(cls, x):
        cls.items.append(make(x))

    @classmethod
    def names(cls):
        return list(cls.items)


def make(x):
    return "item-" + x


def pure(a, b):
    return a + b
