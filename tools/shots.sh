#!/bin/sh
# tools/shots.sh <out dir> file.svg...   (1 shot per SVG, via headless Chrome)
out=$1; shift
for f in "$@"; do n=$(basename $f .svg); s=$(sed -n '1s/.*viewBox="0 0 \([0-9]*\) \([0-9]*\)".*/\1,\2/p' $f)
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --hide-scrollbars --force-prefers-reduced-motion --window-size=$s --screenshot="$out/$n.png" "file:///$(cygpath -m "$PWD")/$f" >/dev/null 2>&1; done
