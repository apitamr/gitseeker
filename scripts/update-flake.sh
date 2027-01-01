#!/bin/sh
# Sets the version and the checksums in flake.nix: scripts/update-flake.sh VERSION SHA256SUMS
set -eu
sums=$2
cd "$(dirname "$0")/.."
for target in macos-arm64 linux-x86_64 linux-arm64; do
  sum=$(awk -v name="gitseeker-$target.tar.gz" '$2 == name { print $1 }' "$sums")
  [ "${#sum}" = 64 ] || { echo "no checksum for $target in $sums" >&2; exit 1; }
  sed -i.bak "s/sha256 = \"[0-9a-f]*\"; # $target\$/sha256 = \"$sum\"; # $target/" flake.nix
  grep -q "\"$sum\"; # $target\$" flake.nix || { echo "flake.nix has no place for $target" >&2; exit 1; }
done
sed -i.bak "s/^\( *version = \"\)[^\"]*\";/\1$1\";/" flake.nix
rm flake.nix.bak
grep -q "version = \"$1\";" flake.nix
