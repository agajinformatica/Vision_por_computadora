# Paper v3: plantilla del curso con referencias IEEE

`../Grupo_02_Paper_v3.docx` (y su PDF) es la **versión para entregar**. Es la v2 ajustada a la
plantilla de `Rubrica_Plantilla_Proyecto_VC.pdf`, con referencias IEEE generadas con Zotero. Ocupa 11
páginas en LibreOffice, referencias incluidas. Los resultados y el cuerpo del texto son los de la v2.
La v2 y la versión APA 7 (`../paper_apa7/`) quedan como estaban, pero la APA 7 ya no se usa porque la
rúbrica pide IEEE.

## Qué pide la plantilla y cómo quedó

| Requisito de la plantilla | Cómo quedó en la v3 |
|---|---|
| Título en español (mayúscula solo al inicio) y autores debajo | Igual que la v2 |
| Resumen de 150 a 200 palabras | **186 palabras** (la v2 tenía unas 225). Mismas cifras, menos detalle sobre los datasets |
| De 3 a 5 palabras clave | 5, sin cambios |
| Secciones numeradas: Introducción, Métodos, Resultados, Discusión con conclusiones y trabajo futuro | Igual que la v2 |
| Figuras y tablas numeradas y citadas en el texto | Los títulos de las **tablas** pasan a ir **encima** de la tabla, con «Tabla N.» en negrita, como en IEEE. Los de las figuras siguen debajo |
| Referencias IEEE numeradas por orden de aparición | Generadas con Zotero (estilo IEEE, configuración regional es-ES). Conservan la numeración de la v2, así que las citas del texto no cambian. Llevan sangría francesa |
| Al menos 25 referencias de revista | 27 de revista, más 5 de otro tipo: documentación de Ultralytics (3) y datasets (2) |
| Declarar el uso de IA | Se mantiene. Ahora también menciona el ajuste a la plantilla, la gestión de referencias con Zotero y que el equipo revisó todo el contenido y responde por él |

## Otros cambios menores

- **Separador de miles.** Se añadió en los números que no lo tenían: en la introducción
  (1 330, 5 000, 11 000 y 8 099), en el preprocesamiento (25 804) y en las celdas de la Tabla 1.
  Ahora coinciden con el resto del paper.
- **Formato de las referencias.** Zotero las deja uniformes:
  - el título del artículo va entre comillas « » y la revista en cursiva;
  - se usa «vol.», «n.º», «Art. n.º» y «pp.» con semirraya en el rango de páginas;
  - se pone «y» antes del último autor, sin coma;
  - el DOI se escribe como «doi: …»;
  - las páginas web llevan fecha de consulta.
- **Datasets.** Las dos referencias de datasets indican versión y tipo:
  - Roboflow: «versión 8 [Conjunto de datos]»;
  - Construction-PPE: «versión 1.0.0 [Conjunto de datos]».
- **Construction-PPE.** La URL apunta a la copia de Internet Archive del 27 de julio de 2026, porque
  la página de Ultralytics hoy describe otra versión del conjunto (más detalles en
  `../paper_apa7/LEEME.md`).

## Verificación de las URL y los DOI (5 de diciembre de 2026)

| Destino | Resultado |
|---|---|
| 27 DOI | Los 27 están registrados en doi.org y redirigen a la editorial |
| MDPI (16) y BMJ (1) | Dan 403 a los programas automáticos, pero abren bien en un navegador |
| ScienceDirect (3: Shen et al., Ahmad y Rahimi, Nath et al.) | El DOI resuelve, pero el sitio bloquea los navegadores automatizados. **Conviene que alguien del equipo los abra a mano una vez** |
| Ultralytics Docs (YOLOv8, YOLO11, YOLO26) | Abren bien |
| Roboflow Universe (versión 8) | Abre bien en un navegador |
| Copia archivada de Construction-PPE | Abre bien |

## Pendiente del equipo

- Abrir el PDF en Word y comprobar que sigue en unas 11 páginas y que ninguna tabla queda separada
  de su título.
- Abrir a mano los tres enlaces de ScienceDirect.

## Regenerar

```bash
python3 -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" ../Grupo_02_Paper_v2.docx /tmp/v2
python3 <skill docx>/scripts/merge_runs.py /tmp/v2/
cp -r /tmp/v2 /tmp/v3 && python3 armar_v3.py /tmp/v2 /tmp/v3
(cd /tmp/v3 && zip -XrDqy ../Grupo_02_Paper_v3.docx .)
```

`referencias_ieee_zotero.json` guarda la salida de Zotero para cada referencia (`r01` a `r32`, en el
orden de la v2). Para regenerarla se usa la biblioteca de `../paper_apa7/referencias/` importada en
Zotero y el estilo «IEEE».
