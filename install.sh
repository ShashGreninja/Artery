#!/bin/sh
# Installs Artery for the current user. "./install.sh remove" takes it out again.
# Your default browser, bookmarks, history and logins are not touched either way.
set -eu
cd "$(dirname "$0")"
bin=$HOME/.local/bin/artery
lib=$HOME/.local/lib/artery
share=${XDG_DATA_HOME:-$HOME/.local/share}
entry=$share/applications/local.artery.Browser.desktop
icon=$share/icons/hicolor/scalable/apps/local.artery.Browser.svg

if [ "${1:-}" = remove ]; then
    rm -f "$bin" "$entry" "$icon" "$lib/libartery-page.so"
    rmdir "$lib" 2>/dev/null || true
    echo "Removed Artery."
    exit
fi

[ -x build/artery ] && [ -f build/pages/libartery-page.so ] || { echo "Build it first: ./build.sh" >&2; exit 1; }
mkdir -p "$lib" "$(dirname "$bin")" "$(dirname "$entry")" "$(dirname "$icon")"
# A new file rather than a rewrite, so a running copy is not disturbed.
cp build/artery "$bin.new" && mv "$bin.new" "$bin"
cp build/pages/libartery-page.so "$lib/new" && mv "$lib/new" "$lib/libartery-page.so"
sed "s|@BIN@|$bin|" share/local.artery.Browser.desktop > "$entry"
cp share/artery.svg "$icon"
echo "Installed Artery. Start it from your app launcher, or run: artery"
