# Resultados del experimento

## Resultados vigentes: cuatro semillas, partición por grupos (5 dic 2026)

Estos son los resultados que valen para el paper y la exposición. Los de la corrida del 9 de octubre,
más abajo, se conservan como **histórico**: su test tenía fuga (el 82,8 % de las imágenes tenía una gemela en
train o val; ver `evaluacion_fuga/LEEME.md`) y se hicieron con una sola semilla.

**Protocolo.** Idéntico para los tres modelos: 50 épocas, 640 px, lote 32, `optimizer='auto'` → **MuSGD**
(lr0 0,01; un segundo grupo de parámetros a 0,03), paciencia 15, `deterministic=True`, Tesla T4, Ultralytics
8.4.226, PyTorch 2.11.0 (CUDA 13.0), Python 3.13.16. Semillas 42, 7, 123 y 2026. Partición por grupos
(`particiones_grupos/`): 14 660 train · 3 142 val · 3 142 test (7 155 cascos y 1 477 chalecos en test). Los
tres modelos entrenaron las 50 épocas en todas las semillas.

| Modelo | mAP50-95 | mAP50 | AP50-95 casco | AP50-95 chaleco | Parámetros | Entrenamiento (min) |
|---|---:|---:|---:|---:|---:|---:|
| YOLOv8n (línea base) | 0,486 ± 0,001 | 0,810 ± 0,002 | 0,513 ± 0,001 | 0,459 ± 0,001 | 3 138 246 | 115,5 ± 3,8 |
| YOLO11n | 0,493 ± 0,002 | 0,815 ± 0,004 | 0,519 ± 0,001 | 0,466 ± 0,005 | 2 605 126 | 116,0 ± 4,6 |
| **YOLO26n** | **0,505 ± 0,002** | **0,830 ± 0,003** | **0,522 ± 0,001** | **0,488 ± 0,004** | **2 534 372** | 138,0 ± 6,3 |

Media ± desviación estándar entre las cuatro semillas, sobre el test de la partición por grupos.

**Diferencias (IC 95 %, bootstrap pareado que remuestrea los 1 178 grupos del test, B = 1000):**

| Par | mAP50-95 | AP50-95 chaleco |
|---|---|---|
| YOLO26n − YOLOv8n | +0,019 [0,014; 0,024] | +0,029 [0,020; 0,036] |
| YOLO26n − YOLO11n | +0,012 [0,008; 0,017] | +0,021 [0,013; 0,029] |
| YOLO11n − YOLOv8n | +0,007 [0,003; 0,011] | +0,007 [−0,000; 0,014] (no concluyente) |

**Lectura.**

- YOLO26n queda primero en **4 de 4 semillas**, tanto en mAP50-95 como en AP50-95 del chaleco. La desviación
  entre semillas (≤ 0,002) es mucho menor que las diferencias.
- La mejora **se concentra en el chaleco**, la clase minoritaria: +0,029 frente a la base, contra +0,009 en
  el casco.
- **Umbral de operación** (τ que maximiza el F2 medio en validación): 0,14 de media para YOLO26n. Con él, la
  exhaustividad del chaleco sube de 0,756 (τ = 0,25) a 0,821, y la precisión baja de 0,667 a 0,584.
- **Conteo por foto** (MAE contra las anotaciones): con τ F2, 0,67 cascos y 0,32 chalecos para YOLO26n,
  frente a 1,56 y 0,47 de la línea base de la mediana. Entre modelos el orden **no es estable**: en conteo no
  se distinguen.
- **Robustez:** en el test «lejano» (DINOv2 < 0,75, 2 554 imágenes) todos bajan unas 0,008, pero el orden
  se mantiene: YOLO26n − YOLO11n = +0,012 [0,007; 0,017].
- YOLO26n entrena unos 22 minutos más que los otros dos en la T4.

Detalle completo: `resultados_semillas/agregado/INFORME_AGREGADO.md` y
`resultados_semillas/sensibilidad/INFORME_SENSIBILIDAD.md`. Qué archivos hay y cómo regenerarlos:
`resultados_semillas/LEEME.md`.

---

## Histórico: corrida única del 9 de octubre (test con fuga; no usar)

Entrenamiento ejecutado en Kaggle el **2026-10-09**, versión 5 del notebook
`agajarnold/entrenamiento-epp-yolo26`. GPU Tesla T4.

### Protocolo

Idéntico para los tres modelos — es lo que hace válida la comparación.

| Parámetro | Valor |
|---|---|
| Épocas | 50 |
| Resolución | 640 px |
| Lote | 32 |
| Optimizador | auto → MuSGD (lr0 0,01). Aquí decía AdamW (lr 0,001667), que era un error: lo registran los `train_args` de los pesos |
| Semilla | 42 |
| Paciencia | 15 |
| Dispositivo | 1 × Tesla T4 |
| Datos | 14 729 train · 4 044 val · 2 171 test |

### Tabla comparativa — evaluación sobre el conjunto de prueba

| Modelo | Papel | mAP50 | mAP50-95 | Precisión | Recall | mAP50 casco | mAP50 chaleco | Parámetros | Min. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| yolov8n | Línea base simple | 0,8415 | 0,5215 | 0,7586 | 0,8253 | 0,9170 | 0,7661 | 3 138 246 | 120,4 |
| yolo11n | Comparador directo | 0,8473 | 0,5223 | 0,7647 | 0,8316 | 0,9181 | 0,7765 | 2 605 126 | 121,9 |
| **yolo26n** | **Modelo propuesto** | **0,8592** | **0,5322** | 0,7505 | **0,8526** | **0,9251** | **0,7933** | **2 534 372** | 132,9 |

### Lectura

**YOLO26n mejora la línea base en +0,0177 de mAP50 (+2,1 %) con un 19 % menos de parámetros.**
Mejor desempeño y modelo más ligero a la vez: es el argumento central del artículo.

**La ganancia se concentra en el chaleco**, que era la clase problemática: +0,0272 sobre la
línea base, frente a +0,0081 en casco. La mejora aparece justo donde los datos eran más débiles.

**Compromiso precisión-exhaustividad.** YOLO26n tiene la precisión más baja de los tres
(0,7505 frente a 0,7647 de YOLO11n) pero el recall más alto (0,8526). Detecta más y se
equivoca algo más al hacerlo.

Para seguridad en obra ese intercambio es favorable —un casco no detectado es peor que una
falsa alarma— y conecta con el argumento de asimetría de costes del estudio de *Buildings* 2026
que está en `referencias/_contexto_no_citados/C05_Real-Synthetic-Data-Mixing_Buildings-2026.pdf`.
**Debe declararse en la Discusión, no omitirse.**

**La brecha casco-chaleco persiste**: 0,9251 frente a 0,7933, unos 13 puntos. Es el reflejo
directo del desbalance 4,8:1 medido en los datos. Material para la sección de limitaciones.

### Archivos

| Ruta | Contenido |
|---|---|
| `resultados/entregables/comparativa_modelos.csv` | La tabla, en bruto |
| `resultados/entregables/protocolo.json` | Protocolo e hiperparámetros |
| `resultados/entregables/*_best.pt` | Pesos de los tres modelos |
| `resultados/entregables/*_results.csv` | Métricas época a época |
| `resultados/runs/<modelo>/` | Curvas de entrenamiento, matrices de confusión |
| `resultados/runs/<modelo>_test/` | Evaluación sobre el test |
| `despliegue/pesos/best.pt` | `yolo26n_best.pt`, desplegado en el VPS |

### Figuras disponibles para el artículo

En `resultados/runs/<modelo>/` y `<modelo>_test/`:

- `confusion_matrix_normalized.png` — matriz de confusión
- `results.png` — curvas de pérdida y métricas por época
- `BoxPR_curve.png` — curva precisión-exhaustividad
- `BoxF1_curve.png`, `BoxP_curve.png`, `BoxR_curve.png`
- `val_batch*_pred.jpg` — ejemplos de predicción

### Trazabilidad

Los resultados corresponden a la **versión 5** del notebook en Kaggle. El código, las salidas
y el registro completo quedan archivados ahí, y el dataset es
`agajarnold/epp-casco-chaleco-yolo26`, generado con `01_preparar_dataset.py`.
