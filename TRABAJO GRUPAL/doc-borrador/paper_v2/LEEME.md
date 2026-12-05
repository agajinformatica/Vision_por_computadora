# Paper v2 — cómo se generó

`../Grupo_02_Paper_v2.docx` es una copia del paper del equipo con las correcciones de
`../CORRECCIONES_PAPER.md` aplicadas. El original `Grupo_02_Paper.docx` no se modifica.

## Qué cambia respecto al original

- **Resumen, Introducción (aportes), §2.2–§2.5:** fuga, partición por grupos, MuSGD, cuatro semillas,
  Ultralytics 8.4.226, umbral τ en validación, bootstrap por grupos.
- **Tabla 1:** la última columna pasa a la partición por grupos (14 660 / 3 142 / 3 142).
- **Resultados, reescritos en seis subsecciones:** 3.1 fuga (Tabla 2), 3.2 comparación (Tabla 3),
  3.3 por clase y por tamaño (Tabla 4), 3.4 umbral y errores (Figuras 2 y 3), 3.5 conteo y
  3.6 sensibilidad.
- **Figura 2:** matrices de confusión con τ de validación (semilla 42). La original estaba a confianza 0,001.
- **Figura 3:** dos fotos de prueba de CHV con YOLO26n de la semilla 42. Las dos fotos originales
  (`chv__ppe_0592`, `chv__ppe_0003`) quedaron en entrenamiento con la partición por grupos.
- **Discusión, limitaciones, conclusión y declaración de IA:** reescritas con las cifras de las cuatro semillas.

## Revisar antes de adoptar

- **Declaración de IA:** dice «en modo Cowork». La parte de diciembre se hizo con Claude Code: el equipo
  decide cómo declararlo.
- **Resumen:** tiene unas 225 palabras; recortarlo si la guía pide menos.
- **Figura 3:** los colores siguen los de la demo (ámbar para casco, verde azulado para chaleco), no los de
  Ultralytics.

## Regenerar

Desde `TRABAJO GRUPAL/experimento/`, con el entorno que tiene Ultralytics 8.4.226:

```bash
python3 ../doc-borrador/paper_v2/fig2.py fig2.png
python ../doc-borrador/paper_v2/fig3.py test/images/chv__ppe_1127.jpg train/images/chv__ppe_0056.jpg fig3.png   # ambas están en el test por grupos
```

`armar_v2.py` trabaja sobre el original descomprimido y con los runs fusionados (`merge_runs.py` de la
skill docx). Uso: `python3 armar_v2.py <dir> fig2.png fig3.png resultados_semillas/agregado/tabla_por_modelo.csv`.
Después se vuelve a comprimir el directorio en el `.docx`.
