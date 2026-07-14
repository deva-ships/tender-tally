#!/usr/bin/env bash
# Package the tender-comparison skill into a zip ready to upload to claude.ai.
# Usage: ./scripts/package_skill.sh
set -euo pipefail
cd "$(dirname "$0")/.."

OUT="tender-comparison.zip"
rm -f "$OUT"
zip -r -X "$OUT" tender-comparison \
  -x '*.DS_Store' \
  -x '*/__pycache__/*' >/dev/null

echo "built $OUT"
unzip -l "$OUT"
