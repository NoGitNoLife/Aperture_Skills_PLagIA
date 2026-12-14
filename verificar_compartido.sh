#!/bin/sh
# 1) Copia compartido/*.md a references/ y compartido/scripts/*.py a scripts/ de las 4 skills.
# 2) Comprueba que queden idénticos.
# 3) Comprueba que existan todos los archivos que cada SKILL.md menciona (references/... y scripts/...).
# Uso: sh verificar_compartido.sh
cd "$(dirname "$0")" || exit 1
estado=0
sincronizar() { # origen destino_relativo
  base=$(basename "$1")
  for s in skills/*/; do mkdir -p "${s}$2"; cp "$1" "${s}$2/$base"; done
  n=$(md5sum "$1" skills/*/"$2/$base" | awk '{print $1}' | sort -u | wc -l)
  if [ "$n" -eq 1 ]; then echo "OK     $2/$base idéntico en las skills"; else echo "ERROR  $2/$base difiere"; estado=1; fi
}
for f in compartido/*.md; do sincronizar "$f" references; done
for f in compartido/scripts/*.py; do sincronizar "$f" scripts; done
for s in skills/*/; do
  for ref in $(grep -o '`\(references\|scripts\)/[^`]*`' "${s}SKILL.md" | tr -d '`' | sort -u); do
    if [ ! -f "${s}$ref" ]; then echo "ERROR  ${s}SKILL.md menciona $ref, que no existe"; estado=1; fi
  done
  nombre=$(sed -n 's/^name: *//p' "${s}SKILL.md")
  [ "skills/$nombre/" = "$s" ] || { echo "ERROR  ${s}: name ($nombre) no coincide con la carpeta"; estado=1; }
  largo=$(sed -n 's/^description: *//p' "${s}SKILL.md" | tr -d '\n' | wc -m)
  [ "$largo" -le 200 ] || { echo "ERROR  ${s}: description de $largo caracteres (máximo 200)"; estado=1; }
done
[ $estado -eq 0 ] && echo "Todo correcto."
exit $estado
