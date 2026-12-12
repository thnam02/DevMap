"""(2026-12-12, user) NameRTS/EkstaP per-run logs (WORK/nr-logs/NameBDP_trees/*.log) may be stored gzip-compressed
beside their name (X.log -> X.log.gz) by nrlog_compress.py, which checks that the decompressed stream has the plain
file's sha256 and size, keeps the plain file's mtime on the .gz, and records both in results/nrlog_manifest.jsonl
before the plain file is removed. Scripts that read stored logs as evidence use these helpers instead of glob, open,
os.path.exists/getmtime/getsize and grep on a log, so a compressed log reads exactly as the plain one did. The
logical name of a log is always its plain name (X.log); the plain file wins when both exist.
b1.py, b3.py and pipeline.py are not changed: they only read logs created during their own run (mtime after `since`),
which are never compressed."""
import builtins
import glob as _glob
import gzip
import os
import shutil
import struct

GZ = ".gz"


def real(p):
    """The file that holds log `p`: p itself, else p + '.gz' when only that exists."""
    return p if os.path.exists(p) or not os.path.exists(p + GZ) else p + GZ


def compressed(p):
    return real(p) != p


def glob(pattern):
    """glob.glob(pattern) with each compressed log given by its plain name, once."""
    seen, out = set(), []
    for f in _glob.glob(pattern) + _glob.glob(pattern + GZ):
        q = f[:-len(GZ)] if f.endswith(GZ) else f
        if q not in seen:
            seen.add(q)
            out.append(q)
    return out


def exists(p):
    return os.path.exists(p) or os.path.exists(p + GZ)


def open(p, mode="r", errors=None, encoding=None):   # noqa: A001
    if not compressed(p):
        return builtins.open(p, mode, errors=errors, encoding=encoding)
    if "b" in mode:
        return gzip.open(p + GZ, "rb")
    return gzip.open(p + GZ, "rt", errors=errors, encoding=encoding)


def getmtime(p):
    return os.path.getmtime(real(p))


def getsize(p):
    """The plain size (for a compressed log, gzip's ISIZE field: exact below 4 GiB, which every log is)."""
    if not compressed(p):
        return os.path.getsize(p)
    with builtins.open(p + GZ, "rb") as fh:
        fh.seek(-4, 2)
        return struct.unpack("<I", fh.read(4))[0]


def grep_argv(args, p):
    """argv for grep ARGS on log p (zgrep for a compressed one; same output for a single file)."""
    return (["zgrep"] + list(args) + [p + GZ]) if compressed(p) else (["grep"] + list(args) + [p])


def materialize(p, d):
    """A plain path with log p's content: p itself, or a decompressed copy at d/nrlog-materialized.log (one at a
    time, overwritten by the next call) for code that must open the file itself."""
    if not compressed(p):
        return p
    out = os.path.join(d, "nrlog-materialized.log")
    with gzip.open(p + GZ, "rb") as src, builtins.open(out + ".tmp", "wb") as dst:
        shutil.copyfileobj(src, dst, 1 << 20)
    os.replace(out + ".tmp", out)
    return out
