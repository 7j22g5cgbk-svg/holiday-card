#!/bin/zsh
# Builds "Holiday Cards.app" in ~/Projekte (outside the repo, so it is never published). Drag it to the Dock.
# Needs only what macOS ships (osacompile, sips, iconutil) plus Chrome for drawing the icon.
set -e
REPO="$(cd "$(dirname "$0")/.." && pwd)"
APP="$HOME/Projekte/Holiday Cards.app"
[ -e "$APP" ] && mv "$APP" "$APP.bak-$(date +%Y-%m-%d-%H%M%S)"
W=$(mktemp -d)
cat > $W/hc.applescript <<EOS
on run
	try
		do shell script "/usr/bin/curl -s -m 2 http://127.0.0.1:8765/api/state -o /dev/null"
	on error
		do shell script "cd '$REPO'; /usr/bin/python3 tools/holiday_app.py >> .holiday-app.log 2>&1 &"
		delay 1
	end try
	do shell script "open http://127.0.0.1:8765/"
end run
on reopen
	do shell script "open http://127.0.0.1:8765/"
end reopen
on idle
	return 30
end idle
on quit
	try
		do shell script "/usr/bin/curl -s -m 2 -X POST -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:8765/api/quit"
	end try
	continue quit
end quit
EOS
osacompile -s -o "$APP" $W/hc.applescript
# icon: gold Art Deco fan on green
mkdir -p $W/i.iconset
cat > $W/i.html <<'EOS'
<body style="margin:0"><svg width="1024" height="1024" viewBox="0 0 1024 1024"><rect width="1024" height="1024" rx="228" fill="#1E4636"/><rect x="60" y="60" width="904" height="904" rx="180" fill="none" stroke="#C9A85C" stroke-width="10"/>
<g fill="none" stroke="#C9A85C" stroke-width="16" stroke-linecap="round"><path d="M512 800 190 430M512 800 300 330M512 800 512 290M512 800 724 330M512 800 834 430"/><path d="M190 430Q512 130 834 430"/><path d="M270 470Q512 260 754 470"/><path d="M350 520Q512 390 674 520"/></g><circle cx="512" cy="800" r="30" fill="#C9A85C"/></svg>
EOS
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars --default-background-color=00000000 --window-size=1024,1024 --screenshot=$W/i.png "file://$W/i.html" >/dev/null 2>&1
for s in 16 32 128 256 512; do
  sips -z $s $s $W/i.png --out $W/i.iconset/icon_${s}x${s}.png >/dev/null
  sips -z $((s*2)) $((s*2)) $W/i.png --out $W/i.iconset/icon_${s}x${s}@2x.png >/dev/null
done
iconutil -c icns $W/i.iconset -o "$APP/Contents/Resources/applet.icns"
touch "$APP"
echo "built: $APP"
