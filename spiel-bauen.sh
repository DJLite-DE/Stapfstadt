#!/bin/bash
# Fügt src/*.js zusammen und baut game/spiel.js (braucht Node und "npm install")
set -e
cd "$(dirname "$0")"
cat src/a.js src/b_welt.js src/c_stadt.js src/d_leben.js src/e_gross.js src/e_lager.js src/e_vorspann.js src/f_ton.js src/g_ui.js src/h_main.js > src/_all.js
npx esbuild src/_all.js --bundle --minify-whitespace --minify-syntax --charset=utf8 --outfile=game/spiel.js
rm src/_all.js
