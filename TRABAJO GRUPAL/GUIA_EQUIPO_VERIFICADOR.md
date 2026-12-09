# Guía del equipo · verificador de cabezas descubiertas

Esta guía explica qué se añadió al proyecto después de la v3 del paper, por qué, y cómo defenderlo en la
exposición. **No lleva cifras escritas a mano**: todas están en el paper v4 (Tablas 5, 6 y 7, Figuras 4 y 5)
y en `experimento/resultados_verificador/INFORME_VERIFICADOR.md`. Si alguien cita un número, que lo copie
de ahí.

## 1. El problema en una frase

En la demo, el detector YOLO26n marcaba como **casco** a personas **calvas, con gorra o con sombrero**,
sobre todo de cerca. Es un error grave: da una falsa impresión de que la persona cumple.

## 2. Por qué pasaba

- El corpus no tiene ejemplos de «cabeza sin casco» bien anotados. Al unificar a dos clases (casco y
  chaleco) se descartaron las etiquetas de ausencia de EPP, que además eran dispares entre fuentes.
- El dataset de Roboflow (PPE Combined Model v8) es una **unión de subconjuntos de una sola tarea**: en cada
  foto se anotó el casco **o** el chaleco, nunca los dos. En la prueba, el 88,4 % de las imágenes tiene una
  sola clase anotada (`experimento/verificador_cabeza/anotacion_parcial.json`). Consecuencia: un chaleco
  presente pero no anotado cuenta como falso positivo, y la precisión del paper está **subestimada**. Esto
  ahora se declara en las limitaciones.
- Las fotos del corpus son sobre todo de lejos; en la demo las cabezas aparecen grandes.

## 3. La solución: una segunda etapa

```
foto ──► YOLO26n (el del paper, SIN reentrenar) ──► caja «casco» ──► recorte de la cabeza
                                                                  ──► clasificador yolo26n-cls
                                                                       casco | sin_casco
                                                     si p(sin_casco) ≥ θ  →  se descarta la caja
```

- **El detector no cambia.** Todas las cifras de la comparación YOLOv8n / YOLO11n / YOLO26n del paper
  siguen iguales. El código lo comprueba con un `assert`: sin verificador reproduce exactamente los TP, FP y
  FN, el conteo y el AP por tamaño publicados.
- El clasificador se entrena con recortes del propio detector: cascos del corpus y cabezas sin casco de
  **SH17** (ref. [12] del paper), que anota cabeza y casco en todas sus fotos.
- Un verificador por cada semilla del detector (42, 7, 123, 2026), como todo lo demás: media ± sd.

## 4. Las preguntas del docente y dónde está la respuesta

Láminas del 2 de diciembre (`recomendaciones del docente/`). Todas se responden con cifras del código.

| Lámina | Pregunta | Respuesta | Dónde |
|---|---|---|---|
| Detector | ¿Qué umbral y por qué? | τ del detector: F2 en validación (ya en el paper). θ del verificador: el menor que pierde como mucho el 1 % de los cascos reales de **validación**, fijado antes de ver resultados. NMS con IoU 0,7 | Paper 2.5 y 2.6, Figura 4 |
| Detector | ¿Qué mAP? | AP50-95 por clase y tamaño, sin y con verificador | Tabla 6 e INFORME (sección AP) |
| Detector | ¿Contra qué cuentas? | MAE del conteo de cascos por foto, sin, con y con «subir τ» | Tabla 6 |
| Detector | ¿En video? | No se evaluó video; queda como trabajo futuro (seguimiento con ID) | Paper, conclusiones |
| Accuracy | ¿Cuántas fotos por clase? | Recortes casco / sin_casco por split, fuente y tipo, y la razón | Paper 2.6, INFORME «Datos» |
| Accuracy | ¿Cuánto saca la clase mayoritaria? | La mayoritaria del **entrenamiento** es «casco» (3 : 1): «decir siempre casco» = el detector solo. En validación (casi todo cascos) su exactitud parece alta; en SH17, donde predominan las cabezas, es baja. Su macro-F1 es bajo en ambos: por eso la exactitud sola engaña | Tabla 5, 3.7 y Discusión |
| Accuracy | ¿Macro-F1 y matriz? | Macro-F1, precisión y exhaustividad por clase; la matriz 2×2 sumada de las 4 semillas está en el texto de 3.7 | Tabla 5, 3.7, INFORME |
| Accuracy | ¿Qué error cuesta más? | El más grave es aceptar una cabeza descubierta (falsa sensación de cumplimiento). Pero descartar un casco real es una falsa alarma, y un sistema que alarma sin motivo se ignora. Por eso se acota la pérdida de cascos (≤ 1 % en validación) y dentro de ese límite se descarta el máximo de cabezas. Antes/después en la Tabla 6 | Paper 2.6, Tablas 5 y 6 |
| Segmentación | ¿Cómo partiste los datos? | SH17 **por grupos** (fotos de la misma sesión de Pexels juntas); la prueba son grupos que ningún modelo vio | Paper 2.6, `08_grupos_sh17.py` |
| Segmentación | ¿Contra qué línea base? | Tres: clase mayoritaria, subir τ al mismo coste y una **técnica clásica** (HOG + regresión logística) | Tabla 5, Figura 4 |
| Segmentación | ¿Preentrenado y pesos? | yolo26n-cls preentrenado en ImageNet; desbalance tratado con submuestreo 3:1 en train y umbral en validación | Paper 2.6 |
| Segmentación | Peores casos | Mosaico de cascos descartados y cabezas aceptadas | Figura 5 |
| (Demo) | ¿Funciona con calvos, gorras y sombreros? | Conjunto de desafío propio, que no se usó para entrenar ni para elegir umbrales, con el verificador sin reentrenar | Paper 2.7 y 3.8, Tabla 7 |

## 5. Preguntas difíciles que puede hacer el docente

- **«¿Cambiaron los resultados del paper?»** No. El detector no se reentrenó; el código verifica con
  `assert` que, sin verificador, salen exactamente las cifras publicadas.
- **«¿No es lo mismo que subir el umbral?»** No. Es la línea base «subir τ», ajustada al mismo coste en
  validación, y casi no reduce las cabezas tomadas por casco; el verificador sí (Tabla 6, Figura 4). La
  confianza del detector no separa una cabeza de un casco: hace falta mirar el recorte.
- **«¿Por qué SH17 y no fotos de obra?»** Porque es el único dataset público citado que anota la cabeza
  descubierta en todas las fotos. Es de industria, no de obra: por eso se armó además el conjunto de
  desafío (sección 2.7 y 3.8 del paper, Tabla 7), con calvos, gorras y sombreros, y el resultado se repitió.
- **«¿Hay fuga entre train y prueba en SH17?»** No: se partió por grupos con el mismo criterio que el
  corpus (copias, casi copias y escenas parecidas), y hay un `assert` de que ningún grupo cae a los dos
  lados. El grupo encadenado de 1 160 fotos se mandó a train por una regla fijada antes de ver resultados.
- **«¿Por qué el verificador pierde algunos cascos?»** Es el coste elegido: como mucho 1 % en validación.
  En el corpus pierde lo previsto (Tabla 6). **En SH17 pierde bastante más** (fila «SH17 · exhaustividad
  del casco» de la Tabla 6, y la Discusión): θ se calibró con cascos casi todos del corpus, y los de SH17
  son de otra fuente. Hay que decirlo así: en una obra real, θ debe calibrarse con fotos de esa obra. Son
  solo 120 cascos anotados en la prueba de SH17, por eso el intervalo es ancho.
- **«¿Por qué hay cascos entre las "cabezas aceptadas" de la Figura 5?»** Porque SH17 no anotó esos cascos:
  la cabeza queda como «descubierta» aunque lleve casco. Es ruido de anotación (está en las limitaciones), y
  hace que la tasa de cabezas tomadas por casco medida en SH17 sea una cota superior.
- **«¿Por qué la exactitud de la clase mayoritaria es tan baja en SH17?»** Porque entre los candidatos de
  SH17 hay más cabezas que cascos: «decir siempre casco» acierta poco. En validación pasa lo contrario. Por
  eso se reporta el macro-F1, que no depende de la proporción.
- **«¿El conjunto de desafío no está sesgado si las cajas las propuso su propio detector?»** Se declara en
  las limitaciones. Tres defensas: (1) se corrigió casi dos tercios de las cajas propuestas (borradas o
  movidas), así que la revisión no se limitó a aceptar; (2) la muestra de 30 fotos para la revisión humana se
  sorteó **antes** de aplicar las correcciones, y coincidió en 118 de 119 cajas; (3) el sesgo iría **en contra**
  del verificador: si una cabeza que el detector tomó por casco quedara mal anotada como casco, ese error no
  contaría y el beneficio medido sería menor, no mayor.
- **«¿Hay fotos del desafío copiadas del corpus?»** No. El kernel compara md5 y dHash con las 20 944 imágenes:
  marcó 6 parecidas por dHash y se revisaron una a una junto a su imagen más cercana; ninguna es copia
  (`resultados_verificador/externo/fuga_revisada.json`, y `10_agregar` exige que estén revisadas).
- **«¿Por qué el sombrero sigue fallando más?»** Es el caso más parecido a un casco (ala, forma rígida, a
  veces claro). Con verificador baja mucho pero sigue siendo el peor escenario (Tabla 7). Es lo honesto de
  decir: el verificador reduce el error, no lo elimina.
- **«¿Y el chaleco?»** El verificador solo toca cajas de casco; el chaleco queda igual en las tres columnas
  de la Tabla 7. Las falsas alarmas de chaleco en fotos sin chaleco siguen ahí y no las corrige esta etapa:
  en el 15,6 % de las 144 fotos del desafío sin chaleco se predice al menos uno. Solo cuenta como chaleco la
  prenda reflectante de seguridad (regla 8 de `verificador_cabeza/INSTRUCCIONES_ANOTACION_DESAFIO.md`), así que una chaqueta
  deportiva o ropa de colores con franjas marcada como chaleco es un error, no un acierto. En la demo se ve con
  la foto `d154`: acierta los 0 cascos y el chaleco reflectante de la derecha, pero marca como chaleco (57 %)
  la chaqueta deportiva del hombre del centro. El modelo aprendió «color llamativo con franjas», no «material
  reflectante».
- **«¿Cómo lo resolverían?» (trabajo futuro)** Con un segundo verificador, igual al de cabezas pero para el
  torso: recortar cada caja de chaleco y que un clasificador decida si es un chaleco de seguridad. Positivos:
  recortes de chaleco del corpus. Negativos: torsos de personas sin chaleco, que SH17 permite sacar porque
  anota persona (`person`) y chaleco (`safety-vest`) por separado. El conjunto de desafío ya tiene 215 cajas
  de chaleco anotadas, así que sirve para medirlo sin anotar nada nuevo.
- **«¿Cuánto costaría?»** En dinero, nada: el de cabezas se entrenó en la GPU T4 gratuita de Kaggle, unas 2,5 h
  por semilla (148 min la semilla 42, según `epp-verificador-s42.log`), unas 10 h las cuatro, dentro de la cuota
  semanal gratuita. En tiempo, unos 3 o 4 días: alrededor de 1 día para adaptar `09_verificador_cabeza.py`, el
  entrenamiento de las 4 semillas, medio día para repetir E1, E2 y E3 y 1 o 2 días para actualizar el paper.
  **El riesgo:** las prendas que confunden al modelo (chaquetas deportivas, ropa con franjas) casi no aparecen
  en los datos de entrenamiento; si faltan ejemplos difíciles, habría que buscar y anotar fotos nuevas, y eso
  añade días. Por eso no se hizo antes de la entrega: el error está medido y declarado, y el plan para
  resolverlo está claro.
- **«¿Usaron IA para anotar?»** Sí, y está declarado (método 2.7 y declaración final): revisión asistida por
  un modelo distinto del detector, con reglas escritas, y verificación humana de una muestra aleatoria.
- **«¿La precisión del corpus es real?»** Está subestimada por la anotación parcial de Roboflow (88,4 % de
  la prueba con una sola clase anotada). Por eso también se reporta el subconjunto con las dos clases
  anotadas (364 imágenes).

## 6. Cómo se reproduce todo

Todo corre en Kaggle (cuenta `agajarnold`). Detalle en `experimento/verificador_cabeza/LEEME.md`.

| Paso | Script | Dónde corre |
|---|---|---|
| Partición de SH17 por grupos | `08_grupos_sh17.py` (kernel `epp-grupos-sh17`) | Kaggle, CPU |
| Verificador por semilla | `09_verificador_cabeza.py` (kernels `epp-verificador-s42`, `-s7`, `-s123`, `-s2026`) | Kaggle, GPU T4 (las 4 en el mismo hardware; `10_agregar` lo exige) |
| Agregado de las 4 semillas | `10_agregar_verificador.py` → `INFORME_VERIFICADOR.md`, `agregado.json` | local |
| Anotación parcial | `11_anotacion_parcial.py` → `anotacion_parcial.json` | local |
| Figura 5 limpia y conjunto de desafío (E3) | `16_evaluar_externo.py` vía `generar_externo.py` (kernel `epp-evaluacion-externa`: comprueba que la matriz coincide y busca copias del corpus) | Kaggle, GPU T4 (dataset privado `epp-desafio-cabezas`) |
| Figuras del paper | `12_figuras_paper.py` | local |
| Paper v4 | `doc-borrador/paper_v4/construir.sh` (agregado + figuras + `armar_v4.py`) | local |
| Conjunto de desafío | `13_descargar_desafio.py`, `14_preparar_desafio.py`, `17_revisar_desafio.py` (correcciones), `15_cerrar_desafio.py` | local |
| Redacción del paper | `doc-borrador/paper_v4/estilo_v4.py` (frases revisadas; `armar_v4.py` comprueba que ninguna cifra cambie) | local |

La regla del equipo se cumple así: el paper v4 se **genera** desde esas salidas, y `cifras_v4.json` deja
registro de cada número usado.

## 7. Lo que falta y quién puede hacerlo

1. **Conjunto de desafío (E3): hecho.** 210 fotos, cajas corregidas y verificadas (acuerdo humano 99,2 %),
   evaluado en Kaggle con los cuatro verificadores sin reentrenar e integrado en el paper (2.7, 3.8, Tabla 7,
   Discusión, Limitaciones y Conclusiones). Huecos conocidos que conviene mencionar si preguntan: pocas fotos de
   calvos o sombreros con chaleco, y son fotos de Wikimedia, no de una obra concreta.
2. **Demo: desplegada (9 dic).** El servidor (http://213.136.69.236:8090/) carga el verificador de la semilla
   42 (θ = 0,311076) y dibuja en gris punteado las cajas que descarta. Probada con `d033` (calvo de cerca: el
   detector marca casco y el verificador lo descarta, «sin casco 92 %») y `d154` (calvo con chaleco: ver «¿Y el
   chaleco?»). La primera foto tarda unos 20 s porque el modelo se carga en ese momento: conviene subir una antes
   de exponer.
3. **Presentación.** Añadir una lámina con la Tabla 5 y otra con los peores casos (Figura 5).
4. **Revisión del paper v4** en Word: paginación y que ninguna tabla quede separada de su título.
5. **(Opcional) Auditar el ruido de SH17.** Revisar a ojo las cabezas «descubiertas» de la prueba que el
   verificador acepta como casco (`resultados_verificador/externo/peores_casos_s42.csv` y los mosaicos de cada
   semilla) y contar cuántas llevan en realidad un casco sin anotar. Con esa cifra se puede decir cuánto de la
   tasa residual es ruido y no error del verificador.
