# Verificador de cabeza (segunda etapa)

**Problema.** El detector YOLO26n del paper toma por casco una cabeza calva, una gorra o un sombrero,
sobre todo en primer plano. El diagnóstico está en `../PROTOCOLO_CABEZAS_DESCUBIERTAS.md`.

**Solución.** Una segunda etapa revisa cada caja «casco» del detector con un clasificador
`yolo26n-cls` (casco frente a sin_casco) y descarta las que son una cabeza descubierta.

- **El detector no se reentrena.** La comparación de los tres modelos con cuatro semillas, que es el
  núcleo del paper, queda igual.
- El verificador se entrena una vez por semilla del detector (42, 7, 123 y 2026). Así se reporta como
  el resto: media ± sd.

## Por qué SH17

Cascos y cabezas se toman de **SH17** (Ahmad y Rahimi, 2025; ya citado en el paper):

- 8 099 fotos de Pexels con cabeza, casco y chaleco anotados en **todas** las fotos;
- 11 985 cabezas y 927 cascos, con gente de muchos tipos (incluye gorras y calvos);
- licencia CC BY-NC-SA 4.0 (uso de investigación).

Las cabezas sin casco del corpus no sirven para esto: son sobre todo rostros con cabello de un
subconjunto de mascarillas, y Roboflow anota una sola clase por foto.

## Qué garantiza que el código y el paper coincidan

- `extraer_funciones_05.py` copia **literalmente** las funciones de evaluación de
  `05_entrenamiento_semillas.ipynb` a `funciones_05.py`. El resultado guarda el SHA-1 del notebook.
- E1 evalúa con el `predictions.json.gz` de cada semilla: las mismas predicciones que dieron las cifras
  del paper. En la corrida real, un `assert` exige que la condición sin verificador reproduzca
  exactamente los TP, FP y FN de la semilla, el conteo por foto (τ de F2 y 0,25) y el AP50-95 por tamaño.
  - Se comprobó en local el 8 de diciembre para las cuatro semillas. Por ejemplo, la semilla 42 da
    6 625 / 2 210 / 530 en casco.
- El umbral θ del verificador se elige en validación, nunca en prueba, con un coste fijado antes de ver
  resultados: el menor θ que descarta como mucho el 1 % de los cascos reales de validación (candidatos
  con conf >= τ). Se prefiere perder pocos cascos porque un casco real descartado genera una falsa alarma
  de «sin casco».
- SH17 se reparte **por grupos** (`08_grupos_sh17.py`, kernel `agajarnold/epp-grupos-sh17`): fotos casi
  iguales o de la misma sesión de Pexels quedan del mismo lado. La prueba de SH17 son los grupos que están
  enteros en el val oficial; el resto se reparte train/val por grupo. Un `assert` exige que ningún grupo
  caiga a los dos lados.

## Evaluaciones

| | Datos | Qué mide |
|---|---|---|
| E1 | Prueba por grupos del corpus (3 142) | Cuánto cuesta el verificador: casco y chaleco con τ de F2 y con 0,25, AP, y el subconjunto anotado por completo (Construction-PPE y CHV) |
| E2 | Prueba de SH17 (grupos enteros del val oficial), no vista por ningún modelo | Cabezas descubiertas tomadas por casco y exhaustividad del casco, por tamaño de la cabeza |
| E3 | Conjunto de desafío anotado a mano | Calvo, cabello, gorra y sombrero, con y sin chaleco, de cerca y de lejos |

## Cómo se corre

```bash
cd "TRABAJO GRUPAL/experimento/verificador_cabeza"
kaggle kernels push -p kernels/grupos_sh17       # una sola vez: grupos_sh17.csv
python3 extraer_funciones_05.py && python3 generar_kernels.py
kaggle kernels push -p kernels/prueba            # prueba rápida (submuestra, 2 épocas)
kaggle kernels push -p kernels/semilla_42        # y luego 7, 123 y 2026
kaggle kernels output agajarnold/epp-verificador-s42 -p ../resultados_verificador/semilla_42
python3 10_agregar_verificador.py                # → ../resultados_verificador/INFORME_VERIFICADOR.md
```

La prueba rápida y el kernel de grupos corren en CPU: solo validan el código o agrupan imágenes, y así
no esperan la cola de GPU T4 de Kaggle. Las cuatro semillas corren en GPU T4, como las del detector.

Cada kernel monta tres inputs:

- el corpus (`agajarnold/epp-casco-chaleco-yolo26`);
- SH17 (`mugheesahmad/sh17-dataset-for-ppe-detection`);
- la salida del kernel de su semilla (`agajarnold/epp-yolo-semilla-<S>`);
- la partición por grupos de SH17 (`agajarnold/epp-grupos-sh17`, que produce `grupos_sh17.csv`).

## Respuesta a las preguntas de las láminas del docente

| Pregunta | Dónde se responde (`INFORME_VERIFICADOR.md`) |
|---|---|
| ¿Cuántas fotos por clase? | «Datos del verificador»: recortes casco / sin_casco por split, fuente y tipo, y la razón |
| ¿Cuánto saca la clase mayoritaria? | «Clasificación de candidatos»: exactitud de decir siempre «casco», que es lo que hace el detector solo |
| ¿Macro-F1 y matriz? | «Clasificación de candidatos»: matriz 2×2, P/R/F1 por clase y macro-F1, en validación y en la prueba de SH17 |
| ¿Qué error cuesta más? ¿Qué umbral y por qué? | «Umbrales»: θ con coste fijado en validación; figura de compromiso y curva de θ |
| ¿Contra qué línea base? | Condición «alto»: subir el τ del casco hasta el mismo coste en validación |
| ¿Qué mAP, por clase y tamaño? | E1, «AP por clase y tamaño COCO», sin y con verificador |
| ¿Contra qué cuentas? | E1: MAE y sesgo del conteo por foto, en las tres condiciones |
| ¿Cómo partiste los datos? | Corpus: partición por grupos de la semilla. SH17: partición por grupos (08) |
| ¿Preentrenado? ¿Peores casos? | `yolo26n-cls` preentrenado en ImageNet; mosaicos `figuras/peores_*` de la prueba de SH17 |

## Formato del conjunto de desafío (E3)

```
desafio/
  desafio.csv      archivo, escenario (casco|calvo|cabello|gorra|sombrero), chaleco (si|no), encuadre (cerca|lejos)
  images/<archivo>
  labels/<archivo sin extensión>.txt     YOLO: 0 casco · 1 chaleco · 2 cabeza_descubierta
```

Se sube como dataset de Kaggle y se pone su nombre en `DESAFIO` de `generar_kernels.py`.

## Después de las semillas (9 dic 2026)

Las cuatro semillas corrieron en GPU Tesla T4 (`epp-verificador-s42`, `-s7`, `-s123`, `-s2026`); sus salidas
están en `../resultados_verificador/semilla_<S>/`. Las cuatro reproducen las cifras del detector del paper
(campo `E1_prueba_grupos.reproduce_paper`). Los kernels de respaldo en CPU (`epp-verificador-cpu-s*`) no se
usan: el agregado exige el mismo hardware en las cuatro semillas.

| Script | Qué hace |
|---|---|
| `16_evaluar_externo.py` + `generar_externo.py` | Kernel `epp-evaluacion-externa` (GPU T4): rehace los candidatos de SH17 de la semilla 42 con las funciones de 09 copiadas literalmente, **comprueba que la matriz del verificador coincide** con la publicada y dibuja la Figura 5 limpia. Si se monta el conjunto de desafío, corre el E3 con los cuatro verificadores ya entrenados y comprueba que ninguna foto del desafío sea copia del corpus. Las fotos que marque por dHash se revisan a ojo y se anotan en `resultados_verificador/externo/fuga_revisada.json`; `10_agregar` falla si alguna queda sin revisar o es copia |
| `13_descargar_desafio.py` | Candidatas del conjunto de desafío desde Wikimedia Commons (solo licencias libres; autor y licencia por foto) |
| `14_preparar_desafio.py` | Hojas de contacto para elegir a mano y pre-anotación YOLO (propuestas, el equipo las corrige) |
| `15_cerrar_desafio.py` | Valida la anotación corregida y calcula el encuadre |
| `INSTRUCCIONES_ANOTACION_DESAFIO.md` | Cómo corregir las cajas (makesense.ai) |
