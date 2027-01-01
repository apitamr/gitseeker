#!/bin/sh
# Builds dist/gitseeker-TARGET.tar.gz with the licences of everything in it: scripts/package.sh TARGET
set -eu
cd "$(dirname "$0")/.."

case "${1:-}" in
  macos-arm64) triple= ;;
  # Static, so it runs on any distribution, whatever its C library.
  linux-x86_64) triple=x86_64-unknown-linux-musl ;;
  linux-arm64) triple=aarch64-unknown-linux-musl ;;
  *) echo "usage: scripts/package.sh macos-arm64|linux-x86_64|linux-arm64" >&2; exit 2 ;;
esac

# Without this, Blood builds for newer CPUs than some people have.
export BLOOD_CPU=generic
out=dist/gitseeker-$1
rm -rf "$out" "$out.tar.gz"
mkdir -p "$out"
blood build gitseeker.main ${triple:+--target "$triple"} -o "$out/gitseeker"

# The program contains Blood's runtime and libraries.
blood_version=$(sed -n 's/^ *toolchain: "\(.*\)"/\1/p' package.blood)
blood_dir=$HOME/.blood/toolchains/v$blood_version
{ cat "$blood_dir/LICENSE"; echo; cat "$blood_dir/THIRD-PARTY-NOTICES.md"; echo; cat "$blood_dir/UNICODE-LICENSE.txt"; } > "$out/THIRD-PARTY-NOTICES.md"
cp LICENSE README.md "$out"
tar -czf "$out.tar.gz" -C "$out" gitseeker LICENSE README.md THIRD-PARTY-NOTICES.md
echo "$out.tar.gz"
