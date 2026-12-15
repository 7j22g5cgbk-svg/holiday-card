#!/bin/zsh
# usage: tools/shot.sh <url-suffix> <name>   -> shots/<name>-mobile.png, shots/<name>-desktop.png
cd "$(dirname "$0")/.."
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
sed 's/transition:opacity .9s ease,transform .9s ease/transition:none/' index.html > tmp-shot.html
echo "<body style=\"margin:0;background:#888\"><iframe src=\"tmp-shot.html$1\" style=\"width:390px;height:844px;border:0\"></iframe>" > tmp-frame.html
"$C" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --virtual-time-budget=12000 --run-all-compositor-stages-before-draw --window-size=500,900 --screenshot=$PWD/shots/$2-mobile.png "file://$PWD/tmp-frame.html" 2>&1 | grep -c written
"$C" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --virtual-time-budget=12000 --run-all-compositor-stages-before-draw --window-size=1440,900 --screenshot=$PWD/shots/$2-desktop.png "file://$PWD/tmp-shot.html$1" 2>&1 | grep -c written
rm -f tmp-shot.html tmp-frame.html
