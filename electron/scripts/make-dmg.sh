#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."
app_name="YouTube Reaction Timestamps"
architecture="$(node -p 'process.arch')"
version="$(node -p 'require("./package.json").version')"
artifact_dir="$PWD/out/make"
work_dir="$(mktemp -d)"
staging_dir="$work_dir/image"
filename="$app_name-$version-$architecture.dmg"
trap 'rm -rf "$work_dir"' EXIT

mkdir -p "$artifact_dir" "$staging_dir"
ditto "out/$app_name-darwin-$architecture/$app_name.app" "$staging_dir/$app_name.app"
ln -s /Applications "$staging_dir/Applications"
hdiutil create -format UDZO -volname "$app_name" -srcfolder "$staging_dir" "$work_dir/$filename"
mv -f "$work_dir/$filename" "$artifact_dir/$filename"
printf '%s\n' "$artifact_dir/$filename"
