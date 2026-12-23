#!/bin/sh
set -eu
curl -fsS --max-time 60 -F "image_file=@${1:?provide an image path}" "${OCR_URL:-http://127.0.0.1:18547}/ocr"
echo
