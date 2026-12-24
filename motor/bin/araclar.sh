#!/bin/bash
# Motorun dış araçlarını resmî yayınlardan motor/tools altına indirir (olanları atlar).  araclar.sh [electron|blender|astc|etcpak]
set -e; cd "$(dirname "$(readlink -f "$0")")/.."; mkdir -p tools; cd tools; W=${1:-blender astc etcpak electron}
for w in $W; do case $w in
  electron) V=45.8.2; B=https://github.com/electron/electron/releases/download/v$V; mkdir -p electron; curl -fsSL $B/SHASUMS256.txt -o electron/sums; for p in linux-x64 win32-x64; do [ -d electron/$p ] && continue; z=electron-v$V-$p.zip; curl -fsSL $B/$z -o electron/$z; (cd electron && grep " \*\?$z\$" sums | sha256sum -c -); mkdir electron/$p.tmp; unzip -q electron/$z -d electron/$p.tmp; mv electron/$p.tmp electron/$p; rm electron/$z; done;;
  blender) [ -e blender ] || { V=4.5.18; mkdir -p dl_blender; curl -fsSL https://download.blender.org/release/Blender4.5/blender-$V-linux-x64.tar.xz | tar xJ -C dl_blender; ln -s dl_blender/blender-$V-linux-x64 blender; };;
  astc) [ -d dl_astc ] || { V=5.7.1; mkdir -p dl_astc; curl -fsSL https://github.com/ARM-software/astc-encoder/releases/download/$V/astcenc-$V-linux-x64.zip -o dl_astc/a.zip; unzip -q dl_astc/a.zip -d dl_astc; rm dl_astc/a.zip; };;
  etcpak) [ -d dl_etcpak ] || { git clone --depth 1 https://github.com/wolfpld/etcpak dl_etcpak; cmake -S dl_etcpak -B dl_etcpak/build -DCMAKE_BUILD_TYPE=Release; cmake --build dl_etcpak/build -j4; };;
esac; done; echo "araçlar hazır"
