#!/bin/sh
# Sincroniza el material compartido y crea en dist/ un .zip por skill (la carpeta de la skill queda como raíz del zip)
# y un plugin con las cuatro (plugin-calificacion-integridad-academica.zip), para las apps que suben skills en Plugins.
# Uso: sh empaquetar.sh
cd "$(dirname "$0")" || exit 1
sh verificar_compartido.sh || { echo "Se detiene: el material compartido difiere."; exit 1; }
mkdir -p dist
cd skills || exit 1
for s in */; do s=${s%/}; rm -f "../dist/$s.zip" 2>/dev/null; zip -qr "../dist/$s.zip" "$s" -x "*/__pycache__/*" "*.pyc" && echo "Creado dist/$s.zip"; done
# Plugin: .claude-plugin/plugin.json y README.md de plugin/, y las cuatro skills en skills/.
P=plugin-calificacion-integridad-academica
tmp=$(mktemp -d) || exit 1
mkdir -p "$tmp/skills"
cp -R ../plugin/.claude-plugin ../plugin/README.md "$tmp/"
for s in */; do cp -R "$s" "$tmp/skills/"; done
rm -f "../dist/$P.zip" 2>/dev/null
dist=$(cd ../dist && pwd)
(cd "$tmp" && zip -qr "$dist/$P.zip" .claude-plugin README.md skills -x "*/__pycache__/*" "*.pyc") && echo "Creado dist/$P.zip"
rm -rf "$tmp"
