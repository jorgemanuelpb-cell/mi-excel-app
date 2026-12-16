#!/usr/bin/env bash
# Uso: PWFILE=/ruta/contraseña.txt tools/build.sh /ruta/LIQUIDEZ.xlsm
# Regenera index.html (datos cifrados) en la raíz del repositorio.
set -euo pipefail
T="$(cd "$(dirname "$0")" && pwd)"; export T
export W="$(mktemp -d)"; export OUT="$(dirname "$T")"
: "${PWFILE:?Falta PWFILE con la contraseña}"
mkdir -p "$W/x"; cp "$1" "$W/x/libro.xlsm"
[ -d "$T/node_modules/hyperformula" ] || (cd "$T" && npm i --no-save --silent hyperformula@2.7.1 >/dev/null)
python3 -I "$T/fx.py" "$W/x/libro.xlsm" "$W/fx.json"
python3 -I "$T/fix.py"
node "$T/final.js"
python3 -I "$T/bud.py" "$W/x/libro.xlsm" "$W/budget.json" >/dev/null
python3 -I "$T/pwa.py"
sed -i "s/const C='miexcel-[^']*'/const C='miexcel-$(date +%Y%m%d%H%M)'/" "$OUT/sw.js"
echo "OK: $OUT/index.html"
