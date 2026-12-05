"""Arma la v3 del paper: la v2 ajustada a la plantilla del curso, con referencias IEEE desde Zotero.

La plantilla del curso (Rubrica_Plantilla_Proyecto_VC.pdf) pide un artículo corto estilo conferencia:
título y autores arriba, resumen de 150 a 200 palabras con tres a cinco palabras clave, secciones
IMRyD numeradas y referencias IEEE. La v2 ya cumplía casi todo; esta versión cambia solo:

1. El resumen baja de unas 225 palabras a menos de 200.
2. El título de cada tabla va encima de la tabla, como en IEEE; el de las figuras sigue debajo.
3. Las referencias salen de Zotero con el estilo IEEE en español (referencias_ieee_zotero.json),
   en el orden numérico de la v2. Así quedan coherentes entre sí (comillas, «y», «n.º», revista en
   cursiva) y recogen las correcciones verificadas contra Crossref: por ejemplo, Construction-PPE
   apunta a la copia archivada porque la página de Ultralytics hoy describe otra versión.
4. Los números de cuatro o cinco cifras del texto llevan separador de miles, como el resto del paper.

Uso:
    python3 armar_v3.py <dir_v2_descomprimido> <dir_salida>
"""
import html
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ORIG, SAL = Path(sys.argv[1]), Path(sys.argv[2])
NB = " "

doc = (ORIG / "word/document.xml").read_text(encoding="utf-8")
ini, fin = doc.index("<w:body>") + 8, doc.index("<w:sectPr")
ELS = [m.group(0) for m in re.finditer(r"<(w:p|w:tbl)\b[^>]*?(?:/>|>.*?</\1>)", doc[ini:fin], re.S)]
assert "".join(ELS) == doc[ini:fin], "el cuerpo tiene elementos que no son párrafos ni tablas"


def texto(e):
    return html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", e)))


def cambiar(k, viejo, nuevo):
    assert ELS[k].count(viejo) == 1, (k, viejo)
    ELS[k] = ELS[k].replace(viejo, nuevo)


# 1. Resumen (párrafo 7): de ~225 a menos de 200 palabras --------------------------------------
RESUMEN = (f"El uso inadecuado de casco y chaleco de seguridad se asocia con lesiones graves en construcción, y "
           f"su verificación manual es intermitente y costosa. Se evaluó YOLO26n, variante nano de YOLO26, para "
           f"detectar ambos equipos en imágenes de obra. Una revisión sistemática en Scopus (158 registros, 75 "
           f"estudios incluidos) situó el estudio en la literatura. Se unificaron 20{NB}944 imágenes de tres "
           f"datasets públicos en dos clases y se comprobó que la partición distribuida mezclaba copias "
           f"aumentadas y escenas repetidas entre entrenamiento y prueba (82,8 % de las imágenes de prueba), por "
           f"lo que se construyó una partición por grupos sin esa fuga. Se comparó YOLO26n con YOLOv8n (línea "
           f"base) y YOLO11n bajo el mismo protocolo, con cuatro semillas por modelo. En la prueba (3{NB}142 "
           f"imágenes), YOLO26n obtuvo un mAP50-95 de 0,505 ± 0,002, frente a 0,486 ± 0,001 de YOLOv8n "
           f"(diferencia de 0,019; IC 95 % [0,014; 0,024]) y 0,493 ± 0,002 de YOLO11n, con 19 % menos "
           f"parámetros que la línea base. La mejora se concentró en el chaleco (+0,029 de AP50-95) y no puede "
           f"atribuirse a un componente concreto de la arquitectura.")
assert len(RESUMEN.split()) <= 200, len(RESUMEN.split())
viejo = re.search(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", ELS[7]).group(1)
assert texto(ELS[7]).startswith("El uso inadecuado") and len(re.findall(r"<w:t[ >]", ELS[7])) == 1
cambiar(7, viejo, RESUMEN)

# 4. Separador de miles en el texto ----------------------------------------------------------
for k, v, n in ((13, "(1330 imágenes)", f"(1{NB}330 imágenes)"), (13, "sobre 5000 imágenes", f"sobre 5{NB}000 imágenes"),
                (13, "sobre 11000 imágenes", f"sobre 11{NB}000 imágenes"), (13, "con 5000 imágenes", f"con 5{NB}000 imágenes"),
                (13, "con 8099 imágenes", f"con 8{NB}099 imágenes"), (29, "Se descartaron 25804", f"Se descartaron 25{NB}804")):
    cambiar(k, v, n)

# En la Tabla 1 (párrafo 26 de la v2) las cifras de las celdas tampoco lo llevaban
ELS[26], n = re.subn(r"(<w:t(?: [^>]*)?>)(\d{1,2})(\d{3})(</w:t>)", lambda m: m[1] + m[2] + NB + m[3] + m[4], ELS[26])
assert n == 17, n


# 2. Título de tabla encima de la tabla ------------------------------------------------------
def rotulo_tabla(e):
    """Pone en negrita «Tabla N.» y hace que el título no se separe de la tabla."""
    m = re.search(r"(<w:r><w:rPr>)(.*?)(</w:rPr><w:t xml:space=\"preserve\">)(Tabla \d+\.)( .*?</w:t></w:r>)", e, re.S)
    assert m, "rótulo de tabla no encontrado"
    rpr = m.group(2)
    nuevo = (f"{m.group(1)}{rpr.replace('<w:bCs/>', '<w:b/><w:bCs/>')}{m.group(3)}{m.group(4)}</w:t></w:r>"
             f"{m.group(1)}{rpr}{m.group(3)}{m.group(5)}")
    e = e.replace(m.group(0), nuevo)
    e = e.replace('<w:spacing w:before="80"/>', '<w:keepNext/><w:spacing w:before="160" w:after="80"/>', 1)
    return e


for t in (26, 40, 44, 48):  # cada tabla va seguida de su rótulo en la v2
    assert ELS[t].startswith("<w:tbl") and texto(ELS[t + 1]).startswith("Tabla "), t
    ELS[t], ELS[t + 1] = rotulo_tabla(ELS[t + 1]), ELS[t]

# 5. Declaración de uso de IA (párrafo 66): se añade lo hecho en esta versión ------------------
cambiar(66, "el asistente Claude (Anthropic), en modo Cowork, entre octubre y diciembre de 2026,",
        "el asistente Claude (Anthropic), en modo Cowork y mediante Claude Code, entre octubre y diciembre de 2026,")
cambiar(66, "el análisis de las cuatro semillas.",
        "el análisis de las cuatro semillas, así como para ajustar el manuscrito a la plantilla del curso, con "
        "las referencias gestionadas en Zotero y verificadas contra Crossref. El equipo revisó y asume la "
        "responsabilidad de todo el contenido.")

# 3. Referencias desde Zotero (IEEE, es-ES) --------------------------------------------------
Z = json.loads((AQUI / "referencias_ieee_zotero.json").read_text(encoding="utf-8"))


def ajustar(t):
    t = t.replace("n.<sup>o</sup>", "n.º")
    autores, resto = t.split("«", 1)                              # en español no va coma antes de «y»
    t = autores.replace(", y ", " y ") + "«" + resto
    t = t.replace("10.1109/access.", "10.1109/ACCESS.")       # DOI tal como lo registra IEEE
    t = re.sub(r"pp\. (\d+)-(\d+)", r"pp. \1–\2", t)              # rango de páginas con semirraya
    t = t.replace("«Personal Protective Equipment - Combined Model». Roboflow",
                  "«Personal Protective Equipment - Combined Model», versión 8 [Conjunto de datos]. Roboflow")
    t = t.replace("«Construction-PPE: Personal protective equipment detection dataset». Ultralytics",
                  "«Construction-PPE: Personal protective equipment detection dataset», versión 1.0.0 "
                  "[Conjunto de datos]. Ultralytics")
    if not t.endswith((".", "/")) and "Disponible en:" not in t:
        t += "."
    return t


refs = [k for k, e in enumerate(ELS) if re.match(r"\[\d+\] ", texto(e))]
assert len(refs) == 32 and refs == list(range(refs[0], refs[0] + 32))
for k in refs:
    n = int(re.match(r"\[(\d+)\]", texto(ELS[k])).group(1))
    e = ELS[k]
    rpr = re.search(r"<w:r><w:rPr>(.*?)</w:rPr>", e, re.S).group(1)
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", e, re.S).group(0)
    # sangría francesa: el número queda a la izquierda y el texto alineado
    ppr = ppr.replace('<w:spacing w:after="40" w:line="264" w:lineRule="auto"/>',
                      '<w:spacing w:after="40" w:line="264" w:lineRule="auto"/><w:ind w:left="454" w:hanging="454"/>')
    entrada = ajustar(Z[f"r{n:02d}"])
    runs = f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">[{n}]\t</w:t></w:r>'
    for trozo in re.split(r"(<i>.*?</i>)", entrada):
        if not trozo:
            continue
        ital = trozo.startswith("<i>")
        t = html.unescape(re.sub(r"</?i>", "", trozo))
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        r2 = rpr.replace("<w:sz ", "<w:i/><w:iCs/><w:sz ", 1) if ital else rpr
        runs += f'<w:r><w:rPr>{r2}</w:rPr><w:t xml:space="preserve">{t}</w:t></w:r>'
    ELS[k] = re.sub(r"<w:pPr>.*?</w:pPr>.*</w:p>$", lambda _: ppr + runs + "</w:p>", e, flags=re.S)

nuevo = doc[:ini] + "".join(ELS) + doc[fin:]
(SAL / "word/document.xml").write_text(nuevo, encoding="utf-8")

core = (SAL / "docProps/core.xml").read_text(encoding="utf-8")
core = re.sub(r"<dc:creator>.*?</dc:creator>",
              "<dc:creator>Eladio Abel Condori Malmaceda; Eduardo Ramirez Benavides; Javier Villegas Lainas; "
              "Juan Gonzalo Azabache Carrillo; Arnold Alvarado Giron</dc:creator>", core)
core = re.sub(r"<dcterms:modified[^>]*>.*?</dcterms:modified>",
              '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-12-05T00:00:00Z</dcterms:modified>', core)
(SAL / "docProps/core.xml").write_text(core, encoding="utf-8")
print(f"resumen: {len(RESUMEN.split())} palabras; {len(refs)} referencias")
