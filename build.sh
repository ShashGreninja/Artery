#!/bin/sh
# Builds Artery and the small library it loads next to each page, into build/.
set -eu
cd "$(dirname "$0")"
mkdir -p build/pages
blood build artery.main -o build/artery
blood build artery.page --emit cdylib -o build/pages/libartery-page.so
