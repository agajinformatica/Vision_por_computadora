# Paper v4 — cómo se genera

La v4 es la v3 (`../Grupo_02_Paper_v3.docx`) más el verificador de cabeza (segunda etapa) y la anotación
parcial del corpus. **Ninguna cifra del verificador está escrita a mano**: `armar_v4.py` las lee de los JSON
que produce el código y deja la lista de todas las que usó en `cifras_v4.json`.

```bash
bash construir.sh
```

hace, en orden:

| Paso | Script | Produce |
|---|---|---|
| 1 | `experimento/verificador_cabeza/10_agregar_verificador.py` | `experimento/resultados_verificador/agregado.json`, `INFORME_VERIFICADOR.md` |
| 2 | `experimento/verificador_cabeza/12_figuras_paper.py` | `resultados_verificador/figuras_paper/fig_compromiso.png`, `fig_peores.png` |
| 3 | `armar_v4.py` (+ `textos_v4.py`) | `../Grupo_02_Paper_v4.docx`, `cifras_v4.json` |

Entradas de `armar_v4.py`: `agregado.json` (cuatro semillas), `anotacion_parcial.json` (11),
`informe_grupos_sh17.json` (08, kernel de Kaggle) y `geometria_sh17.json` (07, kernel de Kaggle).

## Qué cambia respecto de la v3

- **2.6 (nueva)** Verificación de cabezas descubiertas: datos, partición de SH17 por grupos, umbral θ elegido en
  validación y las dos líneas base (subir τ; HOG + regresión logística).
- **3.7 (nueva)** Resultados: Tabla 5 (clasificación de candidatos frente a clase mayoritaria, HOG y subir τ),
  Tabla 6 (efecto sobre la detección), Figura 4 (compromiso en validación) y Figura 5 (peores casos).
- Resumen (≤ 200 palabras, se comprueba), introducción, discusión, limitaciones (anotación parcial y ruido de
  anotación de SH17), conclusiones y declaración de IA.

El resto de la v3 (detector, tablas 1–4, cifras del detector) no se toca.

## Comprobaciones que hace el código

- `armar_v4.py` se niega a armar con resultados de `PRUEBA_RAPIDA` (salvo `--borrador`, solo para revisar el
  maquetado) y comprueba que las cuatro semillas estén y que el resumen no pase de 200 palabras.
- Cada kernel de semilla (`09_verificador_cabeza.py`) reproduce antes las cifras del detector que ya están en el
  paper (TP/FP/FN, conteo y AP por tamaño) y aborta si no coinciden.

## Antes de entregar

1. Abrir el .docx en Word, actualizar campos (índice) y revisar que tablas y figuras no se partan entre páginas.
2. Exportar a PDF desde Word.
3. Si se cambia cualquier resultado, **no editar cifras a mano en Word**: volver a correr `construir.sh`.

## Redacción (9 dic 2026)

`estilo_v4.py` guarda las frases de la v3 reescritas para que suenen naturales (impersonal, frases más
cortas, sin guiones sueltos ni espacios de más). `armar_v4.cambiar()` comprueba frase a frase que no aparece ni
desaparece ninguna cifra; la única cifra nueva declarada es β = 2 (la v3 decía que el F2 pondera la exhaustividad
«cuatro veces», y con β = 2 pesa el doble). Las secciones 2.7 y 3.8 y la Tabla 7 (conjunto de desafío) salen de
`agregado.json` (claves `E3/...` y `E3_conjunto`).
