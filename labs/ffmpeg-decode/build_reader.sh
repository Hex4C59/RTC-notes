#!/usr/bin/env bash
# Ubuntu x86-64. Build only local file reading libraries under a fresh directory.
# Pass the official FFmpeg 8.1.1 .tar.xz itself. No network access or sudo.
set -euo pipefail
if [[ $# != 2 || ! -f "$1" ]]; then
    echo "usage: bash build_reader.sh ffmpeg-8.1.1.tar.xz NEW_DIRECTORY" >&2
    exit 2
fi
for tool in gcc make tar xz sha256sum; do
    command -v "$tool" > /dev/null || { echo "missing: $tool" >&2; exit 2; }
done
archive=$(realpath "$1")
prefix=$(realpath -m "$2")
if [[ "$prefix" =~ [[:space:]] || "$prefix" == *:* ]]; then
    echo "Use an output path without spaces or colons for this Makefile." >&2
    exit 2
fi
digest=b6863adde98898f42602017462871b5f6333e65aec803fdd7a6308639c52edf3
printf '%s  %s\n' "$digest" "$archive" | sha256sum -c -
mkdir -- "$prefix"
mkdir -- "$prefix/src" "$prefix/temp"
export TMPDIR="$prefix/temp"
tar -xJf "$archive" --strip-components=1 -C "$prefix/src"
cd "$prefix/src"
./configure --prefix="$prefix" --cc=gcc --disable-programs --disable-doc \
  --disable-debug --disable-autodetect --disable-x86asm --disable-everything \
  --disable-network --disable-avdevice --disable-avfilter --disable-swscale \
  --enable-static --disable-shared --enable-avcodec --enable-avformat \
  --enable-swresample --enable-protocol=file \
  --enable-demuxer=mov,matroska,h264,hevc,aac,flv,mpegts,wav,pcm_s16le,rawvideo,ogg \
  --enable-decoder=ffv1,rawvideo,h264,hevc,aac,pcm_s16le,opus \
  --enable-parser=h264,hevc,aac,opus
make -j4
make install
test -f "$prefix/lib/libavcodec.a"
test -f "$prefix/include/libavcodec/avcodec.h"
printf 'Reader libraries ready in %s\n' "$prefix"
