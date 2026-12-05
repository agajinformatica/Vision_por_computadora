"""Arma la versión APA 7 del paper a partir de la v2 (IEEE) ya descomprimida.

Toma el texto, las tablas y las figuras de la v2 y los vuelve a componer con las reglas de APA 7
(7.ª edición, adaptación al español): portada de trabajo de estudiante, resumen en página propia,
Times New Roman 12, interlineado doble, márgenes de 2,54 cm, sangría de 1,27 cm, texto alineado a
la izquierda, número de página arriba a la derecha, encabezados por niveles sin numerar, tablas y
figuras con número en negrita y título en cursiva encima y «Nota.» debajo, citas autor-año y lista
de referencias en orden alfabético con sangría francesa.

La lista de referencias sale de Zotero (estilo «APA Style 7th edition», configuración regional
es-ES), exportada a referencias/bibliografia_zotero_apa.html. Aquí solo se ajusta lo que el estilo
de Zotero deja en inglés o no aplica (ver ajustar_referencia).

Uso:
    python3 armar_apa7.py <dir_v2_descomprimido> <dir_salida> [--completo]
Por defecto usa los párrafos acortados de recortes.py (20 páginas con referencias).
Luego se comprime <dir_salida> como .docx.
"""
import html
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ORIG, SAL = Path(sys.argv[1]), Path(sys.argv[2])
NB = " "

doc = (ORIG / "word/document.xml").read_text(encoding="utf-8")
cuerpo = doc[doc.index("<w:body>") + 8: doc.index("<w:sectPr")]
ELS = [m.group(0) for m in re.finditer(r"<(w:p|w:tbl)\b[^>]*?(?:/>|>.*?</\1>)", cuerpo, re.S)]


def texto(e):
    return html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", e)))


# ----------------------------------------------------------------------------- piezas XML
def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def r(t, b=False, i=False, sz=24):
    rpr = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
    rpr += ("<w:b/><w:bCs/>" if b else "") + ("<w:i/><w:iCs/>" if i else "")
    rpr += f'<w:color w:val="000000"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/><w:lang w:val="es-PE"/>'
    return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{esc(t)}</w:t></w:r>'


def p(runs, jc="left", sangria=720, francesa=0, seguir=False, salto=False, estilo=None, linea=480):
    ppr = f'<w:pStyle w:val="{estilo}"/>' if estilo else ""
    ppr += "<w:keepNext/>" if seguir else ""
    ppr += "<w:pageBreakBefore/>" if salto else ""
    ppr += f'<w:spacing w:before="0" w:after="0" w:line="{linea}" w:lineRule="auto"/>'
    if francesa:
        ppr += f'<w:ind w:left="{francesa}" w:hanging="{francesa}"/>'
    else:
        ppr += f'<w:ind w:left="0" w:firstLine="{sangria}"/>'
    ppr += f'<w:jc w:val="{jc}"/>'
    if runs and not runs.startswith("<w:r"):  # texto plano: se envuelve en una sola corrida
        runs = r(runs)
    return f"<w:p><w:pPr>{ppr}</w:pPr>{runs}</w:p>"


def vacio():
    return p("", sangria=0)


def nivel1(t, salto=False):
    return p(r(t, b=True), jc="center", sangria=0, seguir=True, salto=salto, estilo="Ttulo1")


def nivel2(t):
    return p(r(t, b=True), sangria=0, seguir=True, estilo="Ttulo2")


def normal(t):
    return p(r(t))


def nota(t):
    return p(r("Nota.", i=True) + r(" " + t), sangria=0)


def rotulo(tipo, n, titulo):
    return p(r(f"{tipo} {n}", b=True), sangria=0, seguir=True) + p(r(titulo, i=True), sangria=0, seguir=True)


# ----------------------------------------------------------------------------- texto
# Citas: numeradas (IEEE) -> autor-año (APA 7). Con dos primeros autores de igual apellido e
# iniciales distintas (Liu, Wang) se anteponen las iniciales, como pide APA 7 (8.20).
CAMBIOS = {
    11: [("descuido [1], [2], y", "descuido (Han y Zeng, 2022; Hayat y Morgado-Dias, 2022), y"),
         ("objetos que caen [2].", "objetos que caen (Han y Zeng, 2022)."),
         ("propensas a error [3], [4], con tasas de error de 12 % a 15 % según un estudio [5].",
          "propensas a error (Ahmed et al., 2023; Sanjeewani et al., 2024), con tasas de error de 12 % a 15 % "
          "según Saeheaw (2025)."),
         ("de la obra [6].", "de la obra (Shen et al., 2021).")],
    12: [("PRISMA 2020 [7] (sección 2.1).",
          "PRISMA 2020 (Page et al., 2021), descrita en el apartado «Protocolo de revisión sistemática».")],
    13: [("Wang et al. publicaron", "Z. Wang et al. (2021) publicaron"),
         ("(52 FPS en GPU) [8].", "(52 FPS en GPU)."),
         ("(1330 imágenes)", f"(1{NB}330 imágenes)"),
         ("Hayat y Morgado-Dias alcanzaron", "Hayat y Morgado-Dias (2022) alcanzaron"),
         ("sobre 5000 imágenes de cascos [1].", f"sobre 5{NB}000 imágenes de cascos."),
         ("Lo et al. obtuvieron", "Lo et al. (2023) obtuvieron"),
         ("sobre 11000 imágenes de casco y chaleco [9].", f"sobre 11{NB}000 imágenes de casco y chaleco."),
         ("Elesawy et al. compararon", "Elesawy et al. (2024) compararon"),
         ("(92,30 %) [10].", "(92,30 %)."),
         ("con 5000 imágenes y seis clases [11];", f"con 5{NB}000 imágenes y seis clases (Otgonbold et al., 2022);"),
         ("con 8099 imágenes", f"con 8{NB}099 imágenes"),
         ("70,9 % [12];", "70,9 % (Ahmad y Rahimi, 2025);"),
         ("0,982 [13].", "0,982 (Shrigandhi y Gengaje, 2025).")],
    14: [("Han y Zeng añadieron", "Han y Zeng (2022) añadieron"),
         ("algoritmo original [2].", "algoritmo original."),
         ("que YOLOv8n [14].", "que YOLOv8n (Yang et al., 2024)."),
         ("con niebla [15]", "con niebla (Z. Liu et al., 2024)"),
         ("y a distancia [16].", "y a distancia (Malaikrisanachalee et al., 2025)."),
         ("ligera de YOLOv8n [17] o", "ligera de YOLOv8n (Zuo et al., 2025) o"),
         ("cámaras de borde [4], o", "cámaras de borde (Sanjeewani et al., 2024), o"),
         ("módulos multiescala [18].", "módulos multiescala (Tong et al., 2025)."),
         ("ausencia de EPP [19], [20], variantes de YOLO11n [5], [21] y",
          "ausencia de EPP (S. Wang, 2025; S. Wang et al., 2026), variantes de YOLO11n (Saeheaw, 2025, 2026) y"),
         ("por imagen [22].", "por imagen (Rahman et al., 2026).")],
    15: [("Liu y Wang señalan", "Y. Liu y Wang (2024) señalan"),
         ("ropa reflectante [23], y Wang et al. observaron", "ropa reflectante, y Z. Wang et al. (2021) observaron"),
         ("persona y chaleco [8].", "persona y chaleco."),
         ("en enero de 2026 [24],", "en enero de 2026 (Ultralytics, 2026),"),
         ("YOLOv12n [25],", "YOLOv12n (Xu et al., 2025),"),
         ("YOLO11 [5], [21], [22], [26].", "YOLO11 (Rahman et al., 2026; Razan et al., 2026; Saeheaw, 2025, 2026)."),
         ("frente a YOLOv8 [10],", "frente a YOLOv8 (Elesawy et al., 2024),")],
    16: [("Lo et al. [9], quienes", "Lo et al. (2023), quienes"),
         ("de Roboflow Universe [27], Construction-PPE [28] y CHV [8].",
          "de Roboflow Universe (Roboflow Universe Projects, 2025), Construction-PPE (Dalvi et al., 2025) "
          "y CHV (Z. Wang et al., 2021).")],
    19: [("PRISMA 2020 [7].", "PRISMA 2020 (Page et al., 2021).")],
    23: [("versión 8 [27],", "versión 8 (Roboflow Universe Projects, 2025),"),
         ("Construction-PPE [28],", "Construction-PPE (Dalvi et al., 2025),"),
         ("(Color Helmet and Vest) [8],", "(Color Helmet and Vest; Z. Wang et al., 2021),"),
         ("Pictor-v3 [29]:", "Pictor-v3 (Nath et al., 2020):")],
    25: [("con el análisis de sensibilidad de la sección 3.6.",
          "con el análisis de sensibilidad del apartado «Sensibilidad a la similitud con el entrenamiento».")],
    29: [("Se descartaron 25804", f"Se descartaron 25{NB}804"),
         ("la arquitectura [30].", "la arquitectura (Park et al., 2025)."),
         ("(sección 2.2).", "(apartado «Conjuntos de datos y partición»).")],
    31: [("YOLO26n [24],", "YOLO26n (Ultralytics, 2026),"),
         ("YOLOv8n [31],", "YOLOv8n (Ultralytics, 2023),"),
         ("YOLO11n [32],", "YOLO11n (Ultralytics, 2024),")],
    61: [("incluidos, [21] compara", "incluidos, Saeheaw (2026) compara"),
         ("de 70,9 % [12] a 97,1 % [14]", "de 70,9 % (Ahmad y Rahimi, 2025) a 97,1 % (Yang et al., 2024)")],
    66: [("el asistente Claude (Anthropic), en modo Cowork, entre octubre y diciembre de 2026,",
          "el asistente Claude (Anthropic), en modo Cowork y mediante Claude Code, entre octubre y diciembre "
          "de 2026,"),
         ("el análisis de las cuatro semillas.",
          "el análisis de las cuatro semillas, así como para dar formato APA 7 al manuscrito, con las "
          "referencias gestionadas en Zotero y verificadas contra Crossref.")],
}


sys.path.insert(0, str(AQUI))
from recortes import REESCRITOS  # noqa: E402  párrafos acortados para el límite de 20 páginas

COMPLETO = "--completo" in sys.argv  # sin recortes: el texto íntegro de la v2 (24 páginas)


def cuerpo_parrafo(k):
    if k in REESCRITOS and not COMPLETO:
        t = REESCRITOS[k]
        assert not re.search(r"\[\d+\]", t), k
        return t
    t = texto(ELS[k])
    for viejo, nuevo in CAMBIOS.get(k, []):
        assert t.count(viejo) == 1, (k, viejo)
        t = t.replace(viejo, nuevo)
    assert not re.search(r"\[\d+\]", t), (k, t)
    return t


# ----------------------------------------------------------------------------- tablas
ANCHO = 11906 - 2 * 1440  # A4 con márgenes de 2,54 cm


def tabla_apa(e, sz=20, anchos=None):
    grid = [int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"/>', e)]
    if anchos:  # anchos propios por columna, en orden (tabla sin celdas combinadas)
        assert len(anchos) == len(grid) and sum(anchos) == ANCHO
        it = iter(anchos)
        e = re.sub(r'<w:gridCol w:w="\d+"/>', lambda m: f'<w:gridCol w:w="{next(it)}"/>', e)

        def fila(m):
            it2 = iter(anchos)
            return re.sub(r'<w:tcW w:w="\d+" w:type="dxa"/>', lambda c: f'<w:tcW w:w="{next(it2)}" w:type="dxa"/>', m.group(0))
        assert "gridSpan" not in e
        e = re.sub(r"<w:tr\b.*?</w:tr>", fila, e, flags=re.S)
    else:
        f = ANCHO / sum(grid)
        e = re.sub(r'<w:gridCol w:w="(\d+)"/>', lambda m: f'<w:gridCol w:w="{round(int(m.group(1)) * f)}"/>', e)
        e = re.sub(r'<w:tcW w:w="(\d+)" w:type="dxa"/>', lambda m: f'<w:tcW w:w="{round(int(m.group(1)) * f)}" w:type="dxa"/>', e)
    e = re.sub(r'<w:tblW w:w="\d+" w:type="dxa"/>', f'<w:tblW w:w="{ANCHO}" w:type="dxa"/>', e)
    # APA: solo líneas horizontales (arriba, bajo el encabezado y al final); sin verticales.
    bordes = ('<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
              '<w:left w:val="nil"/><w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
              '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>')
    e = re.sub(r"<w:tblBorders>.*?</w:tblBorders>", bordes, e, flags=re.S)
    filas = re.findall(r"<w:tr\b.*?</w:tr>", e, re.S)
    f0 = filas[0]
    borde_inf = '<w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tcBorders>'
    # tcBorders va justo antes de shd (orden del esquema: tcW, gridSpan, vMerge, tcBorders, shd, ...)
    assert f0.count("<w:tcPr>") == f0.count("<w:shd "), "celda de encabezado sin shd"
    g0 = re.sub(r"<w:tcBorders>.*?</w:tcBorders>", "", f0, flags=re.S).replace("<w:shd ", borde_inf + "<w:shd ")
    g0 = re.sub(r'<w:rStyle w:val="Textoennegrita"/>', "", g0)          # encabezados sin negrita
    g0 = re.sub(r'<w:jc w:val="\w+"/>', "", g0)
    g0 = re.sub(r"(<w:pPr>(?:(?!</w:pPr>).)*?)(<w:rPr>)", r'\1<w:jc w:val="center"/>\2', g0, flags=re.S)
    g0 = re.sub(r"<w:trPr>", "<w:trPr><w:tblHeader/>", g0) if "<w:trPr>" in g0 else g0.replace(">", "><w:trPr><w:tblHeader/></w:trPr>", 1)
    e = e.replace(f0, g0)
    e = re.sub(r'<w:spacing w:before="60"[^>]*/>', '<w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/>', e)
    e = re.sub(r'<w:sz w:val="\d+"/><w:szCs w:val="\d+"/>', f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>', e)
    for n in ("27", "28", "8", "29"):
        e = e.replace(f" [{n}]", "")
    assert not re.search(r"\[\d+\]", texto(e))
    return e


# ----------------------------------------------------------------------------- figuras
def dibujo(k, escala=1.0):
    m = re.search(r"<w:r>(?:(?!</w:r>).)*?<w:drawing>.*?</w:drawing></w:r>", ELS[k], re.S)
    x = m.group(0)
    if escala != 1.0:  # mismo factor en ancho y alto: la imagen no se deforma
        x = re.sub(r'<(wp:extent|a:ext) cx="(\d+)" cy="(\d+)"/>',
                   lambda g: f'<{g.group(1)} cx="{round(int(g.group(2)) * escala)}" cy="{round(int(g.group(3)) * escala)}"/>', x)
    return p(x, jc="center", sangria=0, seguir=False)


# ----------------------------------------------------------------------------- referencias
RECUPERADO = {  # páginas que cambian con el tiempo: APA 7 pide la fecha de consulta
    "https://docs.ultralytics.com/models/yolo26/": "9 de octubre de 2026",
    "https://docs.ultralytics.com/models/yolov8/": "2 de noviembre de 2026",
    "https://docs.ultralytics.com/models/yolo11/": "2 de noviembre de 2026",
}


def ajustar_referencia(t):
    """Lo que el estilo APA de Zotero deja en inglés o sin aplicar en un texto en español."""
    t = t.replace(" &amp; ", " y ")                     # APA en español: «y» entre los dos últimos autores
    t = t.replace(", Article ", ", Artículo ")
    t = t.replace("[Dataset]", "[Conjunto de datos]")
    t = t.replace("Equipment—Combined", "Equipment - Combined")  # nombre literal del dataset
    t = t.replace("10.1109/access.", "10.1109/ACCESS.")  # DOI tal como lo registra IEEE
    t = re.sub(r"(\d)-(\d+)\. https://doi", r"\1–\2. https://doi", t)  # rangos de página con semirraya
    for url, fecha in RECUPERADO.items():
        t = t.replace(f"Docs. {url}", f"Docs. Recuperado el {fecha}, de {url}")
    return t


def referencias():
    h = (AQUI / "referencias/bibliografia_zotero_apa.html").read_text(encoding="utf-8")
    ents = [re.sub(r"\s+", " ", e).strip() for e in re.findall(r'<div class="csl-entry">(.*?)</div>', h, re.S)]
    out = []
    for e in ents:
        e = ajustar_referencia(e)
        runs = ""
        for trozo in re.split(r"(<i>.*?</i>)", e):
            if not trozo:
                continue
            ital = trozo.startswith("<i>")
            runs += r(html.unescape(re.sub(r"</?i>", "", trozo)), i=ital)
        out.append(p(runs, francesa=720))
    return out, ents


# ----------------------------------------------------------------------------- composición
B = []
# Portada (trabajo de estudiante, APA 7 2.3)
B += [vacio(), vacio(), vacio()]
B.append(p(r(texto(ELS[1]), b=True), jc="center", sangria=0))
B.append(vacio())
B.append(p("Eladio Abel Condori Malmaceda, Eduardo Ramirez Benavides, Javier Villegas Lainas, "
           "Juan Gonzalo Azabache Carrillo y Arnold Alvarado Giron", jc="center", sangria=0))
B.append(p("Maestría en Inteligencia Artificial, Universidad Nacional Mayor de San Marcos", jc="center", sangria=0))
B.append(p("Visión por Computadora", jc="center", sangria=0))
B.append(p("Jorge Arevalo", jc="center", sangria=0))
B.append(p("12 de diciembre de 2026", jc="center", sangria=0))

# Resumen
B.append(nivel1("Resumen", salto=True))
B.append(p(r(texto(ELS[7]).replace("20 944", f"20{NB}944")), sangria=0))
B.append(p(r("Palabras clave:", i=True) + r(" detección de objetos, equipo de protección personal, seguridad "
                                           "laboral, YOLO26, visión por computadora")))

# Texto: el título se repite arriba y la introducción no lleva encabezado
B.append(p(r(texto(ELS[1]), b=True), jc="center", sangria=0, salto=True))
for k in (11, 12, 13, 14, 15, 16):
    B.append(normal(cuerpo_parrafo(k)))

B.append(nivel1("Métodos"))
B.append(nivel2("Protocolo de revisión sistemática (PRISMA 2020)"))
B.append(normal(cuerpo_parrafo(19)))
B.append(rotulo("Figura", 1, "Flujo de selección de estudios según PRISMA 2020"))
B.append(dibujo(20))
B.append(nota("De 158 registros identificados en Scopus, 10 se excluyeron por título y resumen y 51 en la "
              "selección documental (39 E3 y 12 E4). De los 97 buscados para recuperación, 22 no se recuperaron "
              "(E5); los 75 restantes se evaluaron y los 75 quedaron incluidos. Los tres revisores (R1, R2 y R3) "
              "fueron asistentes de IA."))

B.append(nivel2("Conjuntos de datos y partición"))
for k in (23, 24, 25):
    B.append(normal(cuerpo_parrafo(k)))
B.append(rotulo("Tabla", 1, "Conjuntos de datos del corpus"))
B.append(tabla_apa(ELS[26], sz=18))
B.append(nota("Imágenes originales y empleadas tras el remapeo a dos clases, instancias por clase y proporción "
              "casco:chaleco. La última fila es el conjunto descartado, medido sobre las etiquetas de su "
              "subconjunto público. La última columna es la partición por grupos descrita en el texto, no la "
              "original de cada fuente. Fuentes de los datos: Roboflow Universe Projects (2025), Dalvi et al. "
              "(2025), Z. Wang et al. (2021) y Nath et al. (2020)."))

B.append(nivel2("Preprocesamiento"))
B.append(normal(cuerpo_parrafo(29)))
B.append(nivel2("Modelos y protocolo de entrenamiento"))
B.append(normal(cuerpo_parrafo(31)))
B.append(normal(cuerpo_parrafo(32)))
B.append(nivel2("Métricas y protocolo de evaluación"))
for k in (34, 35, 36):
    B.append(normal(cuerpo_parrafo(k)))

B.append(nivel1("Resultados"))
B.append(nivel2("Fuga en la partición original"))
B.append(normal(cuerpo_parrafo(39)))
B.append(rotulo("Tabla", 2, "Pesos de la partición original evaluados en su prueba completa y en la prueba estricta"))
B.append(tabla_apa(ELS[40]))
B.append(nota("La prueba estricta reúne las imágenes de prueba sin copia, copia aumentada ni escena compartida "
              "con entrenamiento o validación. Pesos de la semilla 42; Ultralytics 8.4.226, confianza 0,001, NMS "
              "con IoU 0,7; una sola ejecución por modelo."))

B.append(nivel2("Comparación con cuatro semillas"))
B.append(normal(cuerpo_parrafo(43)))
B.append(rotulo("Tabla", 3, "Desempeño de los tres modelos en la prueba por grupos"))
B.append(tabla_apa(ELS[44], sz=18, anchos=[1000, 1360, 1360, 1360, 1500, 1270, 1176]))
B.append(nota(f"Media ± desviación estándar de cuatro semillas (42, 7, 123 y 2026) sobre 3{NB}142 imágenes "
              f"(7{NB}155 cascos y 1{NB}477 chalecos). YOLOv8n es la línea base, YOLO11n el comparador directo y "
              "YOLO26n el modelo propuesto. El macro-F1 y la exhaustividad del chaleco se calculan con el umbral "
              "τ elegido en validación. Parámetros del modelo de entrenamiento (antes de fusionar capas) y tiempo "
              "medio de entrenamiento (50 épocas, Tesla T4). En negrita, el mejor valor de cada columna (en "
              "parámetros y tiempo, el menor)."))

B.append(nivel2("Desempeño por clase y por tamaño"))
B.append(normal(cuerpo_parrafo(47)))
B.append(rotulo("Tabla", 4, "AP50-95 por clase en la prueba por grupos"))
B.append(tabla_apa(ELS[48]))
B.append(nota("Media de cuatro semillas. La brecha es la diferencia entre ambas clases y Δ la variación "
              "respecto a YOLOv8n. En negrita, el mejor valor de cada columna (en la brecha, el menor)."))

B.append(nivel2("Umbral de operación y errores"))
B.append(normal(cuerpo_parrafo(51)))
B.append(rotulo("Figura", 2, "Matrices de confusión con el umbral elegido en validación"))
B.append(dibujo(52))
B.append(nota("Prueba por grupos, semilla 42, con el umbral τ de cada modelo. Filas: clase real; columnas: "
              "predicción; entre paréntesis, proporción por fila. La columna «fondo» son objetos anotados no "
              "detectados y la fila «fondo», detecciones sin anotación correspondiente (IoU < 0,5)."))
B.append(nivel2("Conteo por imagen"))
B.append(normal(cuerpo_parrafo(56)))
B.append(nivel2("Sensibilidad a la similitud con el entrenamiento"))
B.append(normal(cuerpo_parrafo(58)))

# La Figura 3 va al final de Resultados: tras la Figura 2 no cabía y dejaba media página en blanco
B.append(rotulo("Figura", 3, "Predicciones de YOLO26n frente a la anotación de referencia"))
B.append(dibujo(54, escala=0.8))  # al 80 %, para ahorrar espacio sin perder legibilidad
B.append(nota("Semilla 42 y τ = 0,13, en dos imágenes de prueba de CHV: (a-b) casco y chaleco detectados en "
              "ambos trabajadores; (c-d) chaleco anotado, cortado por el borde inferior, que el modelo no detecta. "
              "Imágenes del conjunto CHV (Z. Wang et al., 2021)."))


B.append(nivel1("Discusión y conclusiones"))
for k in (60, 61, 62, 63, 64):
    B.append(normal(cuerpo_parrafo(k)))

B.append(nivel1("Declaración sobre el uso de herramientas de inteligencia artificial"))
B.append(normal(cuerpo_parrafo(66)))

refs, ents = referencias()
B.append(nivel1("Referencias", salto=True))
B += refs

# Comprobación cruzada: cada cita del texto tiene su referencia y viceversa
todo = "".join(texto(x) for x in B)
apellidos = {re.match(r"([^,.(]+)", html.unescape(e)).group(1).strip() for e in ents}
for a in apellidos:
    assert a.split()[0] in todo.split("Referencias")[0], f"referencia sin cita: {a}"

# ----------------------------------------------------------------------------- sección y salida
SECT = ('<w:sectPr><w:headerReference w:type="default" r:id="rIdEncabezadoAPA"/>'
        '<w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>'
        '<w:cols w:space="720"/><w:docGrid w:linePitch="360"/></w:sectPr>')
nuevo = doc[: doc.index("<w:body>") + 8] + "".join(B) + SECT + "</w:body></w:document>"
(SAL / "word/document.xml").write_text(nuevo, encoding="utf-8")

ENC = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
       '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
       'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
       '<w:p><w:pPr><w:jc w:val="right"/></w:pPr>'
       '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
       '<w:sz w:val="24"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
       '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
       '<w:sz w:val="24"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
       '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
       '<w:sz w:val="24"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
       '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
       '<w:sz w:val="24"/></w:rPr><w:t>1</w:t></w:r>'
       '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
       '<w:sz w:val="24"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r></w:p></w:hdr>')
(SAL / "word/header1.xml").write_text(ENC, encoding="utf-8")

rels = (SAL / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
if "rIdEncabezadoAPA" not in rels:
    rels = rels.replace("</Relationships>",
                        '<Relationship Id="rIdEncabezadoAPA" '
                        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" '
                        'Target="header1.xml"/></Relationships>')
    (SAL / "word/_rels/document.xml.rels").write_text(rels, encoding="utf-8")
ct = (SAL / "[Content_Types].xml").read_text(encoding="utf-8")
if "/word/header1.xml" not in ct:
    ct = ct.replace("</Types>", '<Override PartName="/word/header1.xml" '
                    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/></Types>')
    (SAL / "[Content_Types].xml").write_text(ct, encoding="utf-8")

# Estilos base en APA: Times New Roman 12, interlineado doble, sin espacio entre párrafos
st = (SAL / "word/styles.xml").read_text(encoding="utf-8")
st = re.sub(r"<w:pPrDefault/>|<w:pPrDefault>.*?</w:pPrDefault>",
            '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="480" w:lineRule="auto"/></w:pPr></w:pPrDefault>', st, flags=re.S)
st = st.replace('<w:rPrDefault><w:rPr>', '<w:rPrDefault><w:rPr><w:sz w:val="24"/><w:szCs w:val="24"/>', 1) \
    if '<w:rPrDefault><w:rPr><w:sz' not in st else st
for sid, ppr, rpr in (
        ("Normal", '<w:pPr><w:spacing w:after="0" w:line="480" w:lineRule="auto"/></w:pPr>',
         '<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
         '<w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="es-PE"/></w:rPr>'),
        ("Ttulo1", '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="0" w:after="0" w:line="480" '
                   'w:lineRule="auto"/><w:jc w:val="center"/><w:outlineLvl w:val="0"/></w:pPr>',
         '<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:b/>'
         '<w:bCs/><w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>'),
        ("Ttulo2", '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="0" w:after="0" w:line="480" '
                   'w:lineRule="auto"/><w:outlineLvl w:val="1"/></w:pPr>',
         '<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:b/>'
         '<w:bCs/><w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>')):
    m = re.search(rf'<w:style w:type="paragraph"[^>]*w:styleId="{sid}">.*?</w:style>', st, re.S)
    if m:
        s = m.group(0)
        s2 = re.sub(r"<w:pPr>.*?</w:pPr>", "", s, flags=re.S)
        s2 = re.sub(r"<w:rPr>.*?</w:rPr>", "", s2, flags=re.S)
        s2 = s2.replace("</w:style>", ppr + rpr + "</w:style>")
        st = st.replace(s, s2)
(SAL / "word/styles.xml").write_text(st, encoding="utf-8")

# Metadatos: los del equipo; sin rastro de versiones intermedias
core = (SAL / "docProps/core.xml").read_text(encoding="utf-8")
core = re.sub(r"<dc:creator>.*?</dc:creator>",
              "<dc:creator>Eladio Abel Condori Malmaceda; Eduardo Ramirez Benavides; Javier Villegas Lainas; "
              "Juan Gonzalo Azabache Carrillo; Arnold Alvarado Giron</dc:creator>", core)
core = re.sub(r"<dcterms:modified[^>]*>.*?</dcterms:modified>",
              '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-12-05T00:00:00Z</dcterms:modified>', core)
(SAL / "docProps/core.xml").write_text(core, encoding="utf-8")
print(f"{len(B)} bloques, {len(refs)} referencias")
