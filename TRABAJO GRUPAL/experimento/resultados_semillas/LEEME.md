# Resultados de las cuatro semillas (42, 7, 123, 2026)

Salidas de los kernels de Kaggle `agajarnold/epp-yolo-semilla-<S>` (notebook `05_entrenamiento_semillas.ipynb`,
partición por grupos, Ultralytics 8.4.226, Tesla T4), descargadas con `kaggle kernels output` el 4–5 dic 2026.

**Qué está en el repositorio**

| ruta | contenido |
|---|---|
| `semilla_<S>/resultados_semilla_<S>.json` | todo lo medido en la sesión: entorno, protocolo, optimizador, métricas de val y test, umbrales, conteo, por tamaño y por fuente |
| `semilla_<S>/metricas_semilla_<S>.csv` | resumen tabular de las métricas de test |
| `semilla_<S>/curvas/` | barridos de umbral en val, métricas por imagen de test y datos por imagen/instancia |
| `agregado/` | `06_agregar_semillas.py`: media ± sd, diferencias pareadas, bootstrap pareado por grupos (B = 1000), comprobaciones y figuras → `INFORME_AGREGADO.md` |
| `sensibilidad/` | `08_sensibilidad_similitud.py`: test «lejano» (DINOv2 < 0,75) y bandas de similitud → `INFORME_SENSIBILIDAD.md` |

**Qué no está** (pesa demasiado; se regenera descargando la salida del kernel): pesos `*.pt`, carpetas `runs/`
con predicciones, `figuras/` por semilla, `listas/` (copia de `particiones_grupos/`) y el log del kernel.
`06` y `08` necesitan las predicciones de `runs/`, así que para repetir el agregado hay que descargar antes las
cuatro salidas:

```bash
for S in 42 7 123 2026; do kaggle kernels output agajarnold/epp-yolo-semilla-$S -p resultados_semillas/semilla_$S; done
python3 06_agregar_semillas.py && python3 08_sensibilidad_similitud.py
```

`provisional_2semillas/` (no versionado) guarda el agregado intermedio con las semillas 42 y 7.
