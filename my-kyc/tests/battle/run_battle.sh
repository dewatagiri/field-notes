#!/bin/sh
# Battle test for MY-KYC Lab: messy photos, spoof attempts, failure paths, slow CPUs.
# Usage: KYC_DEPS=/tmp/kycdeps/node_modules sh tests/battle/run_battle.sh /tmp/mykyc-battle
# Needs: Chrome, Python with playwright, pillow and numpy, ffmpeg. Takes about 15 minutes.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${1:-/tmp/mykyc-battle}
mkdir -p "$WORK" && cd "$WORK"
export PYTHONPATH="$HERE"
python3 "$HERE/variants.py" fx          # specimen documents and 25 messy variants
python3 "$HERE/attack_videos.py"        # fake-camera attack videos
python3 "$HERE/ocr_battle.py" fx ocr.json
python3 "$HERE/pose_probe.py" page      # head-pose readings on real faces, tilts and photo turns
python3 "$HERE/attack.py"
python3 "$HERE/failpaths.py"
python3 "$HERE/perf.py"
echo "Results: $WORK/ocr.json pose_page.json attack_results.json failpaths.json perf.json"
