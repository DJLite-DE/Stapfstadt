#!/bin/bash
# Nutzung: ./build.sh VERSION "Hinweistext"
# Baut die Windows-exe und die passende version.json nach dist/ (lädt nichts hoch).
set -e
cd "$(dirname "$0")"
V=${1:?Version fehlt}; NOTES=${2:-}
RAW=https://raw.githubusercontent.com/DJLite-DE/Stapfstadt/updates
mkdir -p dist
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath \
  -ldflags "-H=windowsgui -s -w -X main.Version=$V -X main.UpdateURL=$RAW/version.json" \
  -o "dist/Stapfstadt-$V.exe" .
SUM=$(sha256sum "dist/Stapfstadt-$V.exe" | cut -d' ' -f1)
python3 - "$V" "$RAW/Stapfstadt-$V.exe" "$SUM" "$NOTES" <<'P'
import json,sys
v,u,s,n=sys.argv[1:5]
json.dump({"version":v,"url":u,"sha256":s,"notes":n},open('dist/version.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
P
echo "Fertig: dist/Stapfstadt-$V.exe und dist/version.json"
