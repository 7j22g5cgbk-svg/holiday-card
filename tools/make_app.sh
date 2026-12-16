#!/bin/zsh
# Builds "Holiday Cards.app" in ~/Projekte (outside the repo, so it is never published). Drag it to the Dock.
# Needs only what macOS ships (osacompile, codesign).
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
# icon: golden Christmas tree (built by tools/icon/make_icns.sh from tools/icon/icon.svg)
cp "$REPO/tools/icon/AppIcon.icns" "$APP/Contents/Resources/applet.icns"
# newer macOS prefers the stock icon in Assets.car over applet.icns: remove it
rm -f "$APP/Contents/Resources/Assets.car"
/usr/bin/plutil -remove CFBundleIconName "$APP/Contents/Info.plist"
codesign --force -s - "$APP" 2>/dev/null
touch "$APP"
echo "built: $APP"
