"""Arma Grupo_02_Paper_v2.docx aplicando CORRECCIONES_PAPER.md sobre el XML del original (ya con runs fusionados).

Uso: python3 armar_v2.py <dir_desempaquetado> <fig2.png> <fig3.png> <csv_tabla_por_modelo>
Edita el directorio en sitio; luego se zipea aparte.
"""
import csv, re, shutil, sys
from pathlib import Path
from xml.sax.saxutils import escape

D = Path(sys.argv[1]); FIG2, FIG3, TAB = sys.argv[2], sys.argv[3], sys.argv[4]
doc = D / "word/document.xml"
x = doc.read_text(encoding="utf-8")
NB = " "

# ---------- cifras agregadas (para tablas) ----------
T = {}
for r in csv.DictReader(open(TAB, encoding="utf-8")):
    T[(r["modelo"], r["metrica"])] = (float(r["media"]), float(r["sd"]))
M = ["yolov8n", "yolo11n", "yolo26n"]
NOMBRE = {"yolov8n": "YOLOv8n", "yolo11n": "YOLO11n", "yolo26n": "YOLO26n"}


def c3(v):
    return f"{v:.3f}".replace(".", ",")


def ms(m, k):
    a, s = T[(m, k)]
    return f"{c3(a)} ± {c3(s)}"


def sg(v):
    return ("+" if v >= 0 else "−") + c3(abs(v))


# ---------- partición en elementos de primer nivel ----------
ini = x.index("<w:body>") + len("<w:body>")
fin = x.rindex("<w:sectPr")
cab, cuerpo, pie = x[:ini], x[ini:fin], x[fin:]


def fin_de(s, start, tag):
    depth = 0
    for m in re.finditer(r"<%s[ >]|<%s/>|</%s>" % (tag, tag, tag), s[start:]):
        t = m.group()
        if t.startswith("</"):
            depth -= 1
        elif not t.endswith("/>"):
            depth += 1
        if depth == 0:
            return start + m.end()


E, pos = [], 0
while True:
    m = re.compile(r"<w:p[ >]|<w:tbl>").search(cuerpo, pos)
    if not m:
        break
    tag = "w:tbl" if m.group() == "<w:tbl>" else "w:p"
    e = fin_de(cuerpo, m.start(), tag)
    E.append(cuerpo[m.start():e]); pos = e
assert cuerpo[pos:].strip() == "", cuerpo[pos:][:200]


def texto(el):
    return "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", el))


def idx(prefijo):
    hits = [i for i, el in enumerate(E) if texto(el).startswith(prefijo)]
    assert len(hits) == 1, (prefijo, hits)
    return hits[0]


def sin_ids(s):
    return re.sub(r' w14:(paraId|textId)="[^"]*"', "", s)


def parrafo(plantilla, txt):
    """Párrafo con el pPr de la plantilla y un solo run con el rPr de su primer run."""
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", plantilla, re.S)
    rpr = re.search(r"<w:r><w:rPr>(.*?)</w:rPr>", plantilla, re.S)
    run = f'<w:r><w:rPr>{rpr.group(1) if rpr else ""}</w:rPr><w:t xml:space="preserve">{escape(txt)}</w:t></w:r>'
    return f"<w:p>{ppr.group(0) if ppr else ''}{run}</w:p>"


def cambiar_texto(el, viejo, nuevo):
    assert el.count(escape(viejo)) == 1, viejo
    return el.replace(escape(viejo), escape(nuevo))


# plantillas
P_CUERPO = E[idx("El corpus se construyó")]
P_H2 = E[idx("2.2 Conjuntos de datos")]
P_PIE_TABLA = E[idx("Tabla 2. Desempeño")]
TBL_CLASE = E[idx("ModeloCascoChaleco")]

# ---------- constructor de tablas (clona celdas de la tabla por clase) ----------
filas_t = re.findall(r"<w:tr[ >].*?</w:tr>", TBL_CLASE, re.S)
celdas_cab = re.findall(r"<w:tc>.*?</w:tc>", filas_t[0], re.S)
celdas_dat = re.findall(r"<w:tc>.*?</w:tc>", filas_t[1], re.S)
TC_IZQ, TC_DER, TC_CAB_IZQ, TC_CAB_DER = celdas_dat[0], celdas_dat[1], celdas_cab[0], celdas_cab[1]
TBLPR = re.search(r"<w:tblPr>.*?</w:tblPr>", TBL_CLASE, re.S).group(0)
NEGRITA = '<w:rStyle w:val="Textoennegrita"/><w:bCs w:val="0"/>'


def celda(tpl, ancho, txt, negrita):
    c = sin_ids(tpl)
    c = re.sub(r'<w:tcW w:w="\d+"', f'<w:tcW w:w="{ancho}"', c)
    c = re.sub(r"<w:tcBorders>.*?</w:tcBorders>", "", c, flags=re.S)
    c = c.replace(NEGRITA, "")
    if negrita:
        c = c.replace("<w:r><w:rPr>", "<w:r><w:rPr>" + NEGRITA, 1)
    c = re.sub(r"<w:t(?: [^>]*)?>[^<]*</w:t>", f'<w:t xml:space="preserve">{escape(txt)}</w:t>', c, count=1)
    return c


def tabla(anchos, cabecera, filas, negritas=()):
    assert sum(anchos) == 9075, sum(anchos)
    grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{a}"/>' for a in anchos) + "</w:tblGrid>"
    tr = '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
    out = [f"<w:tbl>{TBLPR}{grid}", tr]
    out += [celda(TC_CAB_IZQ if j == 0 else TC_CAB_DER, a, t, True) for j, (a, t) in enumerate(zip(anchos, cabecera))]
    out.append("</w:tr>")
    for i, fila in enumerate(filas):
        out.append(tr)
        out += [celda(TC_IZQ if j == 0 else TC_DER, a, t, (i, j) in negritas) for j, (a, t) in enumerate(zip(anchos, fila))]
        out.append("</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


# ======================= TEXTOS NUEVOS =======================
RESUMEN = (
    "El uso inadecuado de casco y chaleco de seguridad se asocia con lesiones graves en construcción, y su "
    "verificación manual es intermitente y costosa. Se evaluó YOLO26n, variante nano de YOLO26, para detectar "
    "ambos equipos en imágenes de obra, como paso previo a verificar el cumplimiento. Una revisión sistemática "
    "en Scopus (158 registros, 75 estudios incluidos) situó el estudio en la literatura. Se unificaron "
    f"20{NB}944 imágenes de tres datasets públicos en dos clases (casco y chaleco) y se comprobó que la "
    "partición distribuida mezclaba copias aumentadas y escenas repetidas entre entrenamiento y prueba (82,8 % "
    "de las imágenes de prueba), por lo que se construyó una partición por grupos sin relaciones entre "
    "subconjuntos. Se comparó YOLO26n con YOLOv8n (línea base) y YOLO11n bajo el mismo protocolo, con cuatro "
    f"semillas por modelo. En la prueba (3{NB}142 imágenes), YOLO26n obtuvo un mAP50-95 de 0,505 ± 0,002, "
    "frente a 0,486 ± 0,001 de YOLOv8n (diferencia de 0,019; IC 95 % [0,014; 0,024]) y 0,493 ± 0,002 de "
    "YOLO11n, con 19 % menos parámetros que la línea base, y fue el primero en las cuatro semillas. La mejora "
    "se concentró en el chaleco (+0,029 de AP50-95). En el conteo por imagen los tres modelos no se "
    "distinguieron, y los resultados no permiten atribuir la mejora a un componente concreto de la arquitectura."
)

APORTES_VIEJO = ("Los aportes son (i) una comparación controlada de YOLO26n con dos versiones previas en la escala "
                 "nano sobre 20\u00a0944 imágenes; (ii) un análisis por clase que muestra si las mejoras alcanzan al "
                 "chaleco, la clase con menos datos; y (iii) un protocolo reproducible con datasets públicos.")
APORTES_NUEVO = ("Los aportes son (i) una comparación controlada de YOLO26n con dos versiones previas en la escala "
                 "nano sobre 20\u00a0944 imágenes, con cuatro semillas por modelo; (ii) un análisis por clase que muestra "
                 "si las mejoras alcanzan al chaleco, la clase con menos datos; (iii) una auditoría de la partición "
                 "pública, que revela copias y escenas repetidas entre entrenamiento y prueba, y una partición por "
                 "grupos sin esa fuga; y (iv) un protocolo reproducible con datasets públicos.")

DATOS = [
    "El corpus se construyó con tres conjuntos de datos públicos. «Personal Protective Equipment - Combined "
    f"Model», versión 8 [27], aporta 44{NB}002 imágenes con catorce clases de EPP; Construction-PPE [28], 1{NB}416 "
    f"imágenes y la mejor representación del chaleco; y CHV (Color Helmet and Vest) [8], 1{NB}330 imágenes "
    f"seleccionadas por sus autores de unas 10{NB}000. Se unificaron las etiquetas de las tres fuentes en dos "
    "clases, casco y chaleco. Se descartó un cuarto conjunto, Pictor-v3 [29]: su subconjunto público solo "
    f"distribuye las etiquetas de 774 imágenes, con 1{NB}646 instancias de casco frente a 42 de chaleco "
    "(39,2 : 1), un desbalance muy superior al de las otras fuentes (Tabla 1).",
    "Antes de entrenar se auditó la separación entre entrenamiento, validación y prueba. Las particiones "
    "distribuidas por las fuentes no eran independientes: «Combined Model» publica varias copias aumentadas de "
    "cada fotografía (recortes, reflejos, cambios de color) y reempaqueta imágenes de CHV, y esas copias "
    "quedaban repartidas entre los tres subconjuntos. Se consideró que dos imágenes estaban relacionadas si "
    "tenían el mismo resumen md5, si su hash perceptual (dHash) difería en 8 bits o menos con un error "
    "cuadrático medio de miniaturas no mayor que 0,1, o si la similitud coseno de sus descriptores ResNet50 "
    "preentrenados en ImageNet, tomando el máximo entre cada imagen y su reflejo horizontal, era de al menos "
    "0,88, umbral calibrado mediante inspección visual de pares por bandas de similitud. Con este criterio, "
    f"1{NB}797 de las 2{NB}171 imágenes de prueba originales (82,8 %) y 3{NB}000 de las 4{NB}044 de validación "
    "(74,2 %) tenían una copia, una copia aumentada o una fotografía de la misma escena en un subconjunto "
    "anterior.",
    "Por ello se construyó una partición nueva por grupos. Cada grupo es una componente conexa del grafo "
    f"formado por esas relaciones (6{NB}872 grupos; el mayor reúne 6{NB}697 imágenes encadenadas), y todas las "
    "imágenes de un grupo se asignan al mismo subconjunto. Los dos grupos de más de 300 imágenes se asignaron "
    "a entrenamiento; el resto se repartió con un procedimiento voraz seguido de búsqueda local que aproxima "
    "un 70/15/15 % en número de imágenes, instancias de cada clase y proporción de cada fuente. El resultado "
    f"tiene 14{NB}660 imágenes de entrenamiento, 3{NB}142 de validación y 3{NB}142 de prueba, con una razón "
    "casco:chaleco de 4,84 : 1 en los tres subconjuntos y cada fuente repartida en un 70/15/15 % (Tabla 1). Al "
    "recalcular las relaciones sobre la partición final no queda ninguna entre subconjuntos distintos. Como "
    "comprobación independiente se usó otro descriptor, DINOv2 ViT-S/14: la similitud máxima de cada imagen "
    "de prueba con entrenamiento y validación tiene una mediana de 0,675, y 105 imágenes de prueba (3,3 %) "
    "superan 0,82, en su mayoría copias muy aumentadas que el primer criterio no enlazó. Su efecto se acota "
    "con el análisis de sensibilidad de la sección 3.6.",
]

MODELOS = [
    "Se evaluó YOLO26n [24], la variante más ligera de YOLO26, y se comparó con YOLOv8n [31], elegido como "
    "línea base por su uso consolidado, y con YOLO11n [32], comparador directo de la generación inmediata "
    "anterior. Los tres modelos se ajustaron (fine-tuning) desde pesos preentrenados en COCO con un protocolo "
    "idéntico: 50 épocas, imágenes de 640 píxeles, lotes de 32 imágenes, detención temprana con paciencia de 15 "
    "épocas y aumento de datos predeterminado. El optimizador se dejó en modo automático; con más de "
    f"10{NB}000 iteraciones de entrenamiento la librería selecciona MuSGD con una tasa de aprendizaje inicial de "
    "0,01, y así se registró en los puntos de control de los tres modelos. Cada modelo se entrenó con cuatro "
    "semillas (42, 7, 123 y 2026), una ejecución por semilla, de modo que cada combinación de modelo y semilla "
    "comparte datos, hiperparámetros y hardware.",
    "Se usó una GPU NVIDIA Tesla T4 en Kaggle con Ultralytics 8.4.226, versión fijada para todas las "
    "ejecuciones, PyTorch 2.11.0, CUDA 13.0 y Python 3.13.16. El entrenamiento tomó en promedio 115,5, 116,0 y "
    "138,0 minutos por semilla para YOLOv8n, YOLO11n y YOLO26n, respectivamente, y las doce ejecuciones "
    "completaron las 50 épocas sin que llegara a activarse la detención temprana. Fijar la semilla no hace que "
    "el azar del entrenamiento sea equivalente entre arquitecturas; por eso las diferencias se estiman con "
    "varias semillas y se comparan de forma pareada, semilla a semilla, sobre el mismo conjunto de prueba.",
]

METRICAS = [
    "La métrica principal es el mAP50-95 de COCO, que promedia la precisión media sobre umbrales de "
    "solapamiento de 0,50 a 0,95 y penaliza tanto los errores de clasificación como la imprecisión de las "
    "cajas; se informa también el mAP50, habitual en los estudios incluidos. Ambas se desglosan por clase y por "
    "tamaño de objeto según los cortes de COCO (pequeño < 32² px², mediano < 96² px², grande ≥ 96² px², en la "
    "resolución original). Las predicciones se obtuvieron con confianza mínima 0,001, supresión de no máximos "
    "(NMS) con IoU 0,7 y un máximo de 300 cajas por imagen. YOLO26n se evaluó con su rama one-to-many seguida "
    "de NMS, el mismo posprocesado que los otros dos modelos; su modo de extremo a extremo sin NMS se informa "
    "solo como variante.",
    "Para el uso práctico se fijó un umbral de confianza τ en el conjunto de validación, nunca en el de prueba. "
    "Como no detectar un casco o un chaleco presente se consideró más costoso que una falsa alarma, τ es el "
    "valor que maximiza el F2 medio de las dos clases, que pondera la exhaustividad cuatro veces más que la "
    "precisión; también se evaluó un τ por clase y, como referencia, el umbral 0,25 que Ultralytics aplica por "
    "defecto. Una predicción cuenta como acierto si su IoU con una caja anotada libre de la misma clase es de "
    "al menos 0,5. Con τ se calculan la precisión, la exhaustividad y el F1 por clase, una matriz de confusión "
    "con la categoría «fondo» y el error absoluto medio del conteo por imagen, que compara el número de cajas "
    "predichas con el número de anotaciones y se contrasta con una línea base que predice siempre la mediana "
    "de objetos por imagen del entrenamiento.",
    "Cada métrica se resume con la media y la desviación estándar de las cuatro semillas. Las diferencias "
    "entre modelos se calculan semilla a semilla y su incertidumbre por el muestreo del conjunto de prueba se "
    "estima con un bootstrap pareado que remuestrea grupos completos de imágenes, no imágenes sueltas, porque "
    f"la prueba contiene copias aumentadas y fotos de una misma escena (1{NB}178 grupos; 1{NB}000 remuestreos "
    "con los mismos índices para todos los modelos y semillas; intervalo del 95 % por percentiles). Una "
    "diferencia se considera sostenida si conserva el signo en las cuatro semillas, supera la desviación entre "
    "semillas y su intervalo no incluye el cero.",
]

R_FUGA = (
    "Para cuantificar el efecto de la fuga se reevaluaron los modelos entrenados con la partición original "
    f"(semilla 42) sobre su prueba completa (2{NB}171 imágenes) y sobre el subconjunto estricto, sin ninguna "
    "relación detectada con entrenamiento o validación (374 imágenes, 837 cascos y 168 chalecos) (Tabla 2). "
    "Del conjunto completo al estricto, el mAP50 de YOLO26n bajó de 0,856 a 0,821 y su mAP50-95 de 0,531 a "
    "0,504, la mayor caída de los tres modelos. En el subconjunto estricto los tres modelos quedaron entre "
    "0,498 y 0,504 de mAP50-95, y la ventaja de YOLO26n sobre YOLOv8n se redujo de 0,010 a 0,003. Estas cifras "
    "proceden de una sola ejecución y de un subconjunto pequeño, por lo que no permiten ordenar los modelos, "
    "pero muestran que la ventaja medida con la partición original no se sostiene sin copias."
)
PIE_FUGA = (
    "Tabla 2. Pesos entrenados con la partición original (semilla 42) reevaluados sobre su prueba completa y "
    "sobre el subconjunto estricto: imágenes de prueba sin copia, copia aumentada ni escena compartida con "
    "entrenamiento o validación. Ultralytics 8.4.226, confianza 0,001, NMS con IoU 0,7; una sola ejecución por "
    "modelo."
)

R_COMP = (
    "La Tabla 3 resume el desempeño en la prueba por grupos. El mAP50-95 medio fue de 0,486 ± 0,001 para "
    "YOLOv8n, 0,493 ± 0,002 para YOLO11n y 0,505 ± 0,002 para YOLO26n. La diferencia pareada de YOLO26n frente "
    "a YOLOv8n fue de 0,019 (desviación entre semillas 0,003; positiva en las cuatro semillas; IC 95 % "
    "bootstrap [0,014; 0,024]) y frente a YOLO11n, de 0,012 (IC 95 % [0,008; 0,017]). YOLO26n fue el primero "
    "en mAP50-95 en las cuatro semillas, con un 19 % menos de parámetros que YOLOv8n, aunque su entrenamiento "
    "tomó unos 22 minutos más."
)
PIE_COMP = (
    f"Tabla 3. Desempeño en la prueba por grupos (3{NB}142 imágenes; 7{NB}155 cascos y 1{NB}477 chalecos): "
    "media ± desviación estándar de cuatro semillas (42, 7, 123 y 2026). YOLOv8n es la línea base, YOLO11n "
    "el comparador directo y YOLO26n el modelo propuesto. El macro-F1 y la exhaustividad del "
    "chaleco se calculan con el umbral τ elegido en validación. Parámetros del modelo de entrenamiento (antes "
    "de fusionar capas) y tiempo medio de entrenamiento (50 épocas, Tesla T4). En negrita, el mejor valor de "
    "cada columna (en parámetros y tiempo, el menor)."
)

R_CLASE = (
    "La Tabla 4 desglosa el AP50-95 por clase. Con YOLO26n, el chaleco obtuvo 0,488 frente a 0,522 del casco. "
    "La diferencia entre AP50 y AP50-95 fue mayor en el casco (0,894 − 0,522 = 0,372, frente a "
    "0,766 − 0,488 = 0,278 en el chaleco), lo que sugiere que en esa clase pesa más el error de localización "
    f"que el de detección. Por tamaño, los cascos pequeños (1{NB}590 instancias) obtuvieron 0,347 de AP50-95, "
    "frente a 0,542 de los medianos y 0,643 de los grandes; en el chaleco, 0,382 en los medianos y 0,550 en "
    "los grandes (los chalecos pequeños son solo 23 y su AP varía demasiado entre semillas para ordenar "
    "modelos). La diferencia YOLO26n − YOLOv8n en AP50-95 del chaleco fue de 0,029 (IC 95 % [0,020; 0,036]), "
    "frente a 0,009 en el casco: la mejora de YOLO26n se concentra en el chaleco."
)
PIE_CLASE = (
    "Tabla 4. AP50-95 por clase en la prueba por grupos (media de cuatro semillas). La brecha es la "
    "diferencia entre ambas clases y Δ la variación respecto a YOLOv8n. En negrita, el mejor valor de cada "
    "columna (en la brecha, el menor)."
)

R_UMBRAL = (
    "El umbral elegido en validación fue τ = 0,136 para YOLO26n (0,163 y 0,159 para YOLOv8n y YOLO11n; medias "
    "de cuatro semillas). Frente al umbral por defecto de 0,25, el macro-F1 en prueba pasó de 0,783 a 0,755, "
    "porque τ maximiza el F2 y no el F1, y la exhaustividad del chaleco subió de 0,756 a 0,821, con una "
    "precisión que bajó de 0,667 a 0,584. Con un umbral por clase (casco 0,174, chaleco 0,119), el macro-F1 "
    f"fue de 0,757. Con τ, 260 de los 1{NB}477 chalecos quedaron sin detectar (media de cuatro semillas; entre "
    "242 y 273) y entre 3 y 8 se confundieron con casco. La Figura 2 muestra las matrices de confusión de la "
    "semilla 42: en los tres modelos las falsas detecciones (fila «fondo») superan a las omisiones, lo "
    "esperable con un umbral que prioriza la exhaustividad. La Figura 3 ilustra un acierto y un fallo "
    "característico, un chaleco cortado por el borde de la imagen. En su modo de extremo a extremo sin NMS, "
    "YOLO26n obtuvo 0,498 ± 0,002 de mAP50-95, por debajo de 0,505 ± 0,002 con NMS en las cuatro semillas."
)
PIE_FIG2 = (
    "Figura 2. Matrices de confusión en la prueba por grupos (semilla 42) con el umbral τ elegido en "
    "validación para cada modelo. Filas: clase real; columnas: predicción; entre paréntesis, proporción por "
    "fila. La columna «fondo» son objetos anotados no detectados y la fila «fondo», detecciones sin anotación "
    "correspondiente (IoU < 0,5)."
)
PIE_FIG3 = (
    "Figura 3. Predicciones de YOLO26n (semilla 42, τ = 0,13) frente a la anotación de referencia en dos "
    "imágenes de prueba de CHV: (a-b) casco y chaleco detectados en ambos trabajadores; (c-d) chaleco anotado, "
    "cortado por el borde inferior, que el modelo no detecta."
)

R_CONTEO = (
    "Con el umbral τ, el error absoluto medio del conteo por imagen de YOLO26n fue de 0,674 cascos y 0,321 "
    "chalecos, con un sesgo de +0,541 y +0,191 (positivo indica sobreconteo), frente a 1,557 y 0,470 de la "
    "línea base que predice la mediana del entrenamiento. En el error de conteo los tres modelos no se "
    "distinguen de forma estable: ninguna diferencia de error entre pares mantiene el signo en las cuatro "
    "semillas."
)

R_SENS = (
    "Para acotar el efecto de las imágenes de prueba que aún se parecen a alguna de entrenamiento, se repitió "
    "la evaluación sobre el subconjunto «lejano» (similitud DINOv2 < 0,75 con entrenamiento y validación; "
    f"2{NB}554 imágenes, 5{NB}874 cascos y 1{NB}207 chalecos). El mAP50-95 medio fue de 0,477, 0,485 y 0,497 "
    "para YOLOv8n, YOLO11n y YOLO26n, frente a 0,486, 0,493 y 0,505 en la prueba completa: los tres modelos "
    "bajan unas 0,008 y el orden se mantiene (YOLO26n > YOLO11n > YOLOv8n). La diferencia YOLO26n − YOLOv8n en "
    "el subconjunto lejano fue de 0,020 (IC 95 % [0,015; 0,026]), y frente a YOLO11n, de 0,012 (IC 95 % "
    "[0,007; 0,017])."
)

D1 = (
    "Con cuatro semillas y una prueba sin fuga, YOLO26n mantiene una ventaja de 0,019 en mAP50-95 sobre la "
    "línea base (IC 95 % [0,014; 0,024]) con un 19 % menos de parámetros, y de 0,012 sobre YOLO11n (IC 95 % "
    "[0,008; 0,017]); fue el primero en las cuatro semillas, y la diferencia supera con holgura la variación "
    "entre ellas. Esta ventaja no es menor que la medida con la partición original (0,0107), pero las dos no "
    "son comparables directamente: aquella procedía de una sola ejecución con otro entrenamiento y otra "
    "prueba, y en su subconjunto estricto se reducía a 0,003. La mejora se concentra en el chaleco: 0,029 de "
    "AP50-95 sobre YOLOv8n (IC 95 % [0,020; 0,036]) y 0,021 sobre YOLO11n (IC 95 % [0,013; 0,029]), frente a "
    "0,009 y 0,003 en el casco. Como se compararon generaciones completas, sin un estudio de ablación, no es "
    "posible atribuir la ganancia a un componente concreto de YOLO26."
)
D2 = (
    "Las diferencias entre modelos son del orden de una centésima de mAP50-95 y deben interpretarse en su "
    "contexto. Entre los estudios incluidos, [21] compara cuatro modificaciones de YOLO11n sobre un dataset de "
    "EPP y halla un mAP50 de 0,936 a 0,968 en todas las variantes, diferencias que sus autores consideran "
    "comparables. Además, los valores de desempeño reportados por los estudios incluidos van de 70,9 % [12] a "
    "97,1 % [14] según el dataset, las clases y la partición, por lo que las cifras absolutas de este trabajo "
    "no son directamente comparables con ellos; la comparación más útil es la diferencia entre modelos "
    "evaluados bajo un mismo protocolo. La auditoría de la partición refuerza esa cautela: las particiones "
    "públicas de conjuntos reempaquetados no garantizan la separación entre entrenamiento y prueba. En este "
    "corpus, más de cuatro de cada cinco imágenes de prueba originales tenían una copia o una escena "
    "compartida en entrenamiento o validación, y la ventaja aparente del modelo propuesto se reducía al "
    "quitarlas (Tabla 2). Recomendamos auditar la partición por contenido antes de comparar arquitecturas "
    "cuyas diferencias son de este orden."
)
D3 = (
    "El chaleco sigue siendo la clase con menor desempeño: con YOLO26n obtiene 0,488 de AP50-95 frente a "
    "0,522 del casco (0,766 frente a 0,894 de AP50), coherente con el desbalance de 4,84 : 1 del corpus. La "
    "detección también se ve dificultada por la escala reducida del casco (su tamaño mediano abarca entre el "
    "0,45 % y el 1,2 % de la imagen) y la oclusión entre operarios. Con el umbral de operación, las omisiones "
    f"no son despreciables: unos 260 de los 1{NB}477 chalecos de prueba (18 %) quedan sin detectar con "
    "YOLO26n. El umbral por defecto de 0,25 tampoco es neutro: con τ elegido en validación por F2, la "
    "exhaustividad del chaleco pasó de 0,756 a 0,821 a costa de la precisión (de 0,667 a 0,584). Elegir el "
    "umbral según el coste de cada error es una decisión de uso que debe fijarse con datos de validación; en "
    "una futura supervisión, una falsa detección de equipo podría dar una impresión errónea de cumplimiento, "
    "por lo que la exhaustividad no basta sin evaluar también las falsas alarmas y la ausencia de EPP."
)
D4 = (
    "El estudio presenta varias limitaciones. En cuanto a la validez interna, la partición por grupos elimina "
    "las relaciones detectadas por los criterios de copia y de escena, pero no garantiza la independencia: un "
    "descriptor distinto (DINOv2) aún sitúa el 3,3 % de las imágenes de prueba por encima de 0,82 de similitud "
    "con el entrenamiento, y ese residuo se trató con un análisis de sensibilidad posterior, no con una nueva "
    f"partición. Además, la prueba contiene grupos de imágenes casi iguales entre sí (3{NB}142 imágenes en "
    f"1{NB}178 grupos), de modo que sus imágenes no son independientes; por eso el bootstrap remuestrea grupos "
    "completos. Aun así, fotos distintas de una misma sesión pueden caer en grupos distintos, y el intervalo "
    f"puede ser algo estrecho. Los dos grupos más grandes (7{NB}603 imágenes) se asignaron obligatoriamente a "
    "entrenamiento, lo que puede hacer que la prueba represente peor ese tipo de escenas. Cuatro semillas "
    "permiten estimar la variabilidad de forma gruesa (tres grados de libertad) y las comparaciones abarcan "
    "varias métricas sin corrección por comparaciones múltiples. En cuanto a la validez de constructo, el "
    "conteo se compara con las anotaciones, que hacen de conteo manual, sin un recuento independiente, y el "
    "mAP no mide directamente el cumplimiento, porque solo se modelan dos clases positivas y no la ausencia de "
    "equipo, cuyas etiquetas eran dispares entre las fuentes. En cuanto a la validez externa, la prueba está "
    f"dominada por una fuente (2{NB}778 de 3{NB}142 imágenes), las tres fuentes tienen criterios de anotación "
    "heterogéneos, dos de ellas sin revisión por pares, el redimensionamiento cuadrado deforma las imágenes "
    "con otras relaciones de aspecto, solo se evaluó la escala nano y no se evaluó video ni generalización a "
    "una fuente no vista. Por último, la revisión usó una sola base de datos, 51 exclusiones no se reabrieron "
    "con el texto completo y 22 estudios (15 % de los 148 cribados) no pudieron recuperarse."
)
D5 = (
    "En una partición sin relaciones entre entrenamiento y prueba y con cuatro semillas por modelo, YOLO26n "
    "supera a YOLOv8n en 0,019 de mAP50-95 (IC 95 % [0,014; 0,024]) y a YOLO11n en 0,012 (IC 95 % "
    "[0,008; 0,017]) con un 19 % menos de parámetros que la línea base, y la mejora se concentra en el chaleco. "
    "La brecha entre casco y chaleco (0,034 de AP50-95 con YOLO26n: 0,522 frente a 0,488) sigue siendo el "
    "principal obstáculo, y la auditoría muestra que, sin una partición por grupos, la comparación habría "
    "descansado en un conjunto de prueba con más del 80 % de copias o escenas repetidas. Como trabajo futuro se "
    "propone evaluar la generalización reservando una fuente completa para la prueba, medir el conteo con "
    "seguimiento de identidades en video, analizar por qué la inferencia de extremo a extremo sin NMS queda "
    "por debajo de la evaluación con NMS e incorporar etiquetas de ausencia de EPP para auditar el "
    "cumplimiento."
)
IA = (
    "Durante la preparación de este trabajo, el equipo utilizó el asistente Claude (Anthropic), en modo "
    "Cowork, entre octubre y diciembre de 2026, para ejecutar y documentar la revisión sistemática en Scopus, "
    "verificar los metadatos de las referencias, generar código para el experimento y apoyar la auditoría de "
    "la partición, la construcción de la partición por grupos y el análisis de las cuatro semillas."
)

# ======================= TABLAS NUEVAS =======================
fuga = {  # evaluacion_fuga/resultados_paso1.csv (mAP50, mAP50-95, AP50 casco, AP50 chaleco)
    ("Completa (2 171)", "yolov8n"): (0.8381, 0.5212, 0.9129, 0.7633),
    ("Completa (2 171)", "yolo11n"): (0.8441, 0.5218, 0.9142, 0.7739),
    ("Completa (2 171)", "yolo26n"): (0.8555, 0.5314, 0.9208, 0.7902),
    ("Estricta (374)", "yolov8n"): (0.8120, 0.5008, 0.8683, 0.7556),
    ("Estricta (374)", "yolo11n"): (0.8144, 0.4977, 0.8687, 0.7600),
    ("Estricta (374)", "yolo26n"): (0.8213, 0.5042, 0.8746, 0.7681),
}
filas = [[conj if m == "yolov8n" else "", NOMBRE[m]] + [c3(v) for v in vals] for (conj, m), vals in fuga.items()]
TBL_FUGA = tabla([1700, 1215, 1540, 1540, 1540, 1540],
                 ["Prueba (imágenes)", "Modelo", "mAP50", "mAP50-95", "AP50 casco", "AP50 chaleco"], filas)

papel = {"yolov8n": "Línea base", "yolo11n": "Comparador directo", "yolo26n": "Modelo propuesto"}
param = {"yolov8n": "3 138 246", "yolo11n": "2 605 126", "yolo26n": "2 534 372"}
tiempo = {"yolov8n": "115,5", "yolo11n": "116,0", "yolo26n": "138,0"}
filas, neg = [], set()
for i, m in enumerate(M):
    filas.append([NOMBRE[m], ms(m, "mAP50"), ms(m, "mAP50-95"), ms(m, "macroF1_tau"),
                  ms(m, "R_chaleco_tau"), param[m], tiempo[m]])
for j, k in [(1, "mAP50"), (2, "mAP50-95"), (3, "macroF1_tau"), (4, "R_chaleco_tau")]:
    neg.add((max(range(3), key=lambda i: T[(M[i], k)][0]), j))
neg |= {(2, 5), (0, 6)}
TBL_COMP = tabla([1100, 1300, 1300, 1300, 1450, 1425, 1200],
                 ["Modelo", "mAP50", "mAP50-95", "macro-F1 (τ)", "Exhaustividad chaleco (τ)", "Parámetros",
                  "Tiempo (min)"], filas, neg)

cas = {m: T[(m, "AP50-95_casco")][0] for m in M}
cha = {m: T[(m, "AP50-95_chaleco")][0] for m in M}
filas, neg = [], set()
for m in M:
    filas.append([NOMBRE[m], c3(cas[m]), c3(cha[m]), c3(cas[m] - cha[m]),
                  "-" if m == "yolov8n" else sg(cas[m] - cas["yolov8n"]),
                  "-" if m == "yolov8n" else sg(cha[m] - cha["yolov8n"])])
neg |= {(M.index(max(M, key=cas.get)), 1), (M.index(max(M, key=cha.get)), 2),
        (M.index(min(M, key=lambda m: cas[m] - cha[m])), 3), (2, 4), (2, 5)}
TBL_CLASE_N = tabla([1305, 1500, 1500, 1870, 1450, 1450],
                    ["Modelo", "AP50-95 casco", "AP50-95 chaleco", "Brecha (casco − chaleco)", "Δ casco",
                     "Δ chaleco"], filas, neg)

# ======================= ENSAMBLE =======================
N = list(E)
N[idx("El uso inadecuado")] = parrafo(E[idx("El uso inadecuado")], RESUMEN)
i = idx("El objetivo de este trabajo")
N[i] = cambiar_texto(E[i], APORTES_VIEJO, APORTES_NUEVO)
i = idx("2.2 Conjuntos de datos"); N[i] = cambiar_texto(E[i], "2.2 Conjuntos de datos", "2.2 Conjuntos de datos y partición")
i = idx("El corpus se construyó"); N[i] = "".join(parrafo(P_CUERPO, t) for t in DATOS)
# Tabla 1: última columna y pie
i = idx("Conjunto" + NB + "de" + NB + "datos")
t1 = E[i]
t1 = t1.replace("Entren. / valid. / prueba<", "Entren. / valid. / prueba (por grupos)<")
for v, n in [(f"12795{NB}/{NB}3800{NB}/{NB}1926", f"12{NB}964{NB}/{NB}2{NB}779{NB}/{NB}2{NB}778"),
             (f"886{NB}/{NB}113{NB}/{NB}114", f"779{NB}/{NB}167{NB}/{NB}167"),
             (f"1048{NB}/{NB}131{NB}/{NB}131", f"917{NB}/{NB}196{NB}/{NB}197"),
             (f"14729{NB}/{NB}4044{NB}/{NB}2171", f"14{NB}660{NB}/{NB}3{NB}142{NB}/{NB}3{NB}142")]:
    assert t1.count(v) == 1, v
    t1 = t1.replace(v, n)
for v, n in [("Entren. / valid. / prueba", "Entren. / valid. / prueba (por grupos)"),
             ("12795 / 3800 / 1926", "12 964 / 2 779 / 2 778"),
             ("886 / 113 / 114", "779 / 167 / 167"),
             ("1048 / 131 / 131", "917 / 196 / 197"),
             ("14729 / 4044 / 2171", "14 660 / 3 142 / 3 142")]:
    pass
N[i] = t1
i = idx("Tabla 1. Conjuntos de datos")
N[i] = cambiar_texto(E[i], "medido sobre las etiquetas de su subconjunto público.",
                     "medido sobre las etiquetas de su subconjunto público. La última columna es la partición por "
                     "grupos descrita en el texto, no la original de cada fuente.")
i = idx("En PPE Combined Model")
N[i] = cambiar_texto(E[i], "la evaluación utiliza los pesos best.pt de cada modelo sobre la partición de prueba.",
                     "la evaluación utiliza los pesos best.pt de cada modelo y semilla sobre la prueba de la "
                     "partición por grupos (sección 2.2).")
i = idx("Se evaluó YOLO26n [24]"); N[i] = "".join(parrafo(P_CUERPO, t) for t in MODELOS)
N[idx("Se usó una GPU NVIDIA")] = ""
i = idx("2.5 Métricas de evaluación"); N[i] = cambiar_texto(E[i], "2.5 Métricas de evaluación", "2.5 Métricas y protocolo de evaluación")
i = idx("La métrica principal es"); N[i] = "".join(parrafo(P_CUERPO, t) for t in METRICAS)

# Resultados: se reconstruye el tramo entre «3. Resultados» y «4. Discusión»
i3, i4 = idx("3. Resultados"), idx("4. Discusión")
fig2 = [e for e in E[i3:i4] if 'r:embed="rId9"' in e][0]
fig2_pie = E[idx("Figura 2. Matrices")]
fig3 = E[idx("Figura 3. Predicciones")]
fig3_txt = texto(fig3)
fig3 = re.sub(r"<w:r>(?:(?!<w:r>).)*?<w:t(?: [^>]*)?>[^<]*</w:t></w:r>", "", fig3, flags=re.S)  # quita runs de texto
assert 'r:embed="rId10"' in fig3 and texto(fig3) == "", texto(fig3)
RPR_PIE = re.findall(r"<w:r><w:rPr>(.*?)</w:rPr>", fig2_pie, re.S)


def pie_fig(txt):
    etiqueta, resto = txt.split(". ", 1)
    return (f'<w:r><w:rPr>{RPR_PIE[0]}</w:rPr><w:t xml:space="preserve">{escape(etiqueta)}.</w:t></w:r>'
            f'<w:r><w:rPr>{RPR_PIE[1]}</w:rPr><w:t xml:space="preserve"> {escape(resto)}</w:t></w:r>')


fig3 = fig3.replace("</w:p>", pie_fig(PIE_FIG3) + "</w:p>")
fig2_pie_nuevo = re.sub(r"<w:r>.*</w:r>", lambda _m: pie_fig(PIE_FIG2), fig2_pie, flags=re.S)
h2 = lambda t: parrafo(P_H2, t)
cuerpo_p = lambda t: parrafo(P_CUERPO, t)
pie_t = lambda t: parrafo(P_PIE_TABLA, t)
RES = [E[i3],
       h2("3.1 Fuga en la partición original"), cuerpo_p(R_FUGA), TBL_FUGA, pie_t(PIE_FUGA),
       h2("3.2 Comparación con cuatro semillas"), cuerpo_p(R_COMP), TBL_COMP, pie_t(PIE_COMP),
       h2("3.3 Desempeño por clase y por tamaño"), cuerpo_p(R_CLASE), TBL_CLASE_N, pie_t(PIE_CLASE),
       h2("3.4 Umbral de operación y errores"), cuerpo_p(R_UMBRAL), fig2, fig2_pie_nuevo, fig3,
       h2("3.5 Conteo por imagen"), cuerpo_p(R_CONTEO),
       h2("3.6 Sensibilidad a la similitud con el entrenamiento"), cuerpo_p(R_SENS)]
for k in range(i3, i4):
    N[k] = ""
N[i3] = "".join(RES)

for pref, txt in [("La mejora de 0,0107", D1), ("La ventaja observada es pequeña", D2),
                  ("El chaleco sigue siendo", D3), ("El estudio presenta varias", D4),
                  ("En las condiciones evaluadas", D5), ("Durante la preparación", IA)]:
    i = idx(pref); N[i] = parrafo(E[i], txt)

nuevo = cab + "".join(N) + pie

# ---------- imágenes: reemplazo y proporción ----------
from PIL import Image


def ajustar(xml, rid, png, destino, ancho=None):
    shutil.copy(png, D / "word/media" / destino)
    w, h = Image.open(png).size
    p = xml.index(f'r:embed="{rid}"'); s = xml.rindex("<w:drawing>", 0, p); e = xml.index("</w:drawing>", p)
    dr = xml[s:e]
    cx = ancho or int(re.search(r'<wp:extent cx="(\d+)"', dr).group(1))
    cy = round(cx * h / w)
    dr2 = re.sub(r'<wp:extent cx="\d+" cy="\d+"', f'<wp:extent cx="{cx}" cy="{cy}"', dr)
    dr2 = re.sub(r'<a:ext cx="\d+" cy="\d+"', f'<a:ext cx="{cx}" cy="{cy}"', dr2)
    dr2 = re.sub(r'<a:srcRect[^>]*/>', '<a:srcRect/>', dr2)
    return xml[:s] + dr2 + xml[e:]


nuevo = ajustar(nuevo, "rId9", FIG2, "image2.png")
nuevo = ajustar(nuevo, "rId10", FIG3, "image3.png", ancho=5757545)
assert "{{" not in nuevo
doc.write_text(nuevo, encoding="utf-8")
print("ok", len(nuevo))
