# Exposición final · Grupo 02 · guion de 10 minutos

> **Fecha de la defensa:** sábado 12 de diciembre de 2026 (Examen Final, 40 % de la nota).
> **Qué se califica en la defensa (6 de 20 puntos):** claridad y manejo del tiempo (2,4) y dominio al
> responder (3,6). Las preguntas pesan más que la exposición: aquí hay un guion de 9 min 25 s y, al final, las
> respuestas preparadas.
>
> **Cifras.** Definitivas, de las cuatro semillas (42, 7, 123, 2026), tomadas de
> `experimento/resultados_semillas/agregado/INFORME_AGREGADO.md` y `sensibilidad/INFORME_SENSIBILIDAD.md`.
> La presentación `Presentacion_Final_EPP_YOLO26.pptx` usa las mismas cifras y las lleva en sus notas.

---

## 1 · Qué falta para concluir

| # | Tarea | Quién | Para cuándo | Estado |
|---|---|---|---|---|
| 1 | Terminar las semillas 123 y 2026 en Kaggle, validarlas y correr `06` y `08` con las 4 semillas | Claude | 5 dic | **hecho** |
| 2 | Pasar las cifras finales a `CORRECCIONES_PAPER.md` (marcadores `{{…}}`) y a este guion | Claude | 5 dic | **hecho** |
| 3 | Corregir el paper con `CORRECCIONES_PAPER.md`: aplicado en la copia `Grupo_02_Paper_v2.docx` (el original no se tocó). Falta que el equipo la revise y la adopte | Claude / equipo | 8 dic | copia **hecha**; revisión pendiente |
| 4 | Vigilar la extensión: el límite es de 20 páginas; la copia v2 tiene 11 | equipo | 8 dic | **cumple** |
| 5 | Nueva presentación de 12 diapositivas (`Presentacion_Final_EPP_YOLO26.pptx`, sin tocar la del parcial), alineada con el paper v2 | Claude | 9 dic | **hecho**; el equipo la revisa |
| 6 | Demo: pesos de YOLO26n semilla 42 (mejor en val) y `UMBRAL` 0,13 en el VPS (`despliegue/LEEME.md`) | Claude | 5 dic | **hecho** |
| 7 | Actualizar los documentos del repositorio que aún dicen AdamW o 2 171 imágenes (`RESULTADOS.md`, `DATASET.md`, `REFERENCIA_PARRAFOS.md`, `CHECKLIST_PAPER.md`) | Claude | 9 dic | `DATASET.md` hecho; el resto, pendiente |
| 8 | Unir la rama `reentrenamiento-semillas` a `main` (ya está en GitHub; la rúbrica evalúa reproducibilidad y código: 3 puntos) | equipo decide | 10 dic | subida; falta unirla |
| 9 | Dos ensayos cronometrados con todo el equipo; el segundo, con preguntas del §3 hechas por otro integrante | equipo | 10–11 dic | pendiente |

Lo que **ya está hecho**: la fuga se midió, la partición se rehízo por grupos y se verificó con DINOv2, las
cuatro semillas se lanzaron con el mismo protocolo, el bootstrap remuestrea grupos de imágenes y el análisis de
sensibilidad está hecho. Todo está en la rama `reentrenamiento-semillas`.

---

## 2 · Guion (12 diapositivas · ≈9 min 25 s · 35 s de margen)

**Hilo de la historia, en una frase:** *Comparamos tres YOLO nano. Al revisar el parcial descubrimos que el test
tenía fuga, así que rehicimos la partición y entrenamos cuatro semillas. La ventaja de YOLO26n se mantiene,
aunque es más pequeña y se concentra en el chaleco.*

La parte de la fuga es lo más fuerte de la exposición. Demuestra el rigor que pide la rúbrica: hallamos un
problema en nuestro propio resultado y lo corregimos. Se cuenta con naturalidad, no como una disculpa.

Reparto sugerido para cinco personas, de unos 2 minutos cada una. Las diapositivas 4 a 7 las presenta quien
hizo los experimentos, porque son las que más preguntas generan.

| Bloque | Diapositivas | Tiempo | Integrante |
|---|---|---|---|
| A · Problema y datos | 1–3 | 1:35 | |
| B · La fuga y la partición nueva | 4–5 | 2:00 | |
| C · Protocolo y resultado principal | 6–7 | 2:00 | |
| D · Por clase, umbral, conteo y errores | 8–10 | 2:20 | |
| E · Robustez, limitaciones y cierre | 11–12 | 1:30 | |
| **Total** | | **9:25** | |

Regla para cada diapositiva: **un solo mensaje, en el título**. Si el docente lee solo los títulos, debe
entender la historia completa.

---

### D1 · Título · 0:15

**Título:** *Detección de casco y chaleco en obras con YOLO26n: comparación con dos generaciones previas bajo un
protocolo idéntico*

> «Buenos días. Somos el Grupo 02. Nuestra pregunta es si YOLO26n, la versión más reciente, detecta casco y
> chaleco mejor que YOLOv8n y YOLO11n en la escala nano, con los mismos datos y el mismo protocolo.»

### D2 · El problema y el vacío · 0:50

**Título:** *Verificar el EPP a mano falla; ningún estudio evalúa aún YOLO26*

En pantalla: tres iconos de la diapositiva 2 del parcial a la izquierda y el embudo PRISMA resumido a la derecha
(158 → 75 incluidos → 0 con YOLO26).

> «Los trabajadores se quitan el casco o el chaleco, y la inspección manual se equivoca entre un 12 y un 15 %.
> Las obras ya graban imágenes, así que un detector puede vigilar esto. Revisamos la literatura con PRISMA en
> Scopus: de 75 estudios incluidos, 37 usan YOLO y ninguno evalúa YOLO26. Ese es el vacío que cubrimos.»

### D3 · Los datos · 0:30

**Título:** *Tres fuentes públicas, 20 944 imágenes y dos clases desbalanceadas (4,84 : 1)*

En pantalla: la tabla de fuentes de la diapositiva 4 del parcial, **sin** la línea de particiones, y las
muestras.

> «Unimos tres datasets públicos en dos clases: 20 944 imágenes, 47 700 cascos y 9 850 chalecos. Hay casi
> cinco cascos por cada chaleco, así que el chaleco es la clase difícil.»

### D4 · Lo que cambió desde el parcial · 1:10

**Título:** *El test del parcial tenía fuga: el 83 % de sus imágenes tenía una gemela en train o val*

En pantalla: un par de imágenes gemelas, una de test y su copia aumentada en train (`ejemplo1.jpeg` o un recorte
del mosaico), y una barra con el mAP50 de YOLO26n: 0,856 en el test completo frente a 0,821 sin copias.

> «Al preparar el final revisamos la partición y encontramos un problema serio. Roboflow genera copias
> aumentadas de cada foto, y las particiones originales las repartían entre train y test. Con train intacto, el
> 82,8 % del test, 1 797 de 2 171 imágenes, tenía una copia exacta, una copia aumentada o una foto de la misma
> escena en train o val. Evaluamos los mismos pesos del parcial solo en las 374 imágenes limpias: YOLO26n baja
> de 0,856 a 0,821 de mAP50, y en mAP50-95 los tres modelos quedan a menos de 0,007 entre sí. Es decir, la
> ventaja que presentamos en el parcial no se podía sostener con ese test.»

### D5 · La partición nueva · 0:50

**Título:** *Rehicimos la partición por grupos y lo verificamos con un modelo independiente*

En pantalla: un diagrama de tres pasos (md5 → hash perceptual → ResNet50 coseno ≥ 0,88 con volteo → grupos →
reparto 70/15/15) y debajo la cifra de verificación.

> «Unimos en un mismo grupo todo lo que es copia o casi copia: md5 idéntico, hash perceptual parecido o
> similitud de ResNet50 de 0,88 o más, también con la imagen volteada. Después repartimos grupos enteros,
> 70/15/15, equilibrando clase y fuente. Quedan 14 660, 3 142 y 3 142 imágenes, con cero relaciones entre
> subconjuntos. Para no fiarnos de nuestro propio método, lo comprobamos con DINOv2, otro modelo: solo el 1,3 %
> del test supera 0,85 de similitud con train.»

### D6 · Protocolo · 0:50

**Título:** *Tres modelos nano, un solo protocolo y cuatro semillas*

En pantalla: el bloque de código `PROTOCOLO = dict(...)` con `seed ∈ {42, 7, 123, 2026}` y los parámetros
(3,14 M / 2,61 M / 2,53 M).

> «Los tres parten de pesos COCO y se entrenan con el mismo diccionario de parámetros: 50 épocas, 640 píxeles y
> lote 32, en una T4 de Kaggle. Ultralytics eligió el optimizador MuSGD. YOLOv8n es la línea base. Repetimos
> todo con cuatro semillas para separar la diferencia real del azar del entrenamiento. La métrica principal es
> mAP50-95, y los intervalos salen de un bootstrap que remuestrea grupos de imágenes, no imágenes sueltas,
> porque las fotos de un mismo grupo no son independientes. Los tres modelos se evalúan con el mismo NMS;
> YOLO26n sin NMS queda algo por debajo, en 0,498.»

### D7 · Resultado principal · 1:10

**Título:** *YOLO26n gana en todas las semillas: +0,019 de mAP50-95 frente a la línea base*

En pantalla: una tabla de 3 filas (media ± sd) y, a la derecha, `fig4_bootstrap_diferencias.png` o una
versión simplificada.

| Modelo | mAP50-95 | mAP50 | AP50-95 chaleco |
|---|---|---|---|
| YOLOv8n (base) | 0,486 ± 0,001 | 0,810 ± 0,002 | 0,459 ± 0,001 |
| YOLO11n | 0,493 ± 0,002 | 0,815 ± 0,004 | 0,466 ± 0,005 |
| YOLO26n | **0,505 ± 0,002** | **0,830 ± 0,003** | **0,488 ± 0,004** |

> «YOLO26n queda primero en las cuatro semillas. Frente a la línea base gana 0,019 de mAP50-95, con un
> intervalo del 95 % de 0,014 a 0,024. Frente a YOLO11n gana 0,012, con un intervalo de 0,008 a 0,017.
> Ninguno de los intervalos toca el cero. La desviación entre semillas no pasa de 0,002, de seis a diez veces
> menor que las diferencias. Es una mejora real pero modesta, de unas dos centésimas, y con un 19 % menos de parámetros que
> YOLOv8n.»

### D8 · Por clase y por tamaño · 0:50

**Título:** *La mejora va sobre todo al chaleco; los objetos pequeños siguen siendo el punto débil*

En pantalla: barras de AP50-95 por clase y tamaño (pequeño / mediano / grande) para los tres modelos.

> «Por clase, YOLO26n mejora el chaleco en 0,029 de AP50-95 frente a la base, y el casco solo en 0,009. Es
> decir, mejora justo en la clase minoritaria; frente a YOLO11n la ventaja en chaleco es de 0,021, con un
> intervalo de 0,013 a 0,029. La distancia entre mAP50, de 0,83, y mAP50-95, de 0,50, nos dice que el modelo
> encuentra el objeto pero ajusta peor la caja. Donde más fallan los tres es en los objetos pequeños: el casco
> pequeño se queda en 0,35 frente a 0,64 del grande. El chaleco pequeño sale aún más bajo, pero en test solo hay
> 23 y la cifra varía mucho entre semillas.»

### D9 · Umbral de operación y conteo · 0:50

**Título:** *Elegimos el umbral en validación, priorizando no dejar pasar a nadie sin EPP*

En pantalla: `fig2_antes_despues_umbral.png` (recall y precisión del chaleco con 0,25 frente a τ) y, a un lado,
el error de conteo frente a la línea base.

> «No usamos el 0,25 por defecto. En validación, nunca en test, buscamos el umbral que maximiza F2, que pesa la
> exhaustividad cuatro veces más que la precisión, porque en obra un chaleco no detectado cuesta más que una
> falsa alarma. Para YOLO26n el umbral es 0,14, de media entre semillas. Con él, la exhaustividad del chaleco
> sube de 0,76 a 0,82, a cambio de bajar la precisión de 0,67 a 0,58. Para contar, comparamos con las
> anotaciones: el error medio es de 0,67 cascos por foto, frente a 1,56 si siempre se predice la mediana. En
> conteo, los tres modelos no se distinguen de forma estable entre semillas.»

### D10 · Errores con el umbral elegido · 0:40

**Título:** *Con τ sobran falsas alarmas, y aún se escapan unos 260 de 1 477 chalecos*

En pantalla: la matriz de confusión de YOLO26n (semilla 42, τ = 0,13) como tabla y, a la derecha, la Figura 3
del paper v2: un acierto y un fallo en dos imágenes del test por grupos.

> «Así se ven los errores con el umbral elegido. En la matriz de YOLO26n, semilla 42, casco y chaleco casi no se
> confunden. Los errores son de dos tipos: falsas alarmas, que son muchas porque F2 prioriza no perder objetos,
> y objetos sin detectar: unos 260 de 1 477 chalecos de media, el 18 %. A la derecha, dos fotos del test
> nuevo: un acierto y un fallo típico, un chaleco cortado por el borde de la imagen.»

### D11 · Robustez y limitaciones · 0:50

**Título:** *El orden se mantiene en el test más alejado de train; estas son nuestras limitaciones*

En pantalla: `sensibilidad_bandas.png` a la izquierda y la lista de limitaciones a la derecha.

> «DINOv2 todavía muestra fotos distintas de una misma sesión entre train y test. Por eso repetimos la
> evaluación solo con las 2 554 imágenes de test menos parecidas a train. Todos bajan casi una centésima, pero
> el orden se mantiene: YOLO26n supera a YOLO11n por 0,012, con un intervalo de 0,007 a 0,017. Nuestras
> limitaciones: solo evaluamos la escala nano y dos clases, no detectamos la ausencia de EPP, no evaluamos
> video, y los grupos gigantes de Roboflow quedaron en train.»

### D12 · Conclusión · 0:40

**Título:** *YOLO26n es la mejor opción nano para casco y chaleco, con una ventaja real pero pequeña*

> «En resumen: con una partición sin fuga y cuatro semillas, YOLO26n supera a YOLOv8n y a YOLO11n. La mejora es
> de unas dos centésimas de mAP50-95, se concentra en el chaleco y lo logra con menos parámetros. Hay dos
> lecciones. La primera: sin partición por grupos, la cifra del parcial estaba inflada. La segunda: el umbral
> se elige según el coste del error. Como trabajo futuro, queremos reservar una fuente completa para la
> prueba, añadir clases de ausencia de EPP y contar personas en video con seguimiento. Gracias.»

**Demo.** No la recorran en vivo dentro de los 10 minutos: es el mayor riesgo para el tiempo. D12 lleva el
enlace. Si el docente la pide, ábranla durante las preguntas. El servidor ya sirve los pesos finales con
τ = 0,13; unos minutos antes, abran la página y envíen una foto para que el modelo ya esté cargado (la primera
consulta tarda unos segundos).

---

## 3 · Preguntas probables y respuesta corta (≈30 s cada una)

Se responde primero con el número y después con el porqué. Las versiones largas están en
`CORRECCIONES_PAPER.md` §7.
Las respuestas completas a las tres láminas del docente (detector, accuracy y segmentación), con
tablas y figuras de respaldo, están en `RESPUESTAS_PREGUNTAS_DOCENTE.md`.

**Las cuatro preguntas que anunció el docente (láminas del 2 dic):**

1. **¿Qué umbral usan y por qué?** El τ que maximiza el F2 medio de las dos clases, elegido en validación: 0,14
   para YOLO26n (media de las cuatro semillas; de 0,13 a 0,145). Usamos F2 porque un EPP no detectado cuesta más que una falsa alarma, y el promedio por
   clase hace que el chaleco pese igual que el casco. El NMS usa IoU 0,7, igual en los tres modelos.
2. **¿mAP50 o mAP50-95? ¿Por clase y por tamaño?** La métrica principal es mAP50-95, y damos mAP50 para
   comparar con la literatura. Mostramos ambas por clase y por tamaño (D8). La distancia entre las dos indica
   que la caja se ajusta mal, sobre todo en el chaleco pequeño.
3. **¿Contra qué cuentan?** Contra las anotaciones de test, foto por foto. Error medio de 0,67 cascos y 0,32
   chalecos por foto con τ F2, frente a 1,56 y 0,47 de la línea base de la mediana; con el umbral que minimiza
   el error en validación, 0,46 y 0,25. En conteo los tres modelos **no se distinguen**: el orden cambia entre
   semillas. Reconocemos que no hicimos un recuento manual independiente.
4. **¿En video siguen antes de contar?** No evaluamos video. Si lo hiciéramos, no sumaríamos cuadros: usaríamos
   ByteTrack o BoT-SORT y contaríamos identidades únicas. Queda como trabajo futuro, sin números.

**Las que probablemente vengan por la fuga y el protocolo:**

5. **¿Cómo saben que ya no hay fuga?** Hay cero archivos idénticos entre subconjuntos y cero relaciones de
   grupo. Además lo verificamos con DINOv2, un modelo distinto al de la partición: el 1,3 % del test supera
   0,85 de similitud, y lo que queda son fotos distintas de una misma sesión, no copias. Lo cuantificamos con el
   test «lejano» (D11).
6. **¿Por qué el umbral de 0,88 en ResNet50?** Lo calibramos mirando mosaicos de pares por bandas de
   similitud: por encima de 0,88 dominan las copias y por debajo, las fotos distintas.
7. **¿Por qué los grupos gigantes van a train?** Un grupo de 6 697 imágenes no cabe en el 15 % de test o val
   sin romper las proporciones. Lo declaramos como limitación.
8. **¿Cuatro semillas bastan?** La desviación entre semillas no pasa de 0,002 en mAP50-95 y las diferencias
   son de 0,012 y 0,019, entre seis y diez veces mayores. Además, YOLO26n queda primero en las cuatro
   semillas, tanto en mAP50-95 como en AP50-95 del chaleco.
9. **¿Por qué el intervalo se calcula por grupos?** Las 3 142 imágenes de test forman 1 178 grupos. Si se
   remuestrean imágenes sueltas, se trata como independiente lo que no lo es y el intervalo sale demasiado
   estrecho.
10. **¿Por qué en el parcial dijeron AdamW?** Fue un error nuestro al documentarlo. Los pesos guardan los
    argumentos reales y el optimizador fue MuSGD con lr0 0,01, porque `optimizer='auto'` elige MuSGD cuando hay
    más de 10 000 iteraciones; con corridas cortas elige AdamW con lr 0,001667, que es la cifra que se había copiado. Ya está corregido.
11. **¿YOLO26n se evaluó sin NMS?** YOLO26 tiene una rama sin NMS (end-to-end). Para comparar en igualdad de
    condiciones lo evaluamos con su rama one-to-many más NMS, como a los otros dos, y su modo sin NMS lo
    informamos aparte.
12. **¿La mejora justifica cambiar de modelo?** En precisión es modesta, de unas dos centésimas. A favor tiene
    menos parámetros y una mejora concentrada en la clase que más importa. Si ya hay un YOLO11n desplegado,
    no es urgente cambiar. Si se empieza de cero, conviene YOLO26n.
13. **¿Por qué baja el macro-F1 con τ F2?** Porque F2 sacrifica precisión para ganar exhaustividad: es una
    decisión de coste, no un error. F1 no es el criterio que optimizamos.

---

## 4 · Consejos para el ensayo

- **Cronometrar cada bloque** por separado; nadie pasa de su tiempo. Si un bloque se alarga, el siguiente
  recorta texto, no diapositivas.
- **Números redondeados al hablar** («dos centésimas», «el 83 %») y exactos en pantalla.
- **Transición entre integrantes:** cada uno termina anunciando el siguiente bloque («…por eso rehicimos la
  partición; X les cuenta cómo»).
- **Quien hizo los experimentos responde** las preguntas técnicas (5 a 11). Los demás deben dominar las
  respuestas 1 a 4, porque el docente las anunció.
- **No defender las cifras del parcial.** Si sale el tema, la respuesta es «estaban infladas por la fuga; lo
  detectamos nosotros y así lo corregimos».
