#!/bin/bash
# lanes/pcpy_copy.sh (PC, user 2026-12-21): the PC's exact CPython builds to the cloud at /home/thnam/pc-python (a
# separate path; the cloud's own builds are not touched), every file's sha256 compared after the copy.
U=$HOME/.local/share/uv/python
for b in cpython-3.12.16-linux-x86_64-gnu cpython-3.13.18-linux-x86_64-gnu; do
  rsync -a $U/$b cloud:/home/thnam/pc-python/ || { echo "copy failed: $b"; exit 1; }
  a=$(cd $U && find $b -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)
  c=$(ssh -o BatchMode=yes cloud "cd /home/thnam/pc-python && find $b -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum" | cut -d' ' -f1)
  [ "$a" = "$c" ] && echo "$b: copied, sha256 of every file equal ($a)" || { echo "$b: SHA256 DIFFERS"; exit 1; }
done
