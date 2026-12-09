# Respuestas a las preguntas del docente para la exposición final

El 2 de diciembre el docente compartió tres láminas: «Cuatro preguntas antes de presentar…» un
detector, un accuracy y una segmentación (`../recomendaciones del docente/`). Dijo que hará esas
preguntas en la exposición final, en ese orden. Nuestro proyecto es un **detector**, así que la
primera lámina es la principal. Las otras dos también se responden, adaptadas a la detección, por si
las hace.

**Cómo usar este documento.**

- Cada respuesta empieza con lo que se dice en voz alta (unos 30 segundos), con el número primero.
- Debajo van las cifras de respaldo y dónde mostrarlas.
- Salvo que se indique otra cosa, las cifras son de YOLO26n en la prueba por grupos (3 142 imágenes,
  7 155 cascos y 1 477 chalecos), con media ± desviación estándar de las cuatro semillas.
- Las cifras marcadas con † no están en el paper: se calcularon el 5 de diciembre con los archivos
  por imagen de cada semilla (`experimento/resultados_semillas/semilla_*/curvas/por_imagen_test_yolo26n_s*.csv`).
- Las cifras del paper están en `Grupo_02_Paper_v3.docx`.

---

## Lámina 1 · Cuatro preguntas antes de presentar un detector

### 1. ¿Qué umbral y por qué?

> «No usamos el 0,25 por defecto. Elegimos el umbral en validación, nunca en prueba, según qué error
> cuesta más: no ver un casco o un chaleco que sí está es peor que una falsa alarma. Por eso tomamos
> el τ que maximiza el F2 medio de las dos clases, que da cuatro veces más peso a la exhaustividad.
> Para YOLO26n sale τ = 0,136. Con él, la exhaustividad del chaleco sube de 0,756 a 0,821 y la
> precisión baja de 0,667 a 0,584. El NMS usa IoU 0,7, igual en los tres modelos.»

| YOLO26n en prueba | Umbral 0,25 (defecto) | τ = 0,136 (F2, validación) |
|---|---|---|
| Precisión / exhaustividad del casco | 0,820 / 0,899 | 0,747 / 0,925 |
| Precisión / exhaustividad del chaleco | 0,667 / 0,756 | 0,584 / 0,821 |
| Macro-F1 | 0,783 | 0,755 |
| Macro-F2 | n/d | 0,821 |

- **τ por modelo** (media de las cuatro semillas): YOLOv8n 0,163, YOLO11n 0,159 y YOLO26n 0,136
  (0,13 a 0,145 según la semilla).
- **Umbral por clase**, como variante: casco 0,174 y chaleco 0,119, con un macro-F1 de 0,757.
- **Parámetros de evaluación:** NMS con IoU 0,7, confianza mínima 0,001 para calcular el mAP, máximo
  de 300 cajas por imagen. Una detección cuenta como acierto con IoU ≥ 0,5.
- **YOLO26n sin NMS:** con su modo de extremo a extremo obtiene 0,498 ± 0,002 de mAP50-95, frente a
  0,505 con NMS. Por eso lo comparamos con NMS, igual que a los otros dos.
- **Qué mostrar:** `experimento/resultados_semillas/semilla_42/figuras/umbral_y_confusion_yolo26n_s42.png`.
  - A la izquierda, P, R, F1 y F2 en función de τ, con el τ de F2 marcado.
  - Al centro, la curva precisión-exhaustividad de validación con el punto de operación de cada clase.
  - A la derecha, la matriz de confusión.
- **Si pregunta por qué baja el F1:** es lo esperado, porque F2 cambia precisión por exhaustividad.
  Es una decisión de coste, no un error.

### 2. ¿Qué mAP reportas?

> «La métrica principal es mAP50-95, y damos también mAP50 para comparar con la literatura. YOLO26n
> saca 0,505 de mAP50-95 y 0,830 de mAP50. Lo abrimos por clase y por tamaño: el chaleco es la clase
> difícil, con 0,488 frente a 0,522 del casco, y los objetos pequeños son los peores, con 0,347 en el
> casco pequeño.»

| YOLO26n | mAP50 | mAP50-95 |
|---|---|---|
| Global | 0,830 ± 0,003 | 0,505 ± 0,002 |
| Casco | 0,894 | 0,522 |
| Chaleco | 0,766 | 0,488 |

| Por tamaño (AP50 / AP50-95) | Pequeño (< 32² px²) | Mediano | Grande (≥ 96² px²) |
|---|---|---|---|
| Casco (1 590 / 4 132 / 1 433 instancias) | 0,797 / 0,347 | 0,912 / 0,542 | 0,942 / 0,643 |
| Chaleco (23 / 479 / 975 instancias) | 0,386 / 0,125 * | 0,687 / 0,382 | 0,813 / 0,550 |

\* Con solo 23 chalecos pequeños, su AP varía demasiado entre semillas (desviación 0,036 en AP50-95)
y no sirve para ordenar modelos.

- **Comparación entre modelos** (mAP50-95): YOLOv8n 0,486 ± 0,001, YOLO11n 0,493 ± 0,002 y YOLO26n
  0,505 ± 0,002.
  - YOLO26n − YOLOv8n = +0,019, IC 95 % [0,014; 0,024].
  - YOLO26n − YOLO11n = +0,012, IC 95 % [0,008; 0,017].
  - La mejora se concentra en el chaleco: +0,029 de AP50-95 sobre YOLOv8n.
- **Lectura de la diferencia entre mAP50 y mAP50-95:** es de 0,372 en el casco y 0,278 en el
  chaleco. En el casco pesa más el error de localización: la caja es pequeña y unos píxeles bajan
  mucho el IoU.
- **Qué mostrar:** Tablas 3 y 4 del paper.

### 3. ¿Contra qué cuentas?

> «Contamos contra las anotaciones de prueba, foto por foto. El error medio de conteo de YOLO26n es
> de 0,67 cascos y 0,32 chalecos por foto, frente a 1,56 y 0,47 de una línea base que siempre predice
> la mediana del entrenamiento. Acierta el conteo exacto en el 57 % de las fotos. En conteo, los tres
> modelos no se distinguen. Reconocemos que no hicimos un recuento manual independiente: las
> anotaciones hacen de conteo manual.»

| Error absoluto medio por foto (YOLO26n) | Casco | Chaleco |
|---|---|---|
| Línea base: mediana del entrenamiento | 1,557 | 0,470 |
| Umbral 0,25 | 0,489 | 0,262 |
| τ de F2 = 0,136 | 0,674 (sesgo +0,541) | 0,321 (sesgo +0,191) |
| Umbral que minimiza el error en validación | 0,462 | 0,246 |

- **Fotos con conteo exacto**† (casco y chaleco a la vez, con τ): 56,8 %, de 55,3 % a 57,9 % según la
  semilla.
- **El umbral para contar no es el mismo que para detectar.** Con τ de F2 el modelo sobrecuenta (sesgo
  positivo), porque prioriza no perder EPP. Si el objetivo fuera solo contar, convendría el umbral
  que minimiza el error, elegido también en validación.
- **Entre modelos:** ninguna diferencia de error de conteo mantiene el signo en las cuatro semillas.
- **Limitación:** el docente pide «contar a mano una muestra». Si da tiempo antes del 12 de diciembre,
  contar a mano unas 50 fotos de prueba y compararlas con las anotaciones sería una mejora barata.

### 4. En video, ¿sigues antes de contar?

> «No evaluamos video: nuestro conjunto son fotos sueltas. Si lo hiciéramos, no sumaríamos cuadros,
> porque eso cuenta a la misma persona muchas veces. Usaríamos un rastreador como ByteTrack o
> BoT-SORT, que vienen en Ultralytics, para dar un ID a cada trabajador, y contaríamos IDs únicos que
> cruzan una línea o están en una zona. Lo dejamos como trabajo futuro y no damos números.»

- Está en la conclusión del paper como trabajo futuro: medir el conteo con seguimiento de
  identidades en video.

---

## Lámina 2 · Cuatro preguntas antes de presentar un accuracy (adaptadas a la detección)

### 1. ¿Cuántas fotos tiene cada clase?

> «En entrenamiento hay 33 390 cascos y 6 895 chalecos: 4,84 a 1. No llega a 10 a 1, pero el chaleco
> es la clase minoritaria, y en los chalecos pequeños el desbalance sí es extremo: 110 en
> entrenamiento frente a 5 817 cascos pequeños. Descartamos Pictor-v3 porque tenía 39 cascos por cada
> chaleco.»

| Subconjunto | Imágenes | Con casco | Con chaleco | Instancias de casco | Instancias de chaleco |
|---|---|---|---|---|---|
| Entrenamiento | 14 660 | 12 406 | 3 352 | 33 390 | 6 895 |
| Validación | 3 142 | 2 709 | 718 | 7 155 | 1 478 |
| Prueba | 3 142 | 2 703 | 718 | 7 155 | 1 477 |

- La razón de 4,84 : 1 es la misma en los tres subconjuntos, porque la partición por grupos la
  conserva.
- **Qué mostrar:** Tabla 1 del paper y `semilla_42/figuras/datos_instancias_s42.png` (barras por
  clase y tamaño).

### 2. ¿Cuánto saca el modelo de la mayoría?

> «En detección no hay accuracy, pero hicimos dos comparaciones equivalentes. Primero, a nivel de foto:
> decir siempre que hay casco acierta el 86,0 % y decir siempre que no hay chaleco, el 77,1 %. Nuestro
> modelo acierta el 91,5 % y el 89,4 %, así que lo ganado son 5,5 y 12,2 puntos, no 91 y 89. Segundo,
> en conteo: predecir siempre la mediana da un error de 1,56 cascos por foto, y el modelo lo baja a
> 0,67.»

| Presencia por foto† (YOLO26n, τ) | Clase mayoritaria | Modelo | Lo ganado |
|---|---|---|---|
| ¿Hay casco? | 86,0 % (siempre «sí») | 91,5 % | +5,5 puntos |
| ¿Hay chaleco? | 77,1 % (siempre «no») | 89,4 % | +12,2 puntos |

- **Por qué el casco gana poco:** casi todas las fotos tienen casco, así que el suelo ya es alto.
  Este cálculo no es parte del paper; si el docente lo pide, se explica como lo pide su lámina.

### 3. ¿Cuál es tu macro-F1 y tu matriz?

> «Con τ, el macro-F1 es 0,755: 0,827 en el casco y 0,682 en el chaleco. En la matriz, el chaleco casi
> nunca se confunde con el casco (8 de 1 477). Se confunde con el fondo: 273 chalecos no se detectan,
> y hay 854 detecciones de chaleco sin anotación. Al revisar los peores casos vimos que parte de esas
> falsas alarmas son chalecos reales que la fuente no anotó.»

| YOLO26n con τ | Precisión | Exhaustividad | F1 |
|---|---|---|---|
| Casco | 0,747 | 0,925 | 0,827 |
| Chaleco | 0,584 | 0,821 | 0,682 |
| Macro | n/d | n/d | 0,755 |

Matriz de confusión en la prueba (semilla 42, τ = 0,13; filas: real, columnas: predicho):

| | Casco | Chaleco | Fondo (no detectado) |
|---|---|---|---|
| **Casco** | 6 625 (93 %) | 1 | 529 (7 %) |
| **Chaleco** | 8 (1 %) | 1 196 (81 %) | 273 (18 %) |
| **Fondo** (falsa alarma) | 2 202 | 854 | n/d |

- **Qué mostrar:** Figura 2 del paper (las tres matrices) y
  `semilla_42/figuras/peores_casos_yolo26n_s42.png`.
- **Ojo con las falsas alarmas.** En los peores casos hay fotos anotadas con 0 chalecos donde se ven
  varios. Es decir, parte de la fila «fondo» son omisiones de la anotación, no errores del modelo. No
  lo cuantificamos; decirlo como observación.

### 4. ¿Qué error cuesta más en tu problema?

> «Cuesta más no ver un EPP que existe que una falsa alarma. Como cura no usamos pesos ni
> sobremuestreo: ajustamos el umbral τ en validación, que es lo que propone la lámina. Antes, con 0,25,
> se perdían 373 chalecos en la semilla 42; después, con τ, se pierden 273, cien menos, a cambio de
> 322 falsas alarmas más.»

| Semilla 42, YOLO26n | Umbral 0,25 | τ = 0,13 | Cambio |
|---|---|---|---|
| Chalecos no detectados | 373 | 273 | −100 |
| Falsas alarmas de chaleco | 532 | 854 | +322 |
| Cascos no detectados | 704 | 529 | −175 |
| Exhaustividad del chaleco (media de cuatro semillas) | 0,756 | 0,821 | +0,065 |
| Precisión del chaleco (media de cuatro semillas) | 0,667 | 0,584 | −0,083 |

- **Lo que no hicimos:** no probamos pesos por clase ni sobremuestreo del chaleco. Si pregunta,
  decirlo así y explicar que el umbral es la cura más barata, porque no exige reentrenar.

---

## Lámina 3 · Cuatro preguntas antes de presentar una segmentación (lo que aplica a un detector)

### 1. ¿Qué medida reportas?

> «El equivalente al IoU por clase es el AP por clase: 0,522 en el casco y 0,488 en el chaleco
> (AP50-95). No damos una sola cifra global.»

- La comparación con «el oráculo» (la clase mayoritaria) es la de la lámina 2, pregunta 2.

### 2. ¿Cómo partiste los datos?

> «Es nuestro hallazgo principal. La partición que venía con los datos mezclaba copias aumentadas y
> fotos de la misma escena: el 82,8 % de las imágenes de prueba tenía una copia o una escena
> compartida en entrenamiento o validación. Hicimos lo mismo que CamVid con las secuencias: agrupamos
> las imágenes relacionadas y pusimos cada grupo completo en un solo subconjunto.»

- **Grupos:** 6 872, formados por md5, hash perceptual y similitud ResNet50 ≥ 0,88.
- **Partición final:** 70/15/15 % por imágenes, clases y fuente. No queda ninguna relación entre
  subconjuntos.
- **Comprobación independiente con DINOv2:** el 3,3 % de las imágenes de prueba supera 0,82 de
  similitud con entrenamiento. En el subconjunto lejano (< 0,75; 2 554 imágenes) los tres modelos
  bajan unas 0,008 y el orden se mantiene.
- **Efecto de la fuga:** con la partición original, la ventaja de YOLO26n sobre YOLOv8n era de 0,010.
  En el subconjunto estricto, sin copias, bajaba a 0,003.
- **Qué mostrar:** Tabla 2 y sección 3.6 del paper.

### 3. ¿Contra qué línea base?

> «Tenemos dos. Una trivial, que predice siempre la mediana de objetos por foto, para el conteo, y la
> clase mayoritaria por foto. Otra estándar, YOLOv8n, entrenada con el mismo protocolo, contra la que
> medimos la mejora de 0,019. No probamos un método clásico, como HOG con SVM o un filtro de color para
> chalecos reflectantes.»

### 4. ¿Preentrenado y pesos?

> «Los tres modelos parten de pesos preentrenados en COCO y se ajustan 50 épocas. No comparamos contra
> entrenar desde cero. No usamos pesos por clase: compramos exhaustividad con el umbral, que tiene el
> mismo efecto que dice la lámina, y lo mostramos con números. Estos son nuestros peores casos.»

- **Peores casos** (`semilla_42/figuras/peores_casos_yolo26n_s42.png`):
  - escenas con muchos trabajadores y cascos pequeños, como un túnel o grupos de más de 20 personas;
  - chalecos cortados por el borde o tapados por otros trabajadores;
  - fotos de Roboflow con chalecos sin anotar, que salen como falsas alarmas.

---

## Lo que conviene preparar antes del 12 de diciembre

- Una diapositiva de respaldo con la figura `umbral_y_confusion_yolo26n_s42.png`. Responde de golpe
  la pregunta 1 del detector y la 3 del accuracy.
- Si da tiempo, contar a mano unas 50 fotos de prueba para la pregunta 3 del detector.
- Que todos dominen las respuestas de la lámina 1. Las demás las responde quien hizo los
  experimentos.
