# Paper en formato APA 7

> **Reemplazada por la v3** (`../paper_v3/`, `../Grupo_02_Paper_v3.docx`): la rúbrica del curso pide
> la plantilla del curso con referencias IEEE. Esta versión se conserva como referencia.

`../Grupo_02_Paper_APA7.docx` (y su PDF) es la v2 del paper con el formato de APA 7, acortada para
caber en **20 páginas, referencias incluidas**. No cambia ninguna cifra; se quitaron repeticiones y
detalles de segundo orden (lista completa más abajo). La v2 en IEEE (`../Grupo_02_Paper_v2.docx`)
queda intacta.

## Qué se aplicó de APA 7

| Regla | Cómo quedó |
|---|---|
| Portada de trabajo de estudiante | Título en negrita, autores, Maestría y universidad, curso, docente y fecha |
| Fuente, interlineado, márgenes | Times New Roman 12, interlineado doble, 2,54 cm por lado (A4) |
| Párrafos | Alineados a la izquierda, sangría de 1,27 cm en la primera línea, sin espacio extra entre párrafos |
| Número de página | Arriba a la derecha en todas las páginas |
| Resumen | En página propia; «Palabras clave:» en cursiva, en minúscula y separadas por comas |
| Encabezados | Sin numerar. Nivel 1 centrado y en negrita; nivel 2 a la izquierda y en negrita. La introducción no lleva encabezado: se repite el título |
| Citas en el texto | Autor-año. Narrativas, como «Lo et al. (2023)», y entre paréntesis, como «(Han y Zeng, 2022; Hayat y Morgado-Dias, 2022)», en orden alfabético. Liu y Wang llevan la inicial del nombre porque hay dos primeros autores con cada apellido |
| Tablas | «Tabla N» en negrita y título en cursiva encima; solo líneas horizontales; «*Nota.*» debajo con lo que antes iba en el pie |
| Figuras | «Figura N» en negrita y título en cursiva encima; «*Nota.*» debajo. La Figura 3 cita la fuente de las imágenes (CHV) |
| Referencias | En página propia, orden alfabético, sangría francesa, DOI como URL. Más de 20 autores: los 19 primeros, «…» y el último (PRISMA). Número de artículo como «Artículo N». Páginas web con fecha de consulta |
| Anexos (apéndices) | El paper no tiene. Si se añaden, van después de las referencias como «Apéndice A», «Apéndice B», cada uno en página nueva |

Se usa «y» y no «&» entre autores, como en la adaptación de APA al español. Los números siguen la
convención del paper: coma decimal y espacio fino como separador de miles.

## Referencias con Zotero (y Mendeley)

- La biblioteca se cargó en **Zotero 10** con los metadatos de **Crossref** de cada DOI. Los títulos
  van en mayúscula solo al inicio, como pide APA. La lista se generó con el estilo «APA Style 7th
  edition» de Zotero, en español (`referencias/bibliografia_zotero_apa.html`). `armar_apa7.py` solo
  traduce lo que ese estilo deja en inglés: «&» por «y», «Article» por «Artículo», «[Dataset]» por
  «[Conjunto de datos]», además de la semirraya en los rangos de páginas y la fecha de consulta.
- **Para importar la biblioteca:**
  - Zotero: *Archivo → Importar* y elegir `referencias/biblioteca_epp_csl.json`, que conserva los
    números de artículo.
  - Mendeley: *File → Import* y elegir `referencias/biblioteca_epp.ris` o
    `referencias/biblioteca_epp.bib`.
- **Datos que se corrigieron frente a Crossref o frente a la v2:**
  - Liu y Wang (2024): Crossref tiene el nombre y el apellido invertidos.
  - Lo et al.: año 2023, el del volumen 15. La v2 ya decía 2023; Crossref da 2022, la fecha en que
    salió en línea.
  - PRISMA: Crossref no tiene el volumen 372.
  - Dalvi et al. (2025): **la página de Ultralytics cambió en noviembre de 2026** y hoy describe otro
    conjunto, Construction-PPE de noviembre de 2026 con 1 000 imágenes, CC BY 4.0. La referencia
    apunta a la copia de Internet Archive del 27 de julio de 2026, que describe la versión usada:
    1 416 imágenes, AGPL-3.0, autores Dalvi et al.

## Verificación de las URL (5 de diciembre de 2026)

| Destino | Resultado |
|---|---|
| 27 DOI | Los 27 están registrados en doi.org y redirigen a la editorial |
| MDPI (16) y BMJ (1) | Dan 403 a los programas automáticos, pero abren bien en un navegador; se revisó el título de cada artículo |
| IEEE Xplore (2), PLOS, Nature (2), ETASR, IRO Journals | Abren bien |
| ScienceDirect (3: Shen et al., Ahmad y Rahimi, Nath et al.) | El DOI resuelve, pero ScienceDirect bloquea el navegador automatizado. Conviene abrirlos a mano una vez. La revista de Shen et al. (*Computer-Aided Civil and Infrastructure Engineering*) pasó de Wiley a Elsevier; el DOI sigue siendo válido |
| Ultralytics Docs (YOLOv8, YOLO11, YOLO26) | Abren bien (200) |
| Roboflow Universe (dataset v8) | Cloudflare da 403 a los programas, pero la página abre en un navegador: versión 8 del 17 de junio de 2025, 44 002 imágenes, CC BY 4.0 |
| Copia archivada de Construction-PPE | Abre bien (200) |

## Recorte a 20 páginas

Con interlineado doble, el texto íntegro ocupaba 24 páginas: 20 hasta la declaración y 4 de
referencias. Los párrafos acortados están en `recortes.py`; el texto pasó de unas 6 180 a 5 210
palabras. Además, la Figura 3 va al 80 % de su tamaño y al final de Resultados, porque tras la
Figura 2 no cabía y dejaba media página en blanco. El tipo de letra, el interlineado y los márgenes
siguen siendo los de APA. En LibreOffice queda así: el texto termina en la página 15 con unas cuatro
líneas libres y las referencias ocupan de la 16 a la 20. **Conviene abrirlo en Word y confirmar que
siguen siendo 20 páginas.**

**Qué se quitó.** Nada de esto cambia los resultados; lo marcado con ✓ sigue en una tabla, una
figura u otra parte del texto.

- **Introducción** (detalle de estudios previos):
  - En CHV, YOLOv5s fue el más rápido (52 FPS).
  - Lo et al. trabajaron con 11 000 imágenes, y Elesawy et al. compararon diez modelos YOLOv5 y cinco
    YOLOv8.
  - Tamaño de los datasets: SHEL5K tiene 5 000 imágenes y seis clases; SH17, 8 099 imágenes, 17
    clases y su mejor modelo es YOLOv9-e; CSOD-24 es de video, con un mAP50 de 0,982.
  - Cifras de cada propuesta:
    - Han y Zeng llegan a un mAP de 92,2 %, 6,3 % más que el original, y usan atención.
    - SDCB-YOLO mejora un 3,5 % frente a YOLOv8n.
    - DST-DETR obtiene 0,9481 con niebla.
    - ESPCN-YOLO combina súper-resolución y obtiene 0,922 con poca luz y a distancia.
    - PPE-EYE logra un mAP50 de 96,9 % en 7,3 ms por imagen.
  - Z. Wang et al.: el casco pierde un 7 % de precisión con rostros borrosos.
  - La mención a las comparaciones entre generaciones (YOLOv5 frente a YOLOv8); Elesawy et al. siguen
    citados.
  - La frase «los datos y los resultados corresponden al presente estudio».
  - «La ausencia de equipo queda como trabajo futuro» ✓, porque sigue en la conclusión.
- **Métodos:**
  - En PRISMA, «120 de 148 decisiones»; queda el 81 % y el kappa. El desglose de exclusiones ✓ está
    en la nota de la Figura 1.
  - CHV fue seleccionado por sus autores entre unas 10 000 imágenes.
  - Pictor-v3 tiene 1 646 cascos y 42 chalecos ✓ (Tabla 1).
  - Ejemplos de copias aumentadas (recortes, reflejos, color) y la calibración «por bandas de
    similitud».
  - El grupo mayor reúne 6 697 imágenes.
  - Las etiquetas quitadas en imágenes que conservaban casco o chaleco quedaron como fondo negativo.
  - Ultralytics 8.4.226 «fijada para todas las ejecuciones» (la versión sigue).
  - MuSGD «así se registró en los puntos de control».
  - El mAP50-95 penaliza la clasificación y la imprecisión de las cajas.
  - Los cortes de tamaño se aplican «en la resolución original».
  - El F2 pondera la exhaustividad cuatro veces más que la precisión.
  - El bootstrap usa los mismos índices para todos los modelos.
- **Resultados:**
  - En el subconjunto estricto había 837 cascos y 168 chalecos; su mAP50 pasa de 0,856 a 0,821 ✓
    (Tabla 2).
  - Las medias de mAP50-95 ✓ (Tabla 3).
  - Los umbrales por clase: casco 0,174 y chaleco 0,119 (sigue el macro-F1 de 0,757).
  - El AP de los chalecos pequeños varía demasiado entre semillas (siguen los 23 chalecos).
  - En el subconjunto lejano había 5 874 cascos y 1 207 chalecos.
- **Discusión y conclusiones:**
  - Repeticiones de resultados: 0,019 con su IC; 0,029 con su IC; AP50 de 0,766 frente a 0,894;
    exhaustividad de 0,756 a 0,821 ✓ (Resultados).
  - Los IC repetidos en la conclusión ✓.
  - «Tres grados de libertad».
  - Las etiquetas de ausencia «eran dispares entre las fuentes».

Si el equipo prefiere quitar otras cosas, se edita `recortes.py`. `--completo` genera la versión sin
recortes de 24 páginas.

## Lo que falta decidir

- **Formato.** La rúbrica del curso pide referencias IEEE numeradas. Hay que confirmar con el docente
  que acepta APA 7.
- **Docente.** El nombre en la portada sale de los notebooks del curso («Jorge Arevalo»). Falta
  confirmar la tilde y si lleva grado.
- **Declaración de IA.** Se mantiene, como exige la rúbrica, y ahora incluye el formato APA y la
  gestión de referencias. La nota de la Figura 1 sigue diciendo que los revisores R1–R3 fueron
  asistentes de IA: es parte del método.

## Regenerar

```bash
python3 -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" ../Grupo_02_Paper_v2.docx /tmp/v2
cp -r /tmp/v2 /tmp/apa && python3 armar_apa7.py /tmp/v2 /tmp/apa
(cd /tmp/apa && zip -XrDqy ../Grupo_02_Paper_APA7.docx .)
```
