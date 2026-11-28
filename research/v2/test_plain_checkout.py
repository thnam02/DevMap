"""Unit check of pipeline.plain_checkout on a sphinx parent (B1 sphinx's no-change parent eaebbec4), in one reused
`--shared --no-checkout` clone as the harness uses, on a first and a second checkout of the same commit:
  - tests/roots/test-pycode/cp_1251_coded.py is checked out as windows-1251 (the stored UTF-8 text, encoded as the
    project's working-tree-encoding asks, with the project's eol), not as the stored bytes;
  - tests/roots/test-root/wrongenc.inc and tests/roots/test-warnings/wrongenc.inc are byte-identical to the stored blobs;
  - only those two files are switched off, and `git status` is clean.
  python research/v2/test_plain_checkout.py      # or: pytest research/v2/test_plain_checkout.py
Needs the sphinx source clone ($PROVISO_WORK/sphinx/src)."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline as PL  # noqa: E402

PARENT = "eaebbec4d165efcb5048fc06431e3bf796c9d224"
CP = "tests/roots/test-pycode/cp_1251_coded.py"
WRONG = ["tests/roots/test-root/wrongenc.inc", "tests/roots/test-warnings/wrongenc.inc"]


def _git(d, *a, **kw):
    return subprocess.run(["git", "-C", d, *a], capture_output=True, **kw)


def _attr(d, attr, path):
    out = _git(d, "check-attr", f"--source={PARENT}", attr, "--", path, text=True).stdout.strip()
    return out.rsplit(": ", 1)[-1]


def _checks(d, label):
    off = PL.plain_checkout(d, PARENT)
    r = _git(d, "checkout", "-q", "-f", PARENT, text=True)
    assert r.returncode == 0, f"{label}: checkout failed: {r.stderr}"
    assert sorted(off) == sorted(WRONG), f"{label}: files switched off {off}, expected {WRONG}"
    assert not r.stderr.strip(), f"{label}: checkout reported {r.stderr.strip()!r}"
    # cp_1251_coded.py: windows-1251 as the project asks
    blob = _git(d, "cat-file", "blob", f"{PARENT}:{CP}").stdout
    wt = open(os.path.join(d, CP), "rb").read()
    os.remove(os.path.join(d, ".git", "info", "attributes"))   # the project's attributes alone, for the expectation
    enc, eol = _attr(d, "working-tree-encoding", CP), _attr(d, "eol", CP)
    PL.plain_checkout(d, PARENT)
    assert enc.lower().replace("-", "") in ("windows1251", "cp1251"), f"{label}: {CP} encoding attribute {enc!r}"
    text = blob.decode("utf-8").replace("\r\n", "\n")
    want = (text.replace("\n", "\r\n") if eol == "crlf" else text).encode("cp1251")
    assert wt == want, f"{label}: {CP} is not the stored text in windows-1251 ({wt[:60]!r} vs {want[:60]!r})"
    assert wt != blob, f"{label}: {CP} was written as stored (not converted)"
    # wrongenc.inc: byte for byte as stored
    for f in WRONG:
        b = _git(d, "cat-file", "blob", f"{PARENT}:{f}").stdout
        assert open(os.path.join(d, f), "rb").read() == b, f"{label}: {f} differs from the stored blob"
    st = _git(d, "status", "--porcelain", "--untracked-files=no", text=True).stdout
    assert st == "", f"{label}: git status not clean: {st!r}"
    return label + ": ok"


def test_plain_checkout_sphinx():
    src = os.path.join(PL.BASE_WORK, "sphinx", "src")
    assert os.path.isdir(os.path.join(src, ".git")), f"{src} missing"
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, "tree")
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, d], check=True)
        out = [_checks(d, "first checkout"), _checks(d, "second checkout")]
    return out


if __name__ == "__main__":
    for line in test_plain_checkout_sphinx():
        print(line)
    print("test_plain_checkout: all checks passed")
