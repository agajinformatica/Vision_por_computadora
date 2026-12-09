"""Revisión de redacción de los párrafos que vienen de la v3 (9 dic 2026).

Objetivo: que el texto suene natural, en impersonal (sin primera persona), con frases más cortas, menos punto
y coma encadenados y sin guiones sueltos ni espacios de más. NO cambia ninguna cifra: armar_v4.cambiar()
compara las cifras de cada fragmento viejo y nuevo y falla si aparece o desaparece alguna sin declararla.

Cada entrada: (índice del elemento en la v3, fragmento viejo, fragmento nuevo[, excepciones declaradas]).
Los párrafos que también cambia textos_v4.py (resumen 7, limitaciones 63, conclusiones 64, declaración 66) se
revisan allí o aquí en fragmentos que no se solapan.
"""

REVISION = [
    # ── 1. Introducción ──────────────────────────────────────────────────────────────────────────────
    (12, 'Se incluyeron 75 estudios primarios, publicados entre 2021 y 2026, que abordan la detección de casco, '
         'chaleco o ambos en obras de construcción o en entornos industriales con EPP equivalente, y al menos 37 '
         'nombran un detector YOLO (You Only Look Once) en el título.',
     'Se incluyeron 75 estudios primarios, publicados entre 2021 y 2026, sobre la detección de casco, chaleco o '
     'ambos en obras de construcción o en entornos industriales con EPP equivalente. Al menos 37 de ellos nombran un '
     'detector YOLO (You Only Look Once) en el título.'),
    (13, 'La disponibilidad de datos también creció con datasets de referencia como SHEL5K, con 5 000 imágenes y seis '
         'clases [11]; SH17, con 8 099 imágenes y 17 clases, donde el mejor modelo (YOLOv9-e) alcanzó un mAP50 de '
         '70,9 % [12]; y CSOD-24, de video de obras, con un mAP50 de 0,982 [13].',
     'También aumentaron los datos disponibles, con datasets de referencia como SHEL5K, de 5 000 imágenes y seis '
     'clases [11], y SH17, de 8 099 imágenes y 17 clases, en el que el mejor modelo (YOLOv9-e) alcanzó un mAP50 de '
     '70,9 % [12]. En CSOD-24, formado por video de obras, se llegó a un mAP50 de 0,982 [13].'),
    (15, 'La atención que recibe cada clase sigue siendo desigual: Liu y Wang señalan que la investigación sobre EPP se '
         'centró en los cascos y dejó de lado la ropa reflectante [23], y Wang et al. observaron',
     'La atención que recibe cada clase sigue siendo desigual. Liu y Wang señalan que la investigación sobre EPP se '
     'centró en los cascos y dejó de lado la ropa reflectante [23]. Wang et al., por su parte, observaron'),
    (15, 'En los textos completos de los 75 estudios incluidos, ninguno entrena ni evalúa YOLO26; la versión más '
         'reciente que se compara experimentalmente es YOLOv12n [25], y la más usada',
     'Ninguno de los 75 estudios incluidos entrena ni evalúa YOLO26 en su texto completo. La versión más reciente que '
     'se compara experimentalmente es YOLOv12n [25], y la más usada'),
    (16, 'Se retoma ese criterio de comparación; los datos y los resultados corresponden al presente estudio.',
     'Se retoma ese criterio de comparación, pero los datos y los resultados son propios de este estudio.'),
    (16, '«Personal Protective Equipment – Combined Model» de Roboflow Universe [27]',
     'PPE Combined Model, de Roboflow Universe [27]'),

    # ── 2. Métodos ───────────────────────────────────────────────────────────────────────────────────
    (19, 'con qué datos y con qué desempeño.', 'con qué datos y con qué desempeño.'),   # (ancla: sin cambio)
    (19, 'se han aplicado a la detección de casco y/o chaleco en construcción',
     'se han aplicado a la detección de casco, chaleco o ambos en construcción'),
    (19, 'y devolvió 158 registros; Web of ', 'y devolvió 158 registros. Web of '),   # «Science…» va en otro tramo
    (19, 'casco y/o chaleco entre el EPP,', 'casco o chaleco entre el EPP,'),
    (19, 'La revisión de títulos y resúmenes permitió excluir 10 registros; los 148 restantes se cribaron con dos '
         'revisores (R1 y R2), que coincidieron en 120 de 148 decisiones (81 %, kappa de Cohen ≈ 0,62), y un tercero '
         'que dirimió las discrepancias (R3).',
     'La revisión de títulos y resúmenes excluyó 10 registros. Los 148 restantes se cribaron con dos revisores (R1 y '
     'R2), que coincidieron en 120 de 148 decisiones (81 %, kappa de Cohen ≈ 0,62), y un tercero (R3) dirimió las '
     'discrepancias.'),
    (19, 'se limita a esos 75 estudios; las únicas referencias externas son de método',
     'se limita a esos 75 estudios. Las únicas referencias externas son de método'),
    (21, 'los 75 restantes se evaluaron y los 75 quedaron incluidos.', 'los 75 restantes se evaluaron y todos quedaron '
                                                                       'incluidos.'),
    (23, '«Personal Protective Equipment - Combined Model», versión 8 [27], aporta 44 002 imágenes con catorce clases '
         'de EPP; Construction-PPE [28], 1 416 imágenes y la mejor representación del chaleco; y CHV (Color Helmet and '
         'Vest) [8], 1 330 imágenes seleccionadas por sus autores de unas 10 000.',
     'PPE Combined Model, versión 8 [27], aporta 44 002 imágenes con catorce clases de EPP. Construction-PPE [28] '
     'aporta 1 416 imágenes y la mejor representación del chaleco, y CHV (Color Helmet and Vest) [8], 1 330 imágenes '
     'que sus autores seleccionaron de unas 10 000.'),
    (24, 'Se consideró que dos imágenes estaban relacionadas si tenían el mismo resumen md5, si su hash perceptual '
         '(dHash) difería en 8 bits o menos con un error cuadrático medio de miniaturas no mayor que 0,1, o si la '
         'similitud coseno de sus descriptores ResNet50 preentrenados en ImageNet, tomando el máximo entre cada imagen '
         'y su reflejo horizontal, era de al menos 0,88, umbral calibrado mediante inspección visual de pares por '
         'bandas de similitud.',
     'Se consideró que dos imágenes estaban relacionadas en tres casos: si tenían el mismo resumen md5, si su hash '
     'perceptual (dHash) difería en 8 bits o menos y el error cuadrático medio de sus miniaturas no superaba 0,1, o si '
     'la similitud coseno de sus descriptores ResNet50 preentrenados en ImageNet era de al menos 0,88. En este último '
     'caso se tomó el máximo entre cada imagen y su reflejo horizontal, y el umbral se calibró inspeccionando a ojo '
     'pares de imágenes por bandas de similitud.'),
    (25, '(6 872 grupos; el mayor reúne 6 697 imágenes encadenadas)',
     '(6 872 grupos, el mayor con 6 697 imágenes encadenadas)'),
    (25, 'Los dos grupos de más de 300 imágenes se asignaron a entrenamiento; el resto se repartió con un procedimiento '
         'voraz seguido de búsqueda local que aproxima un 70/15/15 % en número de imágenes, instancias de cada clase y '
         'proporción de cada fuente.',
     'Los dos grupos de más de 300 imágenes se asignaron a entrenamiento. El resto se repartió con un procedimiento '
     'voraz, seguido de una búsqueda local, que aproxima un reparto de 70/15/15 % en número de imágenes, instancias de '
     'cada clase y proporción de cada fuente.'),
    (25, 'Como comprobación independiente se usó otro descriptor, DINOv2 ViT-S/14: la similitud máxima de cada imagen de '
         'prueba con entrenamiento y validación tiene una mediana de 0,675, y 105 imágenes de prueba (3,3 %) superan '
         '0,82, en su mayoría copias muy aumentadas que el primer criterio no enlazó.',
     'Como comprobación independiente se usó otro descriptor, DINOv2 ViT-S/14. La similitud máxima de cada imagen de '
     'prueba con entrenamiento y validación tiene una mediana de 0,675, y 105 imágenes de prueba (3,3 %) superan '
     '0,82. En su mayoría son copias muy aumentadas que el primer criterio no enlazó.'),
    (27, 'Imágenes              originales', 'Imágenes originales'),
    (27, 'Pictor-v3 [29] - descartado', 'Pictor-v3 [29] (descartado)'),
    (29, 'En PPE Combined Model se asignó Hardhat a casco y Safety Vest a chaleco, omitiendo las etiquetas de ausencia '
         'del equipo; en Construction-PPE la equivalencia fue directa; y en CHV, que clasifica los cascos por color, '
         'las cuatro variantes se agruparon en casco. Se descartaron 25 804 imágenes sin ninguna de las dos clases; las '
         'etiquetas eliminadas',
     'En PPE Combined Model se asignó Hardhat a casco y Safety Vest a chaleco, y se omitieron las etiquetas de '
     'ausencia del equipo. En Construction-PPE la equivalencia fue directa. CHV clasifica los cascos por color, y sus '
     'cuatro variantes se agruparon en casco. Se descartaron 25 804 imágenes sin ninguna de las dos clases. Las '
     'etiquetas eliminadas'),
    (29, 'Este procesamiento se implementó con python,', 'Este procesamiento se implementó en Python,'),
    (29, 'en el notebook de entrenamiento en Kaggle; la evaluación utiliza',
     'en el notebook de entrenamiento en Kaggle. La evaluación utiliza'),
    (31, 'El optimizador se dejó en modo automático; con más de 10 000 iteraciones',
     'El optimizador se dejó en modo automático. Con más de 10 000 iteraciones'),
    (32, 'sin que llegara a activarse la detención temprana. Fijar la semilla no hace que el azar del entrenamiento sea '
         'equivalente entre arquitecturas; por eso las diferencias',
     'sin que llegara a activarse la detención temprana. Fijar la semilla no hace que el azar del entrenamiento sea '
     'equivalente entre arquitecturas. Por eso las diferencias'),
    (34, 'y penaliza tanto los errores de clasificación como la imprecisión de las cajas; se informa también el mAP50, '
         'habitual en los estudios incluidos.',
     'y penaliza tanto los errores de clasificación como la imprecisión de las cajas. También se informa el mAP50, '
     'habitual en los estudios incluidos.'),
    (34, 'YOLO26n se evaluó con su rama one-to-many seguida de NMS, el mismo posprocesado que los otros dos modelos; su '
         'modo de extremo a extremo sin NMS se informa solo como variante.',
     'YOLO26n se evaluó con su rama one-to-many seguida de NMS, el mismo posprocesado que el de los otros dos modelos. '
     'Su modo de extremo a extremo sin NMS se informa solo como variante.'),
    # F2: la v3 decía «pondera la exhaustividad cuatro veces más»; con β = 2 la exhaustividad pesa el doble (β² = 4
    # es el factor de la fórmula). Se corrige y se declara la cifra nueva.
    (35, 'τ es el valor que maximiza el F2 medio de las dos clases, que pondera la exhaustividad cuatro veces más que la '
         'precisión; también se evaluó un τ por clase y, como referencia, el umbral 0,25 que Ultralytics aplica por '
         'defecto.',
     'τ es el valor que maximiza el F2 medio de las dos clases, una media que da a la exhaustividad el doble de '
     'importancia que a la precisión (β = 2). También se evaluó un τ por clase y, como referencia, el umbral de 0,25 '
     'que Ultralytics aplica por defecto.', {'cifras_nuevas': ['2']}),
    (35, 'y el error absoluto medio del conteo por imagen, que compara el número de cajas predichas con el número de '
         'anotaciones y se contrasta con una línea base',
     'y el error absoluto medio del conteo por imagen. Este último compara el número de cajas predichas con el de '
     'anotaciones y se contrasta con una línea base'),
    (36, 'Las diferencias entre modelos se calculan semilla a semilla y su incertidumbre por el muestreo del conjunto de '
         'prueba se estima con un bootstrap pareado que remuestrea grupos completos de imágenes, no imágenes sueltas, '
         'porque la prueba contiene copias aumentadas y fotos de una misma escena (1 178 grupos; 1 000 remuestreos con '
         'los mismos índices para todos los modelos y semillas; intervalo del 95 % por percentiles).',
     'Las diferencias entre modelos se calculan semilla a semilla. Su incertidumbre por el muestreo de la prueba se '
     'estima con un bootstrap pareado que remuestrea grupos completos de imágenes, no imágenes sueltas, porque la '
     'prueba contiene copias aumentadas y fotos de una misma escena. Se remuestrean los 1 178 grupos de la prueba '
     '1 000 veces, con los mismos índices para todos los modelos y semillas, y el intervalo del 95 % se obtiene por '
     'percentiles.'),

    # ── 3. Resultados ────────────────────────────────────────────────────────────────────────────────
    (39, 'sobre su prueba completa (2 171 imágenes) y sobre el subconjunto estricto, sin ninguna relación detectada con '
         'entrenamiento o validación (374 imágenes, 837 cascos y 168 chalecos) (Tabla 2).',
     'sobre su prueba completa (2 171 imágenes) y sobre el subconjunto estricto, formado por las imágenes sin ninguna '
     'relación detectada con entrenamiento o validación (374 imágenes, 837 cascos y 168 chalecos; Tabla 2).'),
    (43, 'La diferencia pareada de YOLO26n frente a YOLOv8n fue de 0,019 (desviación entre semillas 0,003; positiva en '
         'las cuatro semillas; IC 95 % bootstrap [0,014; 0,024]) y frente a YOLO11n, de 0,012 (IC 95 % [0,008; 0,017]).',
     'La diferencia pareada de YOLO26n frente a YOLOv8n fue de 0,019 (IC 95 % bootstrap [0,014; 0,024]), positiva en '
     'las cuatro semillas y con una desviación entre ellas de 0,003. Frente a YOLO11n fue de 0,012 (IC 95 % [0,008; '
     '0,017]).'),
    (47, 'frente a 0,542 de los medianos y 0,643 de los grandes; en el chaleco, 0,382 en los medianos y 0,550 en los '
         'grandes (los chalecos pequeños son solo 23 y su AP varía demasiado entre semillas para ordenar modelos). La '
         'diferencia YOLO26n − YOLOv8n en AP50-95 del chaleco fue de 0,029',
     'frente a 0,542 de los medianos y 0,643 de los grandes. En el chaleco, el AP50-95 fue de 0,382 en los medianos y '
     '0,550 en los grandes. Los chalecos pequeños son solo 23 y su AP varía demasiado entre semillas para ordenar '
     'modelos. La ventaja de YOLO26n sobre YOLOv8n en el AP50-95 del chaleco fue de 0,029'),
    (51, 'porque τ maximiza el F2 y no el F1, y la exhaustividad del chaleco subió de 0,756 a 0,821, con una precisión '
         'que bajó de 0,667 a 0,584.',
     'porque τ maximiza el F2 y no el F1. A cambio, la exhaustividad del chaleco subió de 0,756 a 0,821 y su precisión '
     'bajó de 0,667 a 0,584.'),
    (53, 'Filas: clase real; columnas: predicción; entre paréntesis, proporción por fila.',
     'Las filas son la clase real y las columnas, la predicción. Entre paréntesis, la proporción por fila.'),
    (54, '(a-b)', '(a y b)'),
    (54, '(c-d)', '(c y d)'),
    (56, 'con un sesgo de +0,541 y +0,191 (positivo indica sobreconteo), frente a 1,557 y 0,470 de la línea base que '
         'predice la mediana del entrenamiento.',
     'frente a 1,557 y 0,470 de la línea base que predice la mediana del entrenamiento. Su sesgo fue de +0,541 y '
     '+0,191 (un valor positivo indica sobreconteo).'),
    (58, '(similitud DINOv2 < 0,75 con entrenamiento y validación; 2 554 imágenes, 5 874 cascos y 1 207 chalecos)',
     '(similitud DINOv2 menor que 0,75 con entrenamiento y validación: 2 554 imágenes, 5 874 cascos y 1 207 '
     'chalecos)'),
    (58, 'La diferencia YOLO26n − YOLOv8n en el subconjunto lejano fue de 0,020 (IC 95 % [0,015; 0,026]), y frente a '
         'YOLO11n, de 0,012 (IC 95 % [0,007; 0,017]).',
     'En ese subconjunto, YOLO26n superó a YOLOv8n en 0,020 (IC 95 % [0,015; 0,026]) y a YOLO11n en 0,012 (IC 95 % '
     '[0,007; 0,017]).'),

    # ── 4. Discusión y conclusiones ──────────────────────────────────────────────────────────────────
    (60, 'y de 0,012 sobre YOLO11n (IC 95 % [0,008; 0,017]); fue el primero en las cuatro semillas,',
     'y de 0,012 sobre YOLO11n (IC 95 % [0,008; 0,017]). Fue el primero en las cuatro semillas,'),
    (61, 'por lo que las cifras absolutas de este trabajo no son directamente comparables con ellos; la comparación más '
         'útil es la diferencia entre modelos evaluados bajo un mismo protocolo.',
     'por lo que las cifras absolutas de este trabajo no son directamente comparables con ellos. La comparación más '
     'útil es la diferencia entre modelos evaluados con un mismo protocolo.'),
    (61, 'Recomendamos auditar la partición por contenido', 'Por ello, se recomienda auditar la partición por contenido'),
    (62, 'es una decisión de uso que debe fijarse con datos de validación; en una futura supervisión,',
     'es una decisión de uso que debe fijarse con datos de validación. En una futura supervisión,'),
    (62, 'podría dar una impresión errónea de cumplimiento, por lo que la exhaustividad',
     'podría dar una impresión errónea de cumplimiento, de modo que la exhaustividad'),
    (63, 'pero no garantiza la independencia: un descriptor distinto (DINOv2) aún sitúa',
     'pero no garantiza la independencia. Un descriptor distinto (DINOv2) aún sitúa'),
    (63, 'de modo que sus imágenes no son independientes; por eso el bootstrap remuestrea grupos completos.',
     'de modo que sus imágenes no son independientes. Por eso el bootstrap remuestrea grupos completos.'),
    (63, 'sin un recuento independiente, y el mAP no mide directamente el cumplimiento,',
     'sin un recuento independiente. Además, el mAP no mide directamente el cumplimiento,'),
    (64, 'con un 19 % menos de parámetros que la línea base, y la mejora se concentra en el chaleco.',
     'con un 19 % menos de parámetros que la línea base. La mejora se concentra en el chaleco.'),
    (64, 'sigue siendo el principal obstáculo, y la auditoría muestra que, sin una partición por grupos, la comparación',
     'sigue siendo el principal obstáculo. La auditoría muestra, además, que sin una partición por grupos la '
     'comparación'),
]
REVISION = [r for r in REVISION if r[1] != r[2]]
