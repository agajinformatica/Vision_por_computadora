# Correcciones que hay que llevar al paper (Grupo 02 · EPP con YOLO26)

> **Qué es este archivo.** Es una lista de trabajo para el equipo y **no forma parte del paper**. Reúne lo que
> hay que cambiar en `Grupo_02_Paper.docx` (y en la presentación) después de dos hallazgos: la fuga de datos de
> la partición original y el optimizador real del entrenamiento. Ni el `.docx` ni el `.pptx` se han tocado: los
> cambios los hace el equipo a mano.
>
> **Fecha:** 4 de diciembre de 2026 · rama `reentrenamiento-semillas` · **cifras de las cuatro semillas
> rellenadas el 5 de diciembre de 2026**.
>
> **Aplicado el 5 de diciembre de 2026** en una copia, `Grupo_02_Paper_v2.docx` (y su `.pdf`, 11 páginas;
> el límite es de 20). El original `Grupo_02_Paper.docx` no se tocó. La copia sigue el orden de resultados
> de §4 y numera la tabla de la fuga como **Tabla 2**; la comparación pasa a Tabla 3 y la tabla por clase a
> Tabla 4. Se rehicieron las Figuras 2 (matrices con τ, semilla 42) y 3 (las dos fotos de la Figura 3
> original quedaron en entrenamiento con la partición por grupos). Cómo se generó: `paper_v2/LEEME.md`.
>
> **Convenciones.** Los marcadores entre dobles llaves que había en este archivo ya se sustituyeron por las
> cifras de las corridas con cuatro semillas (42, 7, 123 y 2026). Junto a cada cifra se indica el archivo y la
> sección de donde sale. Los valores se copian redondeados a tres decimales, como en los informes. Lo que
> no está agregado en AGR (tiempos, variante sin NMS, matriz de confusión) es la **media de las cuatro
> semillas** calculada a partir de JSON_S, y así se indica. Al pasar las cifras al docx, buscar dobles llaves de
> apertura y comprobar que no queda ninguna (la §9 lista el único marcador que sigue abierto). Los números de la fuga,
> la partición y el optimizador se citan con su archivo de origen.
>
> Rutas relativas a `TRABAJO GRUPAL/`. Los informes de `experimento/resultados_semillas/` ya existen:
> `06_agregar_semillas.py` generó `agregado/INFORME_AGREGADO.md` y `08_sensibilidad_similitud.py`,
> `sensibilidad/INFORME_SENSIBILIDAD.md` (ambos del 5 de diciembre de 2026, con las cuatro semillas).

---

## 0 · Archivos de origen

| Abreviatura | Archivo | Qué aporta |
|---|---|---|
| PAPER | `doc-borrador/Grupo_02_Paper.docx` (y `.pdf`) | Texto actual (párrafos citados por sección) |
| PPT | `doc-borrador/Presentacion_Paper_EPP_YOLO26.pptx` | Cifras de la exposición parcial (13 diapositivas) |
| PESOS | `experimento/resultados/entregables/{yolov8n,yolo11n,yolo26n}_best.pt` | `train_args` reales: optimizador, lr0, versión |
| FUGA | `experimento/evaluacion_fuga/resultados_paso1.csv` + `LEEME.md` + `07_evaluar_fuga.py` | Pesos del paper reevaluados en test completo / estricto / copias |
| DEDUP | `experimento/particiones_limpias/INFORME.md` + `informe_deduplicacion.json` | Deduplicación estricta con train intacto (cuánto test y val eran copia) |
| GRUPOS | `experimento/particiones_grupos/INFORME.md` + `informe.json` + `grupos.csv` | Nueva partición por grupos 70/15/15 |
| DINO | `experimento/evaluacion_fuga/similitud_dinov2_test.csv` | Similitud máxima DINOv2 de cada imagen del test nuevo con train+val |
| NB05 | `experimento/05_entrenamiento_semillas.ipynb` | Protocolo con semillas y evaluación ampliada |
| AGR | `experimento/resultados_semillas/agregado/INFORME_AGREGADO.md` (disponible) | Media ± sd, diferencias pareadas, bootstrap |
| SENS | `experimento/resultados_semillas/sensibilidad/INFORME_SENSIBILIDAD.md` (disponible) | Test «lejano» (DINOv2 < 0,75) y bandas |
| JSON_S | `experimento/resultados_semillas/semilla_<S>/resultados_semilla_<S>.json` (disponible) | Entorno, NMS, variante `nms=False`, τ por modelo |

---

## 1 · Evidencia verificada (de dónde sale cada número)

### 1.1 Optimizador: MuSGD, no AdamW

- Los tres `*_best.pt` guardan en `train_args`: `optimizer: MuSGD`, `lr0: 0.01`, `lrf: 0.01`, `momentum: 0.937`,
  `weight_decay: 0.0005`, `warmup_epochs: 3.0`, versión `8.4.175` (PESOS, leído con `torch.load`). Vale para
  **los tres modelos**, YOLOv8n incluido.
- Motivo: con `optimizer='auto'`, Ultralytics calcula las iteraciones como ⌈n_train / max(lote, 64)⌉ × épocas =
  ⌈14 729 / 64⌉ × 50 = 231 × 50 = **11 550 > 10 000** y en ese caso elige MuSGD con lr0 0,01. AdamW con
  lr 0,001667 (= 0,002 × 5 / (4 + nc)) es la rama de **≤ 10 000 iteraciones**, que no fue la que corrió. El
  paper (§2.4), `RESULTADOS.md`, `REFERENCIA_PARRAFOS.md` y las diapositivas 7 y 8 copiaron esa rama.
- En el protocolo nuevo, train tiene 14 660 imágenes → 230 × 50 = 11 500 iteraciones → **también MuSGD**.
  `04b_particion_por_grupos.py` impone `train ≥ 12 801` precisamente para no cambiar de optimizador
  (GRUPOS, restricción `train_mayor_igual_12801: True`). NB05 registra `optimizador.tipo` y `lr_inicial` por
  modelo y `06_agregar_semillas.py` comprueba que coincidan entre semillas.
- **Por qué el JSON dice `lr_inicial: 0.03` si `lr0` es 0,01.** MuSGD trabaja con **dos grupos de
  parámetros**: los JSON de las semillas registran `lr_grupos: [0.01, 0.03]` (y `train_args_lr0: 0.01`).
  `lr_inicial` es la del grupo con la tasa más alta, no una contradicción. En el paper basta con escribir
  «MuSGD (lr0 0,01; Ultralytics aplica 0,03 a un segundo grupo de parámetros)», o solo «lr0 0,01».

### 1.2 YOLO26n se evaluó con la cabeza one-to-many + NMS

- En `yolo26n_best.pt` la configuración del modelo declara `end2end: True` y la cabeza tiene la rama
  one-to-one (`one2one_cv2`), pero el modelo cargado queda con `end2end = False` (PESOS). Con `nms=None`, que es
  el valor por defecto, `model.val()` usa la rama one-to-many y aplica NMS con IoU 0,7 (NB05, celda 19, y
  `07_evaluar_fuga.py`: `conf=0.001, iou=0.7`). Es decir, los tres modelos se evaluaron **con el mismo
  posprocesado (NMS IoU 0,7)**, no en el modo end-to-end sin NMS que el paper describe en la Introducción.
- El protocolo nuevo evalúa además la variante `nms=False` (end-to-end) de YOLO26n, solo como información
  (`test_variante_nms_false` en JSON_S; `06` **no** la agrega, hay que leerla de los cuatro JSON).

### 1.3 Fuga de datos en la partición original

**Cuánto había** (DEDUP; regla: train intacto, se quita de val lo que tiene gemela en train y de test lo que
tiene gemela en train o en la val ya limpia):

| Split | Antes | Después | Excluidas | % excluido | Motivo (copia exacta / aumentada / misma escena) |
|---|---:|---:|---:|---:|---|
| val | 4 044 | 1 044 | 3 000 | **74,2 %** | 987 / 1 628 / 385 |
| test | 2 171 | 374 | 1 797 | **82,8 %** | 577 / 976 / 244 (gemela en train 1 596, en val 201) |

Gemela = md5 idéntico, o dHash ≤ 8 con RMS ≤ 0,1, o coseno ≥ 0,88 entre embeddings ResNet50 ImageNet (GAP
2048-d, 224 px, máximo entre la imagen y su reflejo). El umbral 0,88 se calibró con mosaicos visuales por
banda (DEDUP, «Calibración visual»). 181 de las exclusiones de test tienen la gemela en **otra fuente**
(hay 2 057 pares exactos CHV↔Roboflow en el corpus): Roboflow «Combined» reempaqueta imágenes de CHV.

**Cuánto inflaba** (FUGA; pesos del paper, semilla 42, Ultralytics 8.4.226 en CPU, conf 0,001, IoU 0,7):

| Conjunto | Imágenes | Modelo | mAP50 | mAP50-95 | AP50 casco | AP50 chaleco | AP50-95 casco | AP50-95 chaleco |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| completo | 2 171 | YOLOv8n | 0,8381 | 0,5212 | 0,9129 | 0,7633 | 0,5328 | 0,5096 |
| completo | 2 171 | YOLO11n | 0,8441 | 0,5218 | 0,9142 | 0,7739 | 0,5330 | 0,5105 |
| completo | 2 171 | YOLO26n | 0,8555 | 0,5314 | 0,9208 | 0,7902 | 0,5356 | 0,5272 |
| estricto | 374 | YOLOv8n | 0,8120 | 0,5008 | 0,8683 | 0,7556 | 0,5107 | 0,4909 |
| estricto | 374 | YOLO11n | 0,8144 | 0,4977 | 0,8687 | 0,7600 | 0,5086 | 0,4867 |
| estricto | 374 | YOLO26n | 0,8213 | 0,5042 | 0,8746 | 0,7681 | 0,5062 | 0,5022 |
| copias | 1 797 | YOLOv8n | 0,8428 | 0,5251 | 0,9230 | 0,7625 | 0,5383 | 0,5119 |
| copias | 1 797 | YOLO11n | 0,8492 | 0,5265 | 0,9245 | 0,7740 | 0,5393 | 0,5137 |
| copias | 1 797 | YOLO26n | 0,8624 | 0,5369 | 0,9312 | 0,7937 | 0,5417 | 0,5320 |

Lectura (cálculo propio sobre esa tabla):

- Del test completo al estricto, YOLO26n pierde **0,0342 de mAP50** (0,8555 → 0,8213) y 0,0272 de mAP50-95;
  YOLOv8n pierde 0,0261 y 0,0204; YOLO11n, 0,0297 y 0,0241. El modelo que más «ganaba» es el que más pierde.
- En el estricto los tres quedan en **0,4977–0,5042 de mAP50-95 (rango 0,0065)** y 0,8120–0,8213 de mAP50
  (rango 0,0093). La ventaja de YOLO26n sobre YOLOv8n pasa de +0,0102 a **+0,0034** en mAP50-95 y de +0,0174 a
  +0,0093 en mAP50; YOLO11n queda por debajo de YOLOv8n en mAP50-95 (−0,0031).
- En el estricto, YOLO26n tiene el **AP50-95 de casco más bajo** de los tres (0,5062) y la ventaja en chaleco
  (AP50) baja de +0,0269 a +0,0125 sobre YOLOv8n.
- Cautelas: el estricto tiene 374 imágenes, 837 cascos y 168 chalecos, sin intervalo de confianza; no es una
  muestra aleatoria del test (es lo que queda tras quitar lo repetido), así que la caída mezcla el efecto de la
  fuga y la dificultad propia de ese subconjunto. Sirve para decir que **la ventaja publicada no se sostiene**,
  no para ordenar los modelos.
- Las cifras «completo» (8.4.226, CPU, lote 8) no son idénticas a las del paper (8.4.175, GPU): YOLO26n 0,8555
  frente a 0,8592 de mAP50 y 0,5314 frente a 0,5322 de mAP50-95. Medida con las cifras del paper, la caída de
  YOLO26n en mAP50 sería de 0,038. Usar siempre la tabla de FUGA (mismo código para los tres conjuntos).

### 1.4 Nueva partición por grupos

(GRUPOS)

- **Grupos**: componentes conexas (union-find) del grafo cuyas aristas son md5 idéntico, dHash ≤ 8 con
  RMS ≤ 0,1, o coseno ≥ 0,88 en ResNet50 ImageNet con volteo (máximo de orig·orig, flip·orig y orig·flip). Salen
  **6 872 grupos**, 2 614 de una sola imagen; los dos mayores tienen 6 697 y 906 imágenes.
- **Asignación**: los grupos de más de 300 imágenes van a train (los dos mayores, 7 603 imágenes); el resto se
  reparte de forma voraz con búsqueda local, minimizando la desviación respecto al 70/15/15 en imágenes,
  instancias de casco y chaleco, imágenes con chaleco e imágenes por fuente (semilla 42).
- **Resultado**:

| Split | Imágenes | Grupos | Casco | Chaleco | Razón | Roboflow / C-PPE / CHV |
|---|---:|---:|---:|---:|---:|---|
| train | 14 660 | 4 524 | 33 390 | 6 895 | 4,84 : 1 | 12 964 / 779 / 917 |
| val | 3 142 | 1 170 | 7 155 | 1 478 | 4,84 : 1 | 2 779 / 167 / 196 |
| test | 3 142 | 1 178 | 7 155 | 1 477 | 4,84 : 1 | 2 778 / 167 / 197 |

  (Número de grupos por split calculado con `grupos.csv`.) Cada fuente queda 70/15/15; 9 552 imágenes cambian
  de split respecto a la partición original.
- **Autoverificación** (recalculada desde cero con los splits nuevos): **0 aristas entre splits** (md5 0,
  dHash+RMS 0, coseno 0) sobre 1 103 375 aristas de coseno y 14 724 de dHash+RMS en todo el corpus.
- **Verificación independiente con otro embedding** (DINO; DINOv2 ViT-S/14, 224 px, con volteo; similitud
  máxima de cada imagen de test con cualquier imagen de train+val): mediana 0,675, máximo 0,951.
  Imágenes de test por encima de cada corte:

| Corte | ≥ 0,75 | ≥ 0,80 | ≥ 0,82 | ≥ 0,85 | ≥ 0,88 |
|---|---:|---:|---:|---:|---:|
| Imágenes (de 3 142) | 588 (18,7 %) | 185 (5,9 %) | 105 (3,3 %) | 40 (1,3 %) | 4 (0,1 %) |

  El «residuo de ~3 %» corresponde al corte 0,82 (105 imágenes: 76 Roboflow, 23 Construction-PPE, 6 CHV).
  El test «lejano» de `08` (DINOv2 < 0,75) tiene **2 554 imágenes, 5 874 cascos y 1 207 chalecos** (cálculo
  propio con DINO y las etiquetas de `dataset_unificado`).

### 1.5 Protocolo nuevo

NB05 + `semillas/generar_kernels.py`: semillas **42, 7, 123 y 2026** (un kernel de Kaggle por semilla), 50
épocas, imgsz 640, lote 32, `optimizer='auto'` (→ MuSGD, §1.1), paciencia 15, pesos preentrenados en COCO,
**Ultralytics 8.4.226 fijado** (`VERSION_ULTRALYTICS`), GPU Tesla T4 (`machine_shape: NvidiaTeslaT4`).
Evaluación: una pasada de val y otra de test a conf 0,001, NMS IoU 0,7, `max_det` 300; τ elegido en **val** por
máximo **F2 macro**; además τ = 0,25, τ por clase (máximo F2 de cada clase), τ de máximo F1 y τ de mínimo error
de conteo como referencias; matriz de confusión propia con «fondo» a τ; AP por tamaño COCO (pycocotools, áreas
en píxeles originales); error de conteo por foto frente a las etiquetas y frente a la línea base «mediana de
train»; desglose por fuente; peores casos. Agregación (`06`): media ± sd (n − 1) [mín–máx], diferencias
pareadas por semilla y **bootstrap pareado por grupo de imágenes** (B = 1 000; se remuestrean los 1 178 grupos del test de
`particiones_grupos/grupos.csv`, con los mismos índices para todas las semillas y modelos; IC 95 % por
percentiles).

---

## 2 · Resumen de cambios

| # | Sección del paper | Qué dice ahora | Qué debe decir | Por qué | Fuente |
|---|---|---|---|---|---|
| 1 | Resumen | «En las 2171 imágenes de prueba, YOLO26n obtuvo un mAP50-95 de 0,5322 (mAP50 de 0,8592): una mejora relativa de 2,1 % … mayor exhaustividad (0,8526) … +0,0272 … +0,0081» | Plantilla §5.1 con media ± sd de cuatro semillas sobre la partición por grupos, y una frase sobre la fuga | Las cifras vienen de un test con ~83 % de copias o misma escena | FUGA, DEDUP, AGR |
| 2 | Resumen | «provienen de una única ejecución por modelo» | «cuatro semillas por modelo; IC bootstrap pareado» | Cambio de protocolo | NB05 |
| 3 | 1 Introducción, aportes | (i) comparación … (ii) análisis por clase … (iii) protocolo reproducible | Añadir (iv): auditoría de la fuga de la partición pública y partición por grupos sin fuga | Es un aporte medido y reutilizable | DEDUP, GRUPOS |
| 4 | 1 Introducción | YOLO26 «ofrece un modo opcional de inferencia de extremo a extremo sin NMS» (sin decir qué modo se evalúa) | Mantener, y añadir en Métodos que se evaluó la rama one-to-many con NMS | Que no se lea que se midió el modo sin NMS | PESOS, NB05 |
| 5 | 2.2 Conjuntos de datos | «Se conservaron las particiones … definidas por los autores de cada fuente, para reducir el riesgo de que fotogramas próximos … aparezcan tanto en entrenamiento como en prueba» | Párrafo §3.1: las particiones originales tenían fuga; se repartió por grupos | La afirmación es falsa: el 82,8 % del test tenía gemela en train/val | DEDUP |
| 6 | Tabla 1, última columna | 12795/3800/1926 · 886/113/114 · 1048/131/131 · 14729/4044/2171 | 12 964/2 779/2 778 · 779/167/167 · 917/196/197 · **14 660/3 142/3 142** | Partición nueva | GRUPOS |
| 7 | 2.3 Preprocesamiento | «la evaluación utiliza los pesos best.pt de cada modelo sobre la partición de prueba» | «… sobre la partición de prueba por grupos (§2.2), con cada semilla» | Partición nueva | NB05 |
| 8 | 2.4 Modelos y protocolo | «semilla 42 y AdamW con una tasa de aprendizaje inicial de 0,001667 (elegida automáticamente por la librería)» | «`optimizer='auto'`, que con más de 10 000 iteraciones selecciona MuSGD con lr0 = 0,01; cuatro semillas (42, 7, 123, 2026)» | El optimizador real es MuSGD en los tres modelos | PESOS |
| 9 | 2.4 | «Ultralytics 8.4.175, PyTorch 2.11.0, CUDA 12.8 y Python 3.13.15» | «Ultralytics 8.4.226 (versión fijada), PyTorch 2.11.0, CUDA 13.0, Python 3.13.16» | Las corridas nuevas usan otra versión | NB05, JSON_S `entorno` (igual en las cuatro semillas; torch registrado como `2.11.0+cu130`) |
| 10 | 2.4 | «El entrenamiento tomó 120,4 … 121,9 … 132,9 minutos» | Tiempos medios por semilla: 115,5 (YOLOv8n), 116,0 (YOLO11n) y 138,0 min (YOLO26n) | Otro train y otra versión | JSON_S `tiempos_s.entrenamiento`, media de cuatro semillas (AGR no agrega tiempos) |
| 11 | 2.4 | «Se configuró una detención temprana … que no llegó a activarse» | Se mantiene: las doce corridas completaron 50 épocas; la detención temprana no se activó | Podía activarse con el train nuevo, pero no ocurrió | AGR §1 |
| 12 | 2.4 | «Mantener el mismo corpus, aumentos, semilla e hiperparámetros permite comparar las arquitecturas» | La misma semilla no iguala el azar entre arquitecturas: por eso cuatro semillas y diferencias pareadas | Corrección de razonamiento | NB05 |
| 13 | 2.5 Métricas | Solo mAP50-95, mAP50, P y R; «conjunto de prueba de 2171 imágenes no utilizadas para entrenar» | Párrafo §3.3: τ en val por F2 macro, punto 0,25, τ por clase, NMS IoU 0,7, AP por tamaño, conteo, fuente, bootstrap | Preguntas del docente; P y R de Ultralytics se toman en el F1 máximo **del propio test** | NB05 celdas 15 y 19 |
| 14 | 2.5 (nuevo) | — | Declarar que YOLO26n se evalúa con one-to-many + NMS (IoU 0,7) como los otros dos; variante `nms=False` como información | Comparación con el mismo posprocesado | PESOS, NB05 |
| 15 | 3 Resultados, Tabla 2 | Fila única por modelo (0,8415/0,8473/0,8592 …) | Media ± sd de cuatro semillas, plantilla §4.2 | Fuga + una sola corrida | AGR §2 |
| 16 | Tabla 3 | mAP50 por clase y brechas 0,1509/0,1416/0,1318 | AP50 y AP50-95 por clase y por tamaño, plantilla §4.3 | Pregunta 2 del docente | AGR §2, secciones A y E |
| 17 | Figura 2 | Matrices de Ultralytics a conf 0,001 | Matriz propia a τ elegido en val (y a 0,25) | La de Ultralytics 8.4.175 empareja a conf 0,001 e IoU 0,45: la fila «fondo» se infla | NB05 celda 19; figuras `umbral_y_confusion_<modelo>_*.png` |
| 18 | 3 Resultados (nuevo) | — | Subsección «Medición de la fuga» con la tabla de §1.3 | Es un resultado ya medido | FUGA |
| 19 | 3 Resultados (nuevo) | — | Sensibilidad por similitud (test lejano) | Cubre el residuo de la verificación DINOv2 | SENS |
| 20 | 4 Discusión | «La mejora de 0,0107 … sugiere una mayor eficiencia estructural»; precisión/exhaustividad 0,7505/0,8526; «21 de 1 057»; «brecha … 0,1318» | Plantillas §5 condicionadas al IC | Todas esas cifras vienen del test con fuga | FUGA, AGR, SENS |
| 21 | 4 Limitaciones | «una única ejecución por modelo, por lo que no se estimó la variabilidad» | Párrafo de amenazas a la validez §3.4 | Cambio de protocolo y nuevas limitaciones | GRUPOS, DINO |
| 22 | 4 Conclusión | «YOLO26n supera a YOLOv8n y a YOLO11n en mAP50 y mAP50-95 y logra la mayor exhaustividad» | Plantilla condicional §5.3 | No sostenido en el test estricto | FUGA |
| 23 | 4 Trabajo futuro | «repetir el entrenamiento con varias semillas; explorar la inferencia sin NMS …» | Quitar «varias semillas» (ya hecho); mantener sin NMS solo si no se informa la variante `nms=False`; añadir seguimiento en video | Ya se hizo | NB05 |
| 24 | Declaración de IA | «entre octubre y noviembre de 2026 … ejecutar … la revisión, verificar los metadatos … y generar código» | Extender a diciembre de 2026 y a la auditoría de fuga y la partición | Coherencia con lo hecho | — |

---

## 3 · Párrafos de reemplazo (listos para pegar)

> Redactados para sustituir párrafos completos. Las cifras con marcador se rellenan con los informes. Se
> mantiene la numeración de referencias del paper ([24] YOLO26, [27] Roboflow, [28] Construction-PPE, [8] CHV).

### 3.1 · §2.2 Conjuntos de datos y partición (sustituye el párrafo que empieza «El corpus se construyó…»)

> El corpus se construyó con tres conjuntos de datos públicos. «Personal Protective Equipment - Combined
> Model», versión 8 [27], aporta 44 002 imágenes con catorce clases de EPP; Construction-PPE [28], 1 416
> imágenes y la mejor representación del chaleco; y CHV (Color Helmet and Vest) [8], 1 330 imágenes
> seleccionadas por sus autores de unas 10 000. Se unificaron las etiquetas de las tres fuentes en dos clases,
> casco y chaleco. Se descartó un cuarto conjunto, Pictor-v3 [29]: su subconjunto público solo distribuye las
> etiquetas de 774 imágenes, con 1 646 instancias de casco frente a 42 de chaleco (39,2 : 1), un desbalance muy
> superior al de las otras fuentes (Tabla 1).
>
> Antes de entrenar se auditó la separación entre entrenamiento, validación y prueba. Las particiones
> distribuidas por las fuentes no eran independientes: «Combined Model» publica varias copias aumentadas de
> cada fotografía (recortes, reflejos, cambios de color) y reempaqueta imágenes de CHV, y esas copias quedaban
> repartidas entre los tres subconjuntos. Se consideró que dos imágenes estaban relacionadas si tenían el mismo
> resumen md5, si su hash perceptual (dHash) difería en 8 bits o menos con un error cuadrático medio de
> miniaturas no mayor que 0,1, o si la similitud coseno de sus descriptores ResNet50 preentrenados en ImageNet,
> tomando el máximo entre cada imagen y su reflejo horizontal, era de al menos 0,88, umbral calibrado mediante
> inspección visual de pares por bandas de similitud. Con este criterio, 1 797 de las 2 171 imágenes de prueba
> originales (82,8 %) y 3 000 de las 4 044 de validación (74,2 %) tenían una copia, una copia aumentada o una
> fotografía de la misma escena en un subconjunto anterior.
>
> Por ello se construyó una partición nueva por grupos. Cada grupo es una componente conexa del grafo formado
> por esas relaciones (6 872 grupos; el mayor reúne 6 697 imágenes encadenadas), y todas las imágenes de un
> grupo se asignan al mismo subconjunto. Los dos grupos de más de 300 imágenes se asignaron a entrenamiento; el
> resto se repartió con un procedimiento voraz seguido de búsqueda local que aproxima un 70/15/15 % en número de
> imágenes, instancias de cada clase y proporción de cada fuente. El resultado tiene 14 660 imágenes de
> entrenamiento, 3 142 de validación y 3 142 de prueba, con una razón casco:chaleco de 4,84 : 1 en los tres
> subconjuntos y cada fuente repartida en un 70/15/15 % (Tabla 1). Al recalcular las relaciones sobre la
> partición final no queda ninguna entre subconjuntos distintos. Como comprobación independiente se usó otro
> descriptor, DINOv2 ViT-S/14: la similitud máxima de cada imagen de prueba con entrenamiento y validación
> tiene una mediana de 0,675, y 105 imágenes de prueba (3,3 %) superan 0,82, en su mayoría copias muy
> aumentadas que el primer criterio no enlazó. Su efecto se acota con el análisis de sensibilidad de la
> sección 3.6.

(Número de sección según el orden propuesto en §4: 3.6 = sensibilidad. Ajustarlo si el equipo cambia el orden.)

**Tabla 1 — cambiar la última columna** a «Entren. / valid. / prueba (partición por grupos)»:
PPE Combined 12 964 / 2 779 / 2 778 · Construction-PPE 779 / 167 / 167 · CHV 917 / 196 / 197 · Corpus
**14 660 / 3 142 / 3 142**. Pie: añadir «La partición es la de grupos descrita en el texto, no la original de
cada fuente.»

### 3.2 · §2.4 Modelos y protocolo de entrenamiento (sustituye los dos párrafos de 2.4)

> Se evaluó YOLO26n [24], la variante más ligera de YOLO26, y se comparó con YOLOv8n [31], elegido como línea
> base por su uso consolidado, y con YOLO11n [32], comparador directo de la generación inmediata anterior. Los
> tres modelos se ajustaron desde pesos preentrenados en COCO con un protocolo idéntico: 50 épocas, imágenes de
> 640 píxeles, lotes de 32 imágenes, detención temprana con paciencia de 15 épocas y aumento de datos
> predeterminado. El optimizador se dejó en modo automático; con más de 10 000 iteraciones de entrenamiento la
> librería selecciona MuSGD con una tasa de aprendizaje inicial de 0,01, y así se registró en los puntos de
> control de los tres modelos. Cada modelo se entrenó con cuatro semillas (42, 7, 123 y 2026), una ejecución
> por semilla, de modo que cada combinación de modelo y semilla comparte datos, hiperparámetros y hardware.
>
> Se usó una GPU NVIDIA Tesla T4 en Kaggle con Ultralytics 8.4.226, versión fijada para todas las ejecuciones,
> PyTorch 2.11.0, CUDA 13.0 y Python 3.13.16. El entrenamiento tomó en promedio 115,5,
> 116,0 y 138,0 minutos por semilla para YOLOv8n, YOLO11n y YOLO26n, respectivamente, y las doce ejecuciones
> completaron las 50 épocas, sin que llegara a activarse la detención temprana. Fijar la semilla no hace que el azar del entrenamiento sea equivalente
> entre arquitecturas; por eso las diferencias se estiman con varias semillas y se comparan de forma pareada,
> semilla a semilla, sobre el mismo conjunto de prueba.

Fuentes de las cifras: PyTorch, CUDA y Python → `entorno` de JSON_S, iguales en las cuatro semillas (torch
`2.11.0+cu130`, cuda `13.0`, python `3.13.16`; AGR §1 lo comprueba). Tiempos → JSON_S
`tiempos_s.entrenamiento`, **media de cuatro semillas** convertida a minutos (`tabla_por_modelo.csv` no
incluye una métrica de tiempo); desviación entre semillas 3,8 / 4,6 / 6,3 min y rango 110,8–120,0 /
110,6–121,6 / 129,3–143,9 min para YOLOv8n / YOLO11n / YOLO26n. Épocas → AGR §1, «Épocas entrenadas por
semilla»: 50 en las doce corridas. Comprobado en AGR §1: «Mismo optimizador y lr0 por modelo entre semillas»
= OK (MuSGD en los tres modelos), así que «MuSGD con 0,01» puede escribirse. Si se quiere describir MuSGD (híbrido de SGD y
Muon), citarlo con la documentación de YOLO26 [24] y comprobar la frase allí.

### 3.3 · §2.5 Métricas y protocolo de evaluación (sustituye el párrafo de 2.5)

> La métrica principal es el mAP50-95 de COCO, que promedia la precisión media sobre umbrales de solapamiento
> de 0,50 a 0,95 y penaliza tanto los errores de clasificación como la imprecisión de las cajas; se informa
> también el mAP50, habitual en los estudios incluidos. Ambas se desglosan por clase y por tamaño de objeto
> según los cortes de COCO (pequeño < 32² px², mediano < 96² px², grande ≥ 96² px², en la resolución original).
> Las predicciones se obtuvieron con confianza mínima 0,001, supresión de no máximos (NMS) con IoU 0,7 y un
> máximo de 300 cajas por imagen. YOLO26n se evaluó con su rama one-to-many seguida de NMS, el mismo
> posprocesado que los otros dos modelos; su modo de extremo a extremo sin NMS se informa solo como variante.
>
> Para el uso práctico se fijó un umbral de confianza τ en el conjunto de validación, nunca en el de prueba.
> Como no detectar un casco o un chaleco presente se consideró más costoso que una falsa alarma, τ es el valor
> que maximiza el F2 medio de las dos clases, que pondera la exhaustividad cuatro veces más que la precisión;
> también se evaluó un τ por clase y, como referencia, el umbral 0,25 que Ultralytics aplica por defecto. Una
> predicción cuenta como acierto si su IoU con una caja anotada libre de la misma clase es de al menos 0,5. Con
> τ se calculan la precisión, la exhaustividad y el F1 por clase, una matriz de confusión con la categoría
> «fondo» y el error absoluto medio del conteo por imagen, que compara el número de cajas predichas con el
> número de anotaciones y se contrasta con una línea base que predice siempre la mediana de objetos por imagen
> del entrenamiento. Los resultados se desglosan también por fuente.
>
> Cada métrica se resume con la media y la desviación estándar de las cuatro semillas. Las diferencias entre
> modelos se calculan semilla a semilla y su incertidumbre por el muestreo del conjunto de prueba se estima con
> un bootstrap pareado que remuestrea grupos completos de imágenes, no imágenes sueltas, porque la prueba
> contiene copias aumentadas y fotos de una misma escena (1 178 grupos; 1 000 remuestreos con los mismos
> índices para todos los modelos y semillas; intervalo del 95 % por percentiles). Una diferencia se considera sostenida si conserva el signo en las cuatro
> semillas, supera la desviación entre semillas y su intervalo no incluye el cero.

Nota para el equipo: la precisión y la exhaustividad que imprime Ultralytics (las de la Tabla 2 actual) se
calculan en la confianza que maximiza el F1 **sobre el propio conjunto evaluado**, lo que equivale a elegir el
umbral en prueba (NB05, celda 15). No volver a usarlas como punto de operación.

### 3.4 · Amenazas a la validez / limitaciones (sustituye el párrafo «El estudio presenta varias limitaciones…»)

> El estudio presenta varias limitaciones. En cuanto a la validez interna, la partición por grupos elimina las
> relaciones detectadas por los criterios de copia y de escena, pero no garantiza la independencia: un
> descriptor distinto (DINOv2) aún sitúa el 3,3 % de las imágenes de prueba por encima de 0,82 de similitud con
> el entrenamiento, y ese residuo se trató con un análisis de sensibilidad posterior, no con una nueva
> partición. Además, la prueba contiene grupos de imágenes casi iguales entre sí (3 142 imágenes en 1 178
> grupos), de modo que sus imágenes no son independientes; por eso el bootstrap remuestrea grupos completos.
> Aun así, fotos distintas de una misma sesión pueden caer en grupos distintos, y el intervalo puede ser algo
> estrecho. Los dos grupos más grandes (7 603 imágenes) se asignaron obligatoriamente a entrenamiento, lo
> que puede hacer que la prueba represente peor ese tipo de escenas. Cuatro semillas permiten estimar la
> variabilidad de forma gruesa (tres grados de libertad) y las comparaciones abarcan varias métricas sin
> corrección por comparaciones múltiples. En cuanto a la validez de constructo, el conteo se compara con las
> anotaciones, que hacen de conteo manual, sin un recuento independiente, y el mAP no mide directamente el
> cumplimiento, porque solo se modelan dos clases positivas y no la ausencia de equipo. En cuanto a la validez
> externa, la prueba está dominada por una fuente (2 778 de 3 142 imágenes), las tres fuentes tienen criterios de
> anotación heterogéneos, dos de ellas sin revisión por pares, el redimensionamiento cuadrado deforma las
> imágenes con otras relaciones de aspecto, solo se evaluó la escala nano y no se evaluó video ni
> generalización a una fuente no vista. Por último, la revisión usó una sola base de datos, 51 exclusiones no
> se reabrieron con el texto completo y 22 estudios (15 % de los 148 cribados) no pudieron recuperarse.

---

## 4 · Resultados: plantillas

> Orden propuesto de la sección 3: 3.1 medición de la fuga (ya medida) → 3.2 comparación con cuatro semillas
> → 3.3 por clase y tamaño → 3.4 umbral de operación y matriz → 3.5 conteo → 3.6 sensibilidad (test lejano)
> → 3.7 por fuente (opcional, si cabe).

### 4.1 · Medición de la fuga (texto con cifras reales)

> Para cuantificar el efecto de la fuga se reevaluaron los modelos entrenados con la partición original
> (semilla 42) sobre tres subconjuntos de su prueba: completa (2 171 imágenes), con copia en entrenamiento o
> validación (1 797) y estricta, sin ninguna relación detectada (374 imágenes, 837 cascos y 168 chalecos)
> (Tabla {{N_TABLA_FUGA}}). Del conjunto completo al estricto, el mAP50 de YOLO26n bajó de 0,856 a 0,821 y su
> mAP50-95 de 0,531 a 0,504, la mayor caída de los tres modelos. En el subconjunto estricto los tres modelos
> quedaron entre 0,498 y 0,504 de mAP50-95, y la ventaja de YOLO26n sobre YOLOv8n se redujo de 0,010 a 0,003.
> Estas cifras proceden de una sola ejecución y de un subconjunto pequeño, por lo que no permiten ordenar los
> modelos, pero muestran que la ventaja medida con la partición original no se sostiene sin copias.

Tabla {{N_TABLA_FUGA}}: copiar de `evaluacion_fuga/resultados_paso1.csv` las filas «completo» y «estricto»
(mAP50, mAP50-95, AP50 casco, AP50 chaleco), con pie: «Pesos de la partición original (semilla 42)
reevaluados con Ultralytics 8.4.226, conf 0,001, NMS IoU 0,7. Estricto = imágenes de prueba sin copia, copia
aumentada ni escena compartida con entrenamiento o validación.»

### 4.2 · Tabla 2 nueva (media ± sd, cuatro semillas, prueba por grupos)

Fuente: AGR §2 (sección A de la tabla) y `tabla_por_modelo.csv`; parámetros: `parametros` en JSON_S (no
dependen de la semilla; deben seguir siendo 3 138 246 / 2 605 126 / 2 534 372).

| Modelo | Papel | mAP50-95 | mAP50 | macro-F1 (τ F2) | Parámetros | Tiempo (min) |
|---|---|---:|---:|---:|---:|---:|
| YOLOv8n | Línea base | 0,486 ± 0,001 | 0,810 ± 0,002 | 0,744 ± 0,005 | 3 138 246 | 115,5 |
| YOLO11n | Comparador | 0,493 ± 0,002 | 0,815 ± 0,004 | 0,752 ± 0,004 | 2 605 126 | 116,0 |
| YOLO26n | Propuesto | 0,505 ± 0,002 | 0,830 ± 0,003 | 0,755 ± 0,003 | 2 534 372 | 138,0 |

Pie: «Media ± desviación estándar de cuatro semillas (42, 7, 123, 2026) sobre la prueba por grupos (3 142
imágenes, 7 155 cascos y 1 477 chalecos). macro-F1 con el umbral τ elegido en validación. Tiempo: media de
las cuatro semillas en una GPU Tesla T4.»

(mAP y macro-F1: AGR §2, secciones A y B. Parámetros: `parametros` de JSON_S, iguales en las cuatro semillas
y en los pesos del paper. Tiempo: JSON_S `tiempos_s.entrenamiento`, media de cuatro semillas.)

Texto:

> La Tabla 2 resume el desempeño en la prueba por grupos. El mAP50-95 medio fue de 0,486 ± 0,001 para
> YOLOv8n, 0,493 ± 0,002 para YOLO11n y 0,505 ± 0,002 para YOLO26n. La diferencia pareada de YOLO26n frente
> a YOLOv8n fue de 0,019 (desviación entre semillas 0,003; positiva en
> 4 de las 4 semillas; IC 95 % bootstrap [0,014; 0,024]) y frente a YOLO11n, de
> 0,012 (IC 95 % [0,008; 0,017]). YOLO26n fue el primero en mAP50-95 en las 4 semillas. YOLO26n tiene un
> 19 % menos de parámetros que YOLOv8n.

- Diferencias, desviación y signo → AGR §4, filas mAP50-95: YOLO26n − YOLOv8n 0,0191 (sd 0,0026, «sí (todas
  +)»); YOLO26n − YOLO11n 0,0122 (sd 0,0038, «sí (todas +)»). Son diferencias del mAP50-95 de Ultralytics.
- IC → AGR §5, tabla mAP50-95, ámbito **«combinado»** (bootstrap por **grupo** de imágenes, 1 178 grupos,
  B = 1 000): YOLO26n − YOLOv8n [0,0141; 0,0238] con diferencia COCO 0,0189; YOLO26n − YOLO11n [0,0079;
  0,0167] con diferencia COCO 0,0121. Los IC se calculan con el mAP50-95 de **pycocotools**; las diferencias
  puntuales del texto son las de Ultralytics (AGR §4). Redondeadas a tres decimales coinciden. Si el texto lo
  pide, decir en el pie: «IC 95 % por bootstrap pareado por grupos de imágenes, calculado con pycocotools».
- Victorias → AGR §3: YOLO26n 4/4 en mAP50-95 y 4/4 en AP50-95 del chaleco; YOLOv8n y YOLO11n, 0/4.

### 4.3 · Por clase y por tamaño (sustituye la Tabla 3)

Fuente: AGR §2, secciones A y E (pycocotools, AP50-95 y AP50 por clase y `small/medium/large`); instancias por
tamaño: `datos.por_split.test.instancias` en JSON_S.

| Modelo | AP50 casco | AP50-95 casco | AP50 chaleco | AP50-95 chaleco | AP50-95 casco peq. / med. / gr. | AP50-95 chaleco peq. / med. / gr. |
|---|---:|---:|---:|---:|---|---|
| YOLOv8n | 0,883 | 0,513 | 0,738 | 0,459 | 0,340 / 0,533 / 0,628 | 0,115 / 0,355 / 0,518 |
| YOLO11n | 0,888 | 0,519 | 0,742 | 0,466 | 0,346 / 0,537 / 0,640 | 0,083 / 0,357 / 0,530 |
| YOLO26n | 0,894 | 0,522 | 0,766 | 0,488 | 0,347 / 0,542 / 0,643 | 0,125 / 0,382 / 0,550 |

Pie: «Media de cuatro semillas. AP por clase con Ultralytics (conf 0,001); AP por tamaño con pycocotools
(pequeño < 32² px², mediano < 96² px², grande ≥ 96² px²). Instancias de prueba: casco 1 590 / 4 132 / 1 433,
chaleco 23 / 479 / 975 (pequeño / mediano / grande).» La celda del chaleco pequeño se apoya en solo 23
instancias y varía mucho entre semillas (sd 0,024 / 0,033 / 0,036; AGR §2 E): no sirve para ordenar modelos.

> El chaleco obtuvo 0,488 de AP50-95 con YOLO26n frente a 0,522 del casco. La diferencia
> entre mAP50 y mAP50-95 fue mayor en el casco (0,894 − 0,522 = 0,372, frente a 0,766 − 0,488 = 0,278 en el
> chaleco), lo que indica que el error dominante en esa
> clase es de localización y no de detección. Por tamaño, los cascos pequeños (1 590 instancias)
> obtuvieron 0,347 frente a 0,643 en los grandes. La diferencia YOLO26n − YOLOv8n
> en AP50-95 del chaleco fue de 0,029 (IC 95 % [0,020; 0,036]), frente a 0,009 en el casco: la mejora de
> YOLO26n se concentra en el chaleco.

Fuentes: AP por clase → AGR §2 A; por tamaño → AGR §2 E; instancias por tamaño →
`datos.por_split.test.instancias` de JSON_S (iguales en las cuatro semillas). Diferencias → AGR §4
(«YOLO26n − YOLOv8n»: AP50-95 del chaleco 0,0289, AP50-95 del casco 0,0094, ambas con signo constante).
IC del chaleco → AGR §5, tabla «AP50-95 del chaleco», ámbito «combinado» ([0,0202; 0,0364], diferencia COCO
0,0286). Ninguna celda de tamaño quedó vacía.

### 4.4 · Umbral de operación y matriz de confusión (sustituye Figura 2 y su texto)

Fuente: AGR §2, secciones B y C; figura `agregado/figuras/fig2_antes_despues_umbral.png`; matriz y curva PR:
`umbral_y_confusion_<modelo>_*.png` de la semilla que se elija (decir cuál).

> El umbral elegido en validación fue τ = 0,136 para YOLO26n (0,163 y 0,159 para
> YOLOv8n y YOLO11n; medias de cuatro semillas). Frente al umbral por defecto de 0,25, el macro-F1 en prueba
> pasó de 0,783 a 0,755 (τ maximiza el F2, no el F1), y la exhaustividad del chaleco de 0,756 a 0,821, con una
> precisión que pasó de 0,667 a 0,584. Con un umbral por clase (casco 0,174, chaleco
> 0,119) el macro-F1 fue 0,757. En la matriz de confusión al umbral τ (Figura 2),
> 260 de los 1 477 chalecos quedaron sin detectar (media de cuatro semillas; entre 242 y 273) y entre 3 y 8
> (media 4,8) se confundieron con casco.

Fuentes: τ, macro-F1, exhaustividad y precisión → AGR §2 B y C (medias; τ F2 de YOLO26n entre 0,130 y 0,145
según la semilla). Matriz → `matriz_confusion_test` de YOLO26n en cada JSON_S (fila «chaleco»: columna
«fondo» = no detectados, columna «casco» = confundidos), con el τ de cada semilla (0,130 / 0,130 / 0,145 /
0,140 para 42 / 7 / 123 / 2026); no detectados 273 / 263 / 262 / 242 (media 260, sd 13); confundidos con
casco 8 / 4 / 3 / 4. Si la Figura 2 muestra una sola semilla, citar las cifras de esa semilla.

Variante end-to-end (se informa): «Sin NMS (rama one-to-one), YOLO26n obtuvo 0,498 ± 0,002 de
mAP50-95 (media de cuatro semillas), frente a 0,505 ± 0,002 con NMS» → `test_variante_nms_false.mAP50-95`
de cada JSON_S: 0,495 / 0,497 / 0,498 / 0,500; por debajo de la evaluación con NMS en las cuatro semillas
(diferencia media −0,007). mAP50 sin NMS: 0,821 ± 0,004.

### 4.5 · Conteo por imagen

Fuente: AGR §2, sección D, y `figuras/fig3_mae_conteo.png`.

> Con el umbral τ, el error absoluto medio del conteo por imagen de YOLO26n fue de 0,674 cascos y
> 0,321 chalecos, con un sesgo de +0,541 y +0,191 (positivo = sobreconteo), frente a
> 1,557 y 0,470 de la línea base que predice la mediana del entrenamiento. En el error de conteo los tres
> modelos no se distinguen de forma estable: ninguna diferencia de MAE entre pares mantiene el signo en las
> cuatro semillas.

(AGR §2 D, fila «τ F2 global», medias de cuatro semillas; la línea base es igual para los tres modelos. La
última frase sale de AGR §4 y §6, «Lo que no se sostiene»: MAE de casco y de chaleco con signo variable en
los tres pares.)

### 4.6 · Sensibilidad a la similitud con entrenamiento

Fuente: SENS («Tamaño de cada subconjunto», tablas por métrica, «IC 95 % bootstrap … test lejano», «Lectura»).
Tamaño ya conocido: test lejano = 2 554 imágenes, 5 874 cascos, 1 207 chalecos.

> Para acotar el efecto de las imágenes de prueba que aún se parecen a alguna de entrenamiento, se repitió la
> evaluación sobre el subconjunto «lejano» (similitud DINOv2 < 0,75 con entrenamiento y validación; 2 554
> imágenes). El mAP50-95 medio fue de 0,477, 0,485 y 0,497 para YOLOv8n, YOLO11n y YOLO26n,
> frente a 0,486, 0,493 y 0,505 en la prueba completa; el orden de los modelos
> se mantiene (YOLO26n > YOLO11n > YOLOv8n). La diferencia YOLO26n − YOLOv8n en el subconjunto lejano fue de
> 0,020 (IC 95 % [0,015; 0,026]), y frente a YOLO11n, de 0,012 (IC 95 % [0,007; 0,017]).

(SENS, tabla «mAP50-95», filas `completo` y `lejano (<0.75)`, medias de cuatro semillas; sd 0,001 / 0,002 /
0,003 en el lejano. IC → SENS, «IC 95 % bootstrap de la diferencia en el test lejano» (1 054 grupos):
YOLO26n − YOLOv8n +0,0202 [+0,0149; +0,0262]; YOLO26n − YOLO11n +0,0122 [+0,0073; +0,0173]. Los tres
modelos bajan unas 0,008–0,009 en el lejano y la ventaja de YOLO26n no se reduce.)

### 4.7 · Por fuente (opcional)

AGR §2, sección F: AP50-95 global y macro-F1 (τ) por `roboflow` / `construction-ppe` / `chv`. Útil para la
Discusión (validez externa). Cuidado: la prueba de CHV tiene 197 imágenes y la de Construction-PPE 167.

---

## 5 · Discusión, resumen y conclusiones: plantillas

### 5.1 · Resumen (sustituye las frases de resultados)

> Se unificaron 20 944 imágenes de tres datasets públicos en dos clases (casco y chaleco) y se comprobó que
> la partición distribuida mezclaba copias aumentadas y escenas repetidas entre entrenamiento y prueba (82,8 %
> de las imágenes de prueba); se construyó una partición por grupos sin relaciones entre subconjuntos. Se
> comparó YOLO26n con YOLOv8n (línea base) y YOLO11n con cuatro semillas por modelo. En la prueba (3 142
> imágenes), YOLO26n obtuvo un mAP50-95 de 0,505 ± 0,002, frente a 0,486 ± 0,001 de YOLOv8n
> (diferencia de 0,019, IC 95 % [0,014; 0,024]), con 19 % menos parámetros.

Frase del IC: se usa la forma «diferencia de …, IC 95 % …» porque el IC excluye 0 (AGR §5, mAP50-95,
YOLO26n − YOLOv8n, ámbito «combinado»). Mantener 150–200 palabras.

### 5.2 · Discusión (rama elegida según AGR §6, «Lo que se sostiene»)

**Rama A (elegida) — la ventaja de YOLO26n se sostiene.** Motivo: en mAP50-95, YOLO26n − YOLOv8n tiene signo
positivo en las 4 semillas, media 0,019 > sd 0,003 e IC 95 % [0,014; 0,024] sin el 0 (AGR §4–§6); lo mismo
frente a YOLO11n (0,012 ± 0,004, IC [0,008; 0,017]). La rama B («no se sostiene») se retiró.

> Con cuatro semillas y una prueba sin fuga, YOLO26n mantiene una ventaja de 0,019 en
> mAP50-95 sobre la línea base (IC 95 % [0,014; 0,024]) con menos parámetros, y de 0,012 sobre YOLO11n
> (IC 95 % [0,008; 0,017]); fue el primero en las cuatro semillas. Esta diferencia no es menor que la medida
> con la partición original (0,0107), pero las dos no son comparables directamente: aquella procedía de una
> sola ejecución con otro entrenamiento y otra prueba, y en su subconjunto estricto se reducía a 0,003. La
> mejora se concentra en el chaleco: 0,029 de AP50-95 sobre YOLOv8n (IC 95 % [0,020; 0,036]) y 0,021 sobre
> YOLO11n (IC 95 % [0,013; 0,029]), frente a 0,009 y 0,003 en el casco. En cambio, en el error de conteo por
> imagen los tres modelos no se distinguen de forma estable, y en el subconjunto de prueba más alejado del
> entrenamiento el orden se mantiene.

Nota: la plantilla original de la rama A decía que la ventaja «es menor que la medida con la partición
original (0,0107)»; con estos resultados es al revés (0,019 > 0,0107), así que esa frase se reescribió.
Cifras por clase → AGR §4 (AP50-95 del chaleco 0,0289 y 0,0215; del casco 0,0094 y 0,0030) y §5 (IC del
chaleco, ámbito «combinado»).

Párrafos fijos:

> **Sobre el umbral.** El umbral por defecto de 0,25 no es neutro: con τ elegido en validación por F2, la
> exhaustividad del chaleco de YOLO26n pasó de 0,756 a 0,821 a costa de la precisión
> (0,667 → 0,584). Elegir el umbral según el coste del error es una decisión de uso, y debe
> fijarse con datos de validación.
>
> **Sobre la fuga.** Las particiones públicas de conjuntos reempaquetados no garantizan la separación entre
> entrenamiento y prueba. En este corpus, más de cuatro de cada cinco imágenes de prueba originales tenían una
> copia o una escena compartida en entrenamiento o validación, y la ventaja aparente del modelo propuesto se
> reducía al quitarlas. Recomendamos auditar la partición por contenido antes de comparar arquitecturas cuyas
> diferencias son del orden de una centésima de mAP.

Retirar de la Discusión actual: «sugiere una mayor eficiencia estructural y no una mayor capacidad bruta»
(sin ablación no se sostiene), «YOLO26n tiene la precisión más baja (0,7505…) y la mayor exhaustividad
(0,8526…)», «brecha … 0,1318», «21 de 1 057 instancias», «YOLO11n supera a la línea base por solo 0,0008» y
«ventaja … sobre su predecesor inmediato es de 0,0099».

### 5.3 · Conclusión (sustituye el último párrafo)

> En una partición sin relaciones entre entrenamiento y prueba y con cuatro semillas por modelo,
> YOLO26n supera a YOLOv8n en 0,019 de mAP50-95 (IC 95 % [0,014; 0,024]) y a YOLO11n en 0,012
> (IC 95 % [0,008; 0,017]) con un 19 % menos de parámetros que la línea base, y la mejora se concentra en el
> chaleco. La brecha entre casco y chaleco (0,034 de AP50-95 con YOLO26n: 0,522 frente a 0,488)
> sigue siendo el principal obstáculo. Como trabajo futuro se propone evaluar la generalización reservando una
> fuente completa para la prueba, medir el conteo con seguimiento de identidades en video e incorporar
> etiquetas de ausencia de EPP para auditar el cumplimiento.

Conclusión principal: se usó la rama A (ver §5.2). Brecha casco − chaleco = 0,5222 − 0,4879 de AP50-95
(AGR §2 A, YOLO26n); en AP50 la brecha es mayor (0,894 − 0,766 = 0,128).

---

## 6 · Cifras a retirar

### 6.1 · Del paper (`Grupo_02_Paper.docx`)

| Dónde | Cifra o frase a retirar | Sustituir por |
|---|---|---|
| Resumen | «2171 imágenes de prueba», «0,5322», «0,8592», «2,1 %», «0,8526», «+0,0272», «+0,0081», «única ejecución» | §5.1 |
| §2.2 | «Se conservaron las particiones … para reducir el riesgo de que fotogramas próximos …» | §3.1 |
| Tabla 1 | 12795/3800/1926 · 886/113/114 · 1048/131/131 · 14729/4044/2171 | 12 964/2 779/2 778 · 779/167/167 · 917/196/197 · 14 660/3 142/3 142 |
| §2.4 | «semilla 42 y AdamW con una tasa de aprendizaje inicial de 0,001667» | MuSGD, lr0 0,01, cuatro semillas |
| §2.4 | «Ultralytics 8.4.175» (para las corridas nuevas) | 8.4.226 |
| §2.4 | «120,4 … 121,9 … 132,9 minutos»; «no llegó a activarse» | 115,5 / 116,0 / 138,0 min (media de cuatro semillas); 50 épocas en las doce corridas, la detención temprana tampoco se activó (§3.2) |
| §2.5 | «conjunto de prueba de 2171 imágenes no utilizadas para entrenar» | 3 142 imágenes de la partición por grupos |
| §3 texto | 0,5322 · 0,5223 · 0,5215 · 0,8592 · 0,8473 · 0,8415 · 0,0107 · 0,0177 · 2,1 % · 132,9 frente a 120,4 · 0,9251 · 0,7933 · +0,0081 · +0,0272 | §4.2–4.3 |
| Tabla 2 | Toda la tabla (mAP, P 0,7586/0,7647/0,7505, R 0,8253/0,8316/0,8526, tiempos) | §4.2. Los parámetros (3 138 246 / 2 605 126 / 2 534 372) se conservan |
| Tabla 3 | 0,9170 · 0,7661 · 0,1509 · 0,9181 · 0,7765 · 0,1416 · 0,9251 · 0,7933 · 0,1318 · +0,0011 · +0,0104 · +0,0081 · +0,0272 | §4.3 |
| Figura 2 | Matrices de Ultralytics a conf 0,001 y su pie | §4.4 |
| §4 Discusión | 0,0107 · 0,0177 · 19 % «eficiencia estructural» · 0,7505/0,7586/0,7647 · 0,8526/0,8253/0,8316 · 0,0008 · 0,0099 · 0,1318 · «21 de 1 057» | §5.2 |
| §4 Limitaciones | «una única ejecución por modelo» | §3.4 |
| §4 Conclusión | «supera a YOLOv8n y a YOLO11n … y logra la mayor exhaustividad»; «repetir el entrenamiento con varias semillas» | §5.3 |

Se conservan (no dependen de la partición): 20 944 imágenes, 47 700 cascos, 9 850 chalecos, 4,84 : 1, Tabla 1
salvo la última columna, Pictor-v3 39,2 : 1, parámetros de los tres modelos («19 % menos»), todo el PRISMA.

### 6.2 · De la presentación (`Presentacion_Paper_EPP_YOLO26.pptx`)

| Diap. | Retirar | Motivo |
|---|---|---|
| 4 | «Entrenamiento 14 729 · validación 4 044 · prueba 2 171, con las particiones originales de cada fuente.» | Fuga; partición nueva 14 660 / 3 142 / 3 142 |
| 6 | «Las particiones originales de cada fuente no se vuelven a repartir.» | Ahora se reparten por grupos |
| 7 | «42 semilla», «AdamW lr 0,001667», «Ultralytics 8.4.175 · PyTorch 2.11.0 · CUDA 12.8 · Python 3.13.15»; nota «La detención temprana no se activó en ninguno» | MuSGD lr0 0,01; 4 semillas; 8.4.226; épocas por confirmar |
| 8 | «seed=42» en el código; «Con optimizer='auto', Ultralytics eligió AdamW con tasa de aprendizaje 0,001667.» | MuSGD |
| 9 | «Todas las cifras se miden en prueba (2 171 imágenes, 6 146 instancias)» | 3 142 imágenes, 7 155 + 1 477 instancias |
| 10 | Tabla completa (0,5215/0,8415/0,7586/0,8253/120,4 · 0,5223/0,8473/0,7647/0,8316/121,9 · 0,5322/0,8592/0,7505/0,8526/132,9); «YOLO26n gana en mAP50-95, mAP50 y exhaustividad»; «2 171 imágenes, 6 146 instancias (5 089 cascos, 1 057 chalecos). Una sola corrida»; notas «+0,0008», «+0,0099» | Fuga + una corrida |
| 11 | «0,98», «0,92 (975 de 1 057)», «21 de 1 057 chalecos (2 %)»; título «Matriz … en prueba» con conf 0,001 | Test con fuga; matriz a conf 0,001 |
| 12 | «Una sola corrida por modelo · Con una semilla (42) no hay intervalos de confianza» | Ya hay 4 semillas; añadir la fuga como hallazgo |
| 13 | «mejor mAP50-95 (0,5322) y mAP50 (0,8592)», «+0,0272», «+0,0081», «reduce la brecha», «≈2 %», «Repetir con varias semillas» | Fuga; ya hecho |
| 13 | «DEMO: http://213.136.69.236:8090/» | La demo sirve los pesos de la semilla 42 entrenados con la partición con fuga y τ = 0,25 (`despliegue/app.py`, `UMBRAL` por defecto 0.25). Actualizar los pesos y el τ, o declararlo |

### 6.3 · Otros documentos del repositorio con las mismas cifras (no se han tocado)

- `experimento/RESULTADOS.md`: «auto → AdamW (lr 0,001667)», tabla y lectura del test con fuga.
- `experimento/DATASET.md`: «conserva las particiones originales … para no mezclar imágenes que los autores
  separaron a propósito»; tabla 14 729 / 4 044 / 2 171.
- `doc-borrador/REFERENCIA_PARRAFOS.md` (§2.4 «resolvió en AdamW con … 0,001667») y
  `doc-borrador/CHECKLIST_PAPER.md` (Tabla 2 y 3, entorno 8.4.175).
- `experimento/05_entrenamiento_semillas.ipynb`, celda 0: «Particiones limpias. Se detectó fuga: ~15 % de test
  y ~13 % de val» describe el método burdo (333 y 530 imágenes); las listas que se usan ahora son las de grupos.

---

## 7 · Respuestas preparadas para el docente

> Láminas del 2 de diciembre en `recomendaciones del docente/` («Cuatro preguntas antes de presentar un
> detector»). Responder con el número, luego el porqué. Marcadores iguales a los de §4.

### P1 · ¿Qué umbral y por qué?

> No usamos el 0,25 por defecto. El umbral se eligió **en validación**, nunca en prueba, recorriendo τ de
> 0,005 a 0,995 y quedándonos con el que maximiza el **F2 medio de las dos clases**. Usamos F2 porque en obra
> un casco o chaleco no detectado cuesta más que una falsa alarma: F2 pesa la exhaustividad cuatro veces más
> que la precisión, y el promedio por clase hace que el chaleco, minoritario, pese lo mismo que el casco. Para
> YOLO26n, τ = 0,136 de media en las cuatro semillas (entre 0,130 y 0,145); con un umbral por clase, casco
> 0,174 y chaleco 0,119. Pasar de
> 0,25 a τ cambia la exhaustividad del chaleco de 0,756 a 0,821 y la precisión de
> 0,667 a 0,584 (curva precisión-exhaustividad en validación con el punto τ marcado:
> `umbral_y_confusion_yolo26n_*.png`). **Umbral de NMS**: IoU 0,7, el de validación de Ultralytics, igual
> para los tres modelos; YOLO26n se evaluó con su rama one-to-many más NMS, y su modo sin NMS se informa
> aparte (0,498 ± 0,002 de mAP50-95 sin NMS frente a 0,505 ± 0,002 con NMS, media de cuatro semillas).

Si pregunta «¿y la demo?»: hoy usa τ = 0,25 y los pesos antiguos; hay que cambiarla a los pesos nuevos con
el τ de esa misma semilla (0,130 / 0,130 / 0,145 / 0,140 para 42 / 7 / 123 / 2026; media 0,136) o decirlo.

### P2 · ¿Qué mAP reportas?

> La principal es **mAP50-95** (COCO), y damos también mAP50. YOLO26n: 0,505 ± 0,002 de mAP50-95 y
> 0,830 ± 0,003 de mAP50 (media ± sd de cuatro semillas). Por clase: casco 0,894 / 0,522,
> chaleco 0,766 / 0,488 (AP50 / AP50-95). Por tamaño, en casco: pequeño
> 0,347, mediano 0,542, grande 0,643. La distancia entre mAP50 y
> mAP50-95 dice que el modelo encuentra el objeto pero ajusta peor la caja, sobre todo en el casco
> (0,372 frente a 0,278 en el chaleco) y en objetos pequeños (casco pequeño: 0,797 de AP50 frente a 0,347 de
> AP50-95).

### P3 · ¿Contra qué cuentas?

> Contra las **anotaciones**, que hacen de conteo manual: para cada foto de prueba comparamos cuántas cajas
> predice el modelo con τ y cuántas hay anotadas, por clase. La métrica es el error absoluto medio por foto:
> 0,674 cascos y 0,321 chalecos con YOLO26n, con sesgo +0,541 / +0,191 (sobrecuenta). La línea
> base es predecir siempre la mediana de objetos por foto del entrenamiento: 1,557 y 0,470. En conteo los
> tres modelos no se distinguen de forma estable entre semillas.

Honestidad: no hicimos un recuento manual independiente de las anotaciones; si hay tiempo, contar a mano unas
50 fotos de prueba y comparar.

### P4 · En video, ¿sigues antes de contar?

> No evaluamos video: el corpus son imágenes fijas y el conteo es por foto. Para video no sumaríamos cuadros,
> porque eso multiplica el conteo; usaríamos seguimiento con identidad (por ejemplo ByteTrack o BoT-SORT, que
> Ultralytics integra) y contaríamos identidades únicas que cruzan una línea o están en una zona. Lo dejamos
> como trabajo futuro y no presentamos números.

### P5 · ¿Cómo partiste los datos? (partición sin fuga)

> Las particiones originales tenían fuga: con train intacto, el **82,8 % del test** (1 797 de 2 171) y el
> **74,2 % de val** (3 000 de 4 044) tenían copia exacta, copia aumentada o foto de la misma escena en un
> subconjunto anterior. Sin esas imágenes, los modelos del paper bajan: YOLO26n pierde 0,034 de mAP50, y en
> las 374 imágenes limpias los tres quedan a menos de 0,007 de mAP50-95. Rehicimos la partición **por
> grupos**: unimos en un mismo grupo todo lo que es copia (md5, hash perceptual) o casi copia (coseno ≥ 0,88 en
> ResNet50, con volteo), y repartimos grupos enteros 70/15/15, equilibrando clase y fuente. Resultado:
> 14 660 / 3 142 / 3 142 imágenes, razón 4,84 : 1 en los tres, **0 relaciones entre subconjuntos**. Lo
> comprobamos con otro modelo, DINOv2: el 3,3 % del test sigue por encima de 0,82 de similitud; por eso
> repetimos la evaluación en el test «lejano» (< 0,75, 2 554 imágenes) y el orden se mantiene: YOLO26n >
> YOLO11n > YOLOv8n, con YOLO26n − YOLOv8n = 0,020 (IC 95 % [0,015; 0,026]).

Preguntas de seguimiento probables:
- *¿Por qué 0,88?* Calibrado mirando mosaicos de pares por banda: por encima de 0,88 dominan las copias, por
  debajo las fotos distintas (DEDUP, «Calibración visual»).
- *¿Por qué los grupos gigantes van a train?* Un grupo de 6 697 imágenes no cabe en un 15 %; mandarlo a test
  o val rompería las proporciones. Es una limitación declarada.
- *¿Las imágenes de test son independientes?* No del todo: las 3 142 están en 1 178 grupos. Por eso el
  bootstrap remuestrea grupos completos, no imágenes; fotos de una misma sesión que quedaron en grupos
  distintos se tratan con el test «lejano».

---

## 8 · Discrepancias encontradas entre archivos

1. **Optimizador**: PAPER §2.4, `RESULTADOS.md`, `REFERENCIA_PARRAFOS.md` y PPT diap. 7–8 dicen AdamW con lr
   0,001667; los tres `*_best.pt` dicen MuSGD con lr0 0,01. `CHECKLIST_PAPER.md` solo dice `optimizer auto`.
2. **Versión de Ultralytics**: el paper (8.4.175) es correcto para la corrida original; el protocolo nuevo y
   la reevaluación de la fuga usan 8.4.226. Por eso «completo» en FUGA (0,8555 / 0,5314 para YOLO26n) no
   coincide con el paper (0,8592 / 0,5322). La caída de 3,4 puntos de mAP50 se mide con FUGA; con las cifras
   del paper serían 3,8.
3. **«Residuo ~3 %»**: no hay en el repositorio un informe de la verificación con DINOv2 que fije el corte.
   En DINO, el 3,3 % corresponde a ≥ 0,82; con ≥ 0,80 es 5,9 % y con ≥ 0,85, 1,3 %. El corte «lejano» de
   `08` es 0,75 (18,7 % del test queda fuera). Los «0 duplicados md5 entre splits» constan en la
   autoverificación de `04b` (GRUPOS), no en un informe de DINOv2. El script de embeddings DINOv2 está fuera
   del repositorio (`~/.cache/epp_vc/verificador/`). Conviene guardar en el repo un informe de esa verificación
   con el corte elegido.
4. **Notebook 05, celda 0**: sigue describiendo la fuga como «~15 % de test y ~13 % de val» (método burdo:
   333 y 530 imágenes); la medición estricta es 82,8 % y 74,2 %, y las listas en uso son las de grupos.
5. **Nombre del dataset de Kaggle**: los kernels leen `agajarnold/epp-particiones-limpias`, pero la copia
   preparada para subir (`~/.cache/epp_vc/subida_particiones/`) contiene la **partición por grupos** (mismo
   sha1 que `particiones_grupos/*.txt`: 14 660 / 3 142 / 3 142), no `particiones_limpias/`. Hay que confirmar
   que la versión publicada en Kaggle es esa antes de lanzar las semillas (`06` comprueba el sha1 de
   `test.txt`).
6. **Independencia del test**: las 3 142 imágenes de prueba están en 1 178 grupos (2 923 en grupos de más de
   una imagen). **Resuelto:** `06` y `08` remuestrean grupos de `grupos.csv`
   (opción `--remuestreo grupos`, la predeterminada); el informe agregado lo declara en su §5.
7. **Recall de YOLO26n en el test estricto**: en FUGA, YOLO26n tiene la exhaustividad más baja (0,7312 frente
   a 0,7624 y 0,7473), lo contrario de lo que dice el paper («la mayor exhaustividad»). Son P y R de
   Ultralytics, tomados en el F1 máximo del propio conjunto, así que no son un punto de operación; refuerza
   que hay que retirar esa afirmación.
8. **Demo desplegada**: sirve `yolo26n_best.pt` de la partición con fuga con τ = 0,25 (`despliegue/app.py`).

---

## 9 · Marcadores que quedaron sin rellenar

**Resuelto en la copia v2:** `N_TABLA_FUGA` = Tabla 2.

| Marcador | Dónde | Motivo |
|---|---|---|
| `N_TABLA_FUGA` (2 apariciones) | §4.1, texto y título de la tabla de la fuga | No es una cifra de los informes, sino el número que tendrá la tabla en el paper. Depende de la numeración final que decida el equipo: la §4.2 llama «Tabla 2» a la comparación con cuatro semillas, pero la subsección de la fuga (3.1) va antes que ella, así que habría que renumerar. |

Los demás marcadores se rellenaron con AGR, SENS y JSON_S. Los que no están agregados en AGR (tiempos de
entrenamiento, variante sin NMS, matriz de confusión con τ) son medias de las cuatro semillas calculadas desde
JSON_S, y el texto lo indica.
