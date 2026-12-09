# Conjunto de desafío (E3): cómo corregir la anotación

El conjunto está en `experimento/desafio/`: fotos de Wikimedia Commons con licencia libre (autor y licencia
de cada una en `creditos.csv`). Las cajas de `labels/` son **propuestas automáticas**: hay que revisarlas
**todas** a mano. Sin esa revisión el E3 no vale como evaluación, y así se declara en el paper.

## Clases (formato YOLO, `clases.txt`)

| id | clase | qué encierra la caja |
|---|---|---|
| 0 | `casco` | **solo el casco**, como en el corpus de entrenamiento |
| 1 | `chaleco` | el chaleco o la prenda reflectante del torso |
| 2 | `cabeza_descubierta` | **la cabeza entera** (pelo o calva, cara y lo que lleve puesto: gorra, sombrero) de toda persona sin casco |

## Reglas

1. **Todas las cabezas visibles** que se reconozcan como cabeza, también las pequeñas del fondo. Si una cabeza
   está tapada a más de la mitad, no se anota.
2. Las propuestas de gorra o sombrero a veces cubren solo la parte de arriba: **agrandarlas hasta abarcar la
   cabeza entera**.
3. Una persona con casco lleva caja `0` (solo el casco) y **no** lleva caja `2`.
4. Chaleco: anotarlo en todas las fotos donde se vea. En las fotos marcadas `chaleco=no` no debería haber
   ninguno; si lo hay, se cambia `chaleco` a `si` en `desafio.csv`.
5. Si una foto no sirve (dibujo, estatua, no se distingue la cabeza), se **borra** su fila de `desafio.csv`
   (no hace falta borrar la imagen).
6. No mirar qué predice el modelo mientras se corrige: se anota lo que hay en la foto.
7. **Casco = casco de seguridad de obra/industria.** Un casco de ciclista, de moto, una capucha o un gorro de
   lana **no** son casco: esa cabeza lleva caja `2` (cabeza descubierta), abarcando la cabeza entera.
8. **Chaleco = la prenda reflectante del torso** (chaleco o chaqueta). El pantalón reflectante, el arnés, las
   cintas y los mosquetones **no** son chaleco: si hay una caja sobre ellos, se borra.
9. Una sola caja por objeto: si hay dos casi iguales sobre la misma cabeza o el mismo chaleco, se borra una.
10. **Barba larga, melena o rastas:** la caja de cabeza termina en la barbilla; lo que cuelga por debajo no entra.

## Cómo se hizo de verdad (9 dic 2026)

La corrección no se hizo en makesense.ai sino con `17_revisar_desafio.py`: una revisión **asistida por IA**
(un modelo de visión distinto del detector y del verificador) foto por foto, con zoom y rejilla en píxeles,
siguiendo estas reglas y las observaciones del equipo (`desafio/NOTAS_REVISION.md`). Cada cambio está en
`desafio/correcciones/dNNN.json` con su motivo; las cajas propuestas siguen intactas en
`desafio/labels_propuesta/` y `desafio/revision_propuesta/`; el resumen está en `desafio/correcciones_resumen.csv`.

Resultado: 211 fotos revisadas, 1 descartada (d129, pintura). En las 210 que quedan: 808 cajas propuestas → 112
borradas, 413 corregidas, 105 añadidas (104 en la revisión asistida + 1 de la verificación humana, d025) → 801 cajas
(135 casco, 215 chaleco, 451 cabeza descubierta). Estas son las cifras del paper (sección 2.7), leídas de
`correcciones_resumen.csv` por `10_agregar_verificador.py`. `15_cerrar_desafio.py` pasa sin errores (210 fotos).

**Verificación humana (hecha, 9 dic 2026):** un miembro del equipo revisó a mano las 30 fotos de
`desafio/muestra_verificacion_humana.txt` (elegidas al azar, semilla 2026, ANTES de aplicar las correcciones).
De 119 cajas, 118 estaban bien y faltaba 1 (un casco pequeño en d025, ya añadido): **acuerdo 99,2 %**.
Detalle en `desafio/verificacion_humana/planilla_verificacion.csv` y `acuerdo.json`. Para cambiar una caja: editar el
JSON de esa foto, `17_revisar_desafio.py aplicar` y `15_cerrar_desafio.py`.
