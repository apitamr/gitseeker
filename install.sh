#!/bin/sh
# Installs or updates gitseeker in ~/.local/bin:
#   curl -fsSL https://raw.githubusercontent.com/apitamr/gitseeker/main/install.sh | sh
set -eu

fail() { echo "gitseeker: $1" >&2; exit 1; }

# A function, so that nothing runs if the download of this script is cut off.
main() {
  case "$(uname -s) $(uname -m)" in
    "Darwin arm64") target=macos-arm64 ;;
    "Linux x86_64") target=linux-x86_64 ;;
    "Linux aarch64" | "Linux arm64") target=linux-arm64 ;;
    *) fail "there is no build for $(uname -s) $(uname -m). See the README for how to build it yourself" ;;
  esac
  archive=gitseeker-$target.tar.gz
  url=https://github.com/apitamr/gitseeker/releases/latest/download
  dir=$HOME/.local/bin
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT

  curl -fsSL -o "$tmp/$archive" "$url/$archive" || fail "could not download $url/$archive"
  curl -fsSL -o "$tmp/SHA256SUMS" "$url/SHA256SUMS" || fail "could not download $url/SHA256SUMS"
  want=$(awk -v name="$archive" '$2 == name { print $1 }' "$tmp/SHA256SUMS")
  if command -v sha256sum >/dev/null; then got=$(sha256sum "$tmp/$archive"); else got=$(shasum -a 256 "$tmp/$archive"); fi
  [ -n "$want" ] && [ "${got%% *}" = "$want" ] || fail "the checksum of $archive is wrong, so nothing was installed"

  tar -xzf "$tmp/$archive" -C "$tmp" gitseeker
  "$tmp/gitseeker" --version >/dev/null || fail "the program does not run on this system, so nothing was installed"
  mkdir -p "$dir"
  # Moved into place, so a gitseeker that is running is not written over.
  cp "$tmp/gitseeker" "$dir/.gitseeker.new"
  mv -f "$dir/.gitseeker.new" "$dir/gitseeker"
  echo "Installed $("$dir/gitseeker" --version) in $dir"
  case ":$PATH:" in *":$dir:"*) ;; *) echo "Add $dir to your PATH to run it" ;; esac
}

main
