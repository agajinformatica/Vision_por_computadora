#!/usr/bin/env bash
# Regenera Grupo_02_Paper_v4.docx desde los resultados del verificador (cuatro semillas).
# Uso: bash construir.sh            (desde cualquier carpeta)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
TG="$(cd "$AQUI/../.." && pwd)"
EXP="$TG/experimento"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
PY="${PY:-$TG/../.venv/bin/python3}"     # el venv del curso (ultralytics, matplotlib, python-docx)

# 1. Agregado de las cuatro semillas e informe (resultados_verificador/agregado.json, INFORME_VERIFICADOR.md)
"$PY" "$EXP/verificador_cabeza/10_agregar_verificador.py"
# 2. Figuras 4 y 5 del paper (resultados_verificador/figuras_paper/)
"$PY" "$EXP/verificador_cabeza/12_figuras_paper.py"
# 3. v3 descomprimida -> v4 (texto, tablas y figuras leídos de los JSON; cifras usadas en cifras_v4.json)
unzip -q "$TG/doc-borrador/Grupo_02_Paper_v3.docx" -d "$TMP/v3"
"$PY" "$AQUI/armar_v4.py" "$TMP/v3" "$TMP/v4"
rm -f "$TG/doc-borrador/Grupo_02_Paper_v4.docx"
(cd "$TMP/v4" && zip -q -X -r "$TG/doc-borrador/Grupo_02_Paper_v4.docx" .)
echo "Listo: $TG/doc-borrador/Grupo_02_Paper_v4.docx"
