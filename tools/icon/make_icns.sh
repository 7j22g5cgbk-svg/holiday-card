#!/bin/zsh
# Builds AppIcon.icns from icon.svg (and icon-small.svg for 16 and 32 px). macOS tools + Chrome only.
set -e
cd "$(dirname "$0")"
[ -e AppIcon.icns ] && mv AppIcon.icns AppIcon.bak-$(date +%Y-%m-%d-%H%M%S).icns
W=$(mktemp -d); mkdir $W/AppIcon.iconset
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for n in icon icon-small; do
  echo "<body style=\"margin:0;background:transparent\"><img src=\"$PWD/$n.svg\" width=1024 height=1024 style=\"display:block\">" > $W/$n.html
  "$C" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --default-background-color=00000000 --window-size=1024,1024 --screenshot=$W/$n.png "file://$W/$n.html" >/dev/null 2>&1
done
for s in 16 32 128 256 512; do
  for m in 1 2; do
    px=$((s*m)); src=icon; [ $px -le 32 ] && src=icon-small
    name=icon_${s}x${s}; [ $m = 2 ] && name=${name}@2x
    sips -z $px $px $W/$src.png --out $W/AppIcon.iconset/$name.png >/dev/null
  done
done
iconutil -c icns $W/AppIcon.iconset -o AppIcon.icns
echo "built: $PWD/AppIcon.icns"
