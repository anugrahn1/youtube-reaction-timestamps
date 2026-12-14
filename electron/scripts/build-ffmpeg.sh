#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."
script="$PWD/scripts/build-ffmpeg.sh"
source_dir="$PWD/build/ffmpeg-source"
binary_dir="$PWD/build/release/bin"
version=9.1
archive="ffmpeg-$version.tar.xz"
checksum=1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433

mkdir -p "$source_dir" "$binary_dir"
cd "$source_dir"
if [[ ! -f "$archive" ]]; then
    curl --fail --silent --show-error --location "https://ffmpeg.org/releases/$archive" -o "$archive.download"
    mv "$archive.download" "$archive"
fi
printf '%s  %s\n' "$checksum" "$archive" | shasum -a 256 --check

compile_dir="$(mktemp -d "$source_dir/compile.XXXXXX")"
trap 'rm -rf "$compile_dir"' EXIT
tar -xf "$archive" -C "$compile_dir"
cd "$compile_dir/ffmpeg-$version"
export MACOSX_DEPLOYMENT_TARGET=13.0
./configure --disable-autodetect --disable-doc --disable-debug \
    --disable-ffplay --disable-network --disable-x86asm --disable-everything \
    --enable-protocol=file,pipe \
    --enable-demuxer=aac,flac,matroska,mov,mp3,ogg,wav \
    --enable-decoder=aac,alac,flac,mp3,opus,pcm_s16le,pcm_s24le,pcm_s32le,pcm_f32le,vorbis \
    --enable-muxer=adts,ipod,matroska,mp4,null,wav \
    --enable-encoder=pcm_s16le \
    --enable-parser=aac,flac,mpegaudio,opus,vorbis \
    --enable-filter=aresample,aformat,atrim,anull,abuffer,abuffersink \
    --enable-bsf=aac_adtstoasc,opus_metadata
make -j "$(sysctl -n hw.logicalcpu)" ffmpeg ffprobe
cp ffmpeg ffprobe COPYING.LGPLv2.1 "$binary_dir/"
cp "$source_dir/$archive" "$binary_dir/"
cp "$script" "$binary_dir/"
