#!/bin/sh
# Installs Artery for the current user. "./install.sh remove" takes it out again.
# Your default browser, bookmarks, history and logins are not touched either way.
set -eu
cd "$(dirname "$0")"
bin=$HOME/.local/bin/artery
share=${XDG_DATA_HOME:-$HOME/.local/share}
entry=$share/applications/local.artery.Browser.desktop
icon=$share/icons/hicolor/scalable/apps/local.artery.Browser.svg

if [ "${1:-}" = remove ]; then
    rm -f "$bin" "$entry" "$icon"
    echo "Removed Artery."
    exit
fi

[ -x build/artery ] || { echo "Build it first: blood build artery.main -o build/artery" >&2; exit 1; }
mkdir -p "$(dirname "$bin")" "$(dirname "$entry")" "$(dirname "$icon")"
# A new file rather than a rewrite, so a running copy is not disturbed.
cp build/artery "$bin.new" && mv "$bin.new" "$bin"
sed "s|@BIN@|$bin|" share/local.artery.Browser.desktop > "$entry"
cp share/artery.svg "$icon"
echo "Installed Artery. Start it from your app launcher, or run: artery"
