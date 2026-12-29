#!/usr/bin/env bash
# Zip report/ + figures/*.pdf for Overleaf (New Project -> Upload Project).
set -euo pipefail
cd "$(dirname "$0")/.."
rm -f report_upload.zip
tmp=$(mktemp -d)
mkdir -p "$tmp/report/figures"
cp report/*.tex report/*.cls report/*.bib "$tmp/report/"
cp figures/*.pdf "$tmp/report/figures/" 2>/dev/null || true
(cd "$tmp/report" && python -c "import shutil; shutil.make_archive('../report_upload', 'zip', '.')")
mv "$tmp/report_upload.zip" . && rm -rf "$tmp"
echo "wrote report_upload.zip  (upload it to Overleaf)"
