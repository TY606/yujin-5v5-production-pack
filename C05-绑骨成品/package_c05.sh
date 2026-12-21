#!/usr/bin/env bash
# C-05 分卷45MB + SHA256（在成品目录内运行）
set -e
cd "$(dirname "$0")"
rm -rf 分卷 && mkdir -p 分卷
split -b 45M -d -a 2 "C-05-绑骨成品.glb" "分卷/C-05-绑骨成品.glb.part"
split -b 45M -d -a 2 "C-05-绑骨成品.blend" "分卷/C-05-绑骨成品.blend.part"
sha256sum "C-05-绑骨成品.glb" "C-05-绑骨成品.blend" > SHA256.txt
cat SHA256.txt
ls -lh 分卷/
# verify reassembly
cat 分卷/C-05-绑骨成品.glb.part* | sha256sum
cat 分卷/C-05-绑骨成品.blend.part* | sha256sum
