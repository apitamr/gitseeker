#!/bin/sh
# Installs from an archive instead of the network: tests/install.sh dist/gitseeker-macos-arm64.tar.gz
set -eu
archive=$1
root=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/files" "$tmp/bin" "$tmp/home"
cp "$archive" "$tmp/files"
(cd "$tmp/files" && if command -v sha256sum >/dev/null; then sha256sum *.tar.gz; else shasum -a 256 *.tar.gz; fi > SHA256SUMS)
printf '#!/bin/sh\ncp "%s/files/${4##*/}" "$3"\n' "$tmp" > "$tmp/bin/curl"
chmod +x "$tmp/bin/curl"

run() { HOME="$tmp/home" PATH="$tmp/bin:$PATH" sh "$root/install.sh"; }
installed=$tmp/home/.local/bin/gitseeker

run
"$installed" --version
run
rm "$installed"
echo broken >> "$tmp/files/${archive##*/}"
if run || [ -e "$installed" ]; then echo "FAIL: installed a file with a wrong checksum"; exit 1; fi
echo ok
