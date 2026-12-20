#!/bin/bash
# cloud/pcpy_switch.sh VENV ... (cloud, user 2026-12-21): the PC's exact CPython builds (uv, 2026-11-24: SQLite 3.54.1,
# OpenSSL 3.5.9; copied from the PC to /home/thnam/pc-python by lanes/pcpy_copy.sh, sha256 checked) under the given
# environments, for the projects whose check did not pass (B1 sqlalchemy, B1 pylint, SWE pylint). The cloud's own
# builds (2026-12-15: SQLite 3.55.0, OpenSSL 3.5.10) stay under every other environment. Refuses an environment a
# process is using. Each environment's links and pyvenv.cfg are kept first in ~/cloud-queue/pcpy/<name>.orig/.
H=/home/thnam; P=$H/pc-python; K=$H/cloud-queue/pcpy; mkdir -p $K
for v in "$@"; do
  n=$(basename $v)
  if pgrep -f "$v/" >/dev/null; then echo "$n: in use, not switched"; continue; fi
  mm=$(sed -n 's/^version_info = //p; s/^version = \([0-9]*\.[0-9]*\).*/\1/p' $v/pyvenv.cfg | head -1)
  case $mm in 3.12) b=cpython-3.12.16-linux-x86_64-gnu; x=python3.12 ;; 3.13) b=cpython-3.13.18-linux-x86_64-gnu; x=python3.13 ;;
    *) echo "$n: version '$mm' not handled"; continue ;; esac
  [ -x $P/$b/bin/$x ] || { echo "$n: $P/$b missing"; exit 1; }
  if [ ! -d $K/$n.orig ]; then mkdir -p $K/$n.orig; cp -a $v/pyvenv.cfg $K/$n.orig/; (cd $v/bin && for l in python*; do [ -L $l ] && echo "$l $(readlink $l)"; done) > $K/$n.orig/links; fi
  for l in $(cd $v/bin && ls python* 2>/dev/null); do
    t=$(readlink $v/bin/$l 2>/dev/null) || continue
    case $t in /*/.local/share/uv/python/*) ln -s $P/$b/bin/$x $v/bin/.$l.new && mv -T $v/bin/.$l.new $v/bin/$l ;; esac
  done
  sed -e "s|^home = .*|home = $P/$b/bin|" -e "s|^executable = .*|executable = $P/$b/bin/$x|" $v/pyvenv.cfg > $v/pyvenv.cfg.new && mv $v/pyvenv.cfg.new $v/pyvenv.cfg
  echo "$n: $($v/bin/python -c 'import sys,sqlite3,ssl;print(sys.version.split(chr(10))[0], "sqlite", sqlite3.sqlite_version, ssl.OPENSSL_VERSION)')"
done
