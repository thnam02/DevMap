"""cloud B1c testmon DBs (WORK/PROJECT/b1/ID12/testmondata written after 2026-12-22): distinct test names
against those with a duration (testmon 2.2.0 lists every collected test at the start and fills the duration
when a 250-test batch is written: a run cut short keeps only the written batches). Read only, on copies."""
import sqlite3, glob, os, collections, shutil, tempfile
W = os.path.expanduser("~/proviso-work/v2")
out = collections.defaultdict(list)
T = tempfile.mkdtemp(dir="/dev/shm")
for db in sorted(x for x in glob.glob(f"{W}/*/b1/*/testmondata") if os.path.getmtime(x) > 1797897600):
    try:
        for ext in ("", "-wal", "-shm"):
            if os.path.exists(db + ext): shutil.copy(db + ext, f"{T}/t{ext}")
        c = sqlite3.connect(f"{T}/t")
        n = c.execute("select count(distinct test_name) from test_execution").fetchone()[0]
        d = c.execute("select count(distinct test_name) from test_execution where duration is not null and duration != ''").fetchone()[0]
        c.close()
    except sqlite3.Error as e:
        print("ERR", db, e); continue
    finally:
        for ext in ("", "-wal", "-shm"):
            try: os.remove(f"{T}/t{ext}")
            except OSError: pass
    p = db[len(W) + 1:].split("/")[0]
    out[p].append((db.split("/")[-2], n, d))
os.rmdir(T)
for p, v in sorted(out.items()):
    short = [x for x in v if x[1] and x[2] < 0.99 * x[1]]
    print(p, "dbs", len(v), "short>1%", len(short), short[:5], flush=True)
