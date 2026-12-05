# Paper en formato APA 7

`../Grupo_02_Paper_APA7.docx` (y su PDF) es la v2 del paper con el formato de APA 7. **No cambia
cifras ni contenido**: cambian el formato, las citas y la lista de referencias. La v2 en IEEE
(`../Grupo_02_Paper_v2.docx`) queda intacta.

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

## Lo que falta decidir

- **Extensión.** Con interlineado doble salen 24 páginas: 20 de portada a declaración y 4 de
  referencias. El límite es de 20. Hay que decidir si las referencias cuentan; si cuentan, hay que
  recortar unas 4 páginas de texto.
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
