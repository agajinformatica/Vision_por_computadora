# Análisis de sensibilidad por similitud con train (DINOv2)

Generado 2026-12-04 19:33 · semillas [42, 7] · 3142 imágenes de test · B = 1000

Cada imagen de test se sitúa por su similitud coseno máxima (DINOv2 ViT-S/14, con volteo) con cualquier imagen de train+val. Referencia: entre parejas train–train la mediana es 0,88 (train contiene copias aumentadas). Post hoc: mismas predicciones, sin reentrenar.

## Tamaño de cada subconjunto

| subconjunto | imágenes | cascos | chalecos |
|---|---:|---:|---:|
| completo | 3142 | 7155 | 1477 |
| lejano (<0.75) | 2554 | 5874 | 1207 |
| cercano (≥0.75) | 588 | 1281 | 270 |
| banda [0.00, 0.65) | 1168 | 2513 | 453 |
| banda [0.65, 0.75) | 1386 | 3361 | 754 |
| banda [0.75, 0.85) | 548 | 1227 | 246 |
| banda [0.85, 1.00] | 40 | 54 | 24 |

## mAP50-95 (media ± sd entre 2 semillas)

| subconjunto | YOLOv8n | YOLO11n | YOLO26n | YOLO26n − YOLO11n | YOLO26n − YOLOv8n | YOLO11n − YOLOv8n |
|---|---:|---:|---:|---:|---:|---:|
| completo | 0,487 ± 0,000 | 0,495 ± 0,001 | 0,504 ± 0,001 | +0,009 (2/2 semillas > 0) | +0,017 (2/2 semillas > 0) | +0,008 (2/2 semillas > 0) |
| lejano (<0.75) | 0,477 ± 0,002 | 0,487 ± 0,000 | 0,495 ± 0,001 | +0,008 (2/2 semillas > 0) | +0,017 (2/2 semillas > 0) | +0,010 (2/2 semillas > 0) |
| cercano (≥0.75) | 0,529 ± 0,006 | 0,530 ± 0,002 | 0,543 ± 0,009 | +0,013 (2/2 semillas > 0) | +0,014 (2/2 semillas > 0) | +0,002 (1/2 semillas > 0) |
| banda [0.00, 0.65) | 0,484 ± 0,003 | 0,499 ± 0,002 | 0,505 ± 0,000 | +0,006 (2/2 semillas > 0) | +0,021 (2/2 semillas > 0) | +0,015 (2/2 semillas > 0) |
| banda [0.65, 0.75) | 0,474 ± 0,005 | 0,481 ± 0,000 | 0,490 ± 0,001 | +0,009 (2/2 semillas > 0) | +0,015 (2/2 semillas > 0) | +0,006 (2/2 semillas > 0) |
| banda [0.75, 0.85) | 0,522 ± 0,005 | 0,524 ± 0,004 | 0,536 ± 0,010 | +0,012 (2/2 semillas > 0) | +0,014 (2/2 semillas > 0) | +0,003 (1/2 semillas > 0) |
| banda [0.85, 1.00] | 0,621 ± 0,013 | 0,611 ± 0,001 | 0,629 ± 0,001 | +0,019 (2/2 semillas > 0) | +0,009 (2/2 semillas > 0) | -0,010 (0/2 semillas > 0) |

## mAP50 (media ± sd entre 2 semillas)

| subconjunto | YOLOv8n | YOLO11n | YOLO26n | YOLO26n − YOLO11n | YOLO26n − YOLOv8n | YOLO11n − YOLOv8n |
|---|---:|---:|---:|---:|---:|---:|
| completo | 0,812 ± 0,001 | 0,817 ± 0,000 | 0,829 ± 0,004 | +0,011 (2/2 semillas > 0) | +0,017 (2/2 semillas > 0) | +0,006 (2/2 semillas > 0) |
| lejano (<0.75) | 0,801 ± 0,000 | 0,809 ± 0,001 | 0,820 ± 0,006 | +0,011 (2/2 semillas > 0) | +0,019 (2/2 semillas > 0) | +0,008 (2/2 semillas > 0) |
| cercano (≥0.75) | 0,859 ± 0,003 | 0,856 ± 0,003 | 0,867 ± 0,002 | +0,011 (2/2 semillas > 0) | +0,008 (2/2 semillas > 0) | -0,003 (0/2 semillas > 0) |
| banda [0.00, 0.65) | 0,808 ± 0,000 | 0,821 ± 0,006 | 0,832 ± 0,006 | +0,011 (2/2 semillas > 0) | +0,024 (2/2 semillas > 0) | +0,013 (2/2 semillas > 0) |
| banda [0.65, 0.75) | 0,798 ± 0,001 | 0,803 ± 0,000 | 0,814 ± 0,004 | +0,011 (2/2 semillas > 0) | +0,016 (2/2 semillas > 0) | +0,005 (2/2 semillas > 0) |
| banda [0.75, 0.85) | 0,852 ± 0,003 | 0,848 ± 0,001 | 0,859 ± 0,004 | +0,010 (2/2 semillas > 0) | +0,007 (2/2 semillas > 0) | -0,003 (0/2 semillas > 0) |
| banda [0.85, 1.00] | 0,918 ± 0,013 | 0,908 ± 0,007 | 0,924 ± 0,011 | +0,016 (2/2 semillas > 0) | +0,007 (1/2 semillas > 0) | -0,010 (0/2 semillas > 0) |

## AP50-95_chaleco (media ± sd entre 2 semillas)

| subconjunto | YOLOv8n | YOLO11n | YOLO26n | YOLO26n − YOLO11n | YOLO26n − YOLOv8n | YOLO11n − YOLOv8n |
|---|---:|---:|---:|---:|---:|---:|
| completo | 0,460 ± 0,001 | 0,470 ± 0,001 | 0,485 ± 0,001 | +0,015 (2/2 semillas > 0) | +0,025 (2/2 semillas > 0) | +0,010 (2/2 semillas > 0) |
| lejano (<0.75) | 0,440 ± 0,003 | 0,454 ± 0,001 | 0,467 ± 0,001 | +0,013 (2/2 semillas > 0) | +0,027 (2/2 semillas > 0) | +0,014 (2/2 semillas > 0) |
| cercano (≥0.75) | 0,544 ± 0,010 | 0,540 ± 0,003 | 0,562 ± 0,012 | +0,022 (2/2 semillas > 0) | +0,019 (2/2 semillas > 0) | -0,004 (1/2 semillas > 0) |
| banda [0.00, 0.65) | 0,449 ± 0,004 | 0,471 ± 0,006 | 0,481 ± 0,002 | +0,010 (2/2 semillas > 0) | +0,032 (2/2 semillas > 0) | +0,022 (2/2 semillas > 0) |
| banda [0.65, 0.75) | 0,437 ± 0,008 | 0,446 ± 0,001 | 0,461 ± 0,003 | +0,015 (2/2 semillas > 0) | +0,024 (2/2 semillas > 0) | +0,009 (2/2 semillas > 0) |
| banda [0.75, 0.85) | 0,532 ± 0,007 | 0,533 ± 0,005 | 0,552 ± 0,015 | +0,019 (2/2 semillas > 0) | +0,020 (2/2 semillas > 0) | +0,000 (1/2 semillas > 0) |
| banda [0.85, 1.00] | 0,647 ± 0,026 | 0,617 ± 0,006 | 0,646 ± 0,006 | +0,029 (2/2 semillas > 0) | -0,001 (1/2 semillas > 0) | -0,030 (0/2 semillas > 0) |

## AP50-95_casco (media ± sd entre 2 semillas)

| subconjunto | YOLOv8n | YOLO11n | YOLO26n | YOLO26n − YOLO11n | YOLO26n − YOLOv8n | YOLO11n − YOLOv8n |
|---|---:|---:|---:|---:|---:|---:|
| completo | 0,514 ± 0,000 | 0,519 ± 0,000 | 0,522 ± 0,000 | +0,003 (2/2 semillas > 0) | +0,008 (2/2 semillas > 0) | +0,005 (2/2 semillas > 0) |
| lejano (<0.75) | 0,515 ± 0,000 | 0,520 ± 0,000 | 0,522 ± 0,001 | +0,003 (2/2 semillas > 0) | +0,008 (2/2 semillas > 0) | +0,005 (2/2 semillas > 0) |
| cercano (≥0.75) | 0,514 ± 0,002 | 0,520 ± 0,001 | 0,524 ± 0,005 | +0,004 (1/2 semillas > 0) | +0,010 (2/2 semillas > 0) | +0,007 (2/2 semillas > 0) |
| banda [0.00, 0.65) | 0,519 ± 0,002 | 0,526 ± 0,002 | 0,529 ± 0,002 | +0,003 (1/2 semillas > 0) | +0,010 (2/2 semillas > 0) | +0,007 (2/2 semillas > 0) |
| banda [0.65, 0.75) | 0,512 ± 0,002 | 0,516 ± 0,002 | 0,518 ± 0,000 | +0,003 (2/2 semillas > 0) | +0,006 (2/2 semillas > 0) | +0,004 (2/2 semillas > 0) |
| banda [0.75, 0.85) | 0,511 ± 0,002 | 0,516 ± 0,002 | 0,520 ± 0,005 | +0,004 (1/2 semillas > 0) | +0,009 (2/2 semillas > 0) | +0,005 (2/2 semillas > 0) |
| banda [0.85, 1.00] | 0,594 ± 0,001 | 0,605 ± 0,005 | 0,613 ± 0,008 | +0,008 (1/2 semillas > 0) | +0,019 (2/2 semillas > 0) | +0,011 (2/2 semillas > 0) |

## IC 95 % bootstrap de la diferencia en el test lejano (2554 imágenes)

Se remuestrean los 1054 grupos (escena o copias conectadas) del test lejano con reposición (mismos índices para todas las semillas y modelos); en cada remuestreo se promedia la diferencia entre semillas. Recoge sólo la variabilidad por las imágenes de test, no la de entrenamiento.

| métrica | par | diferencia media | IC 95 % | P(dif > 0) |
|---|---|---:|---|---:|
| mAP50-95 | YOLO26n − YOLO11n | +0,0078 | [+0,0027; +0,0134] | 1,00 |
| mAP50-95 | YOLO26n − YOLOv8n | +0,0174 | [+0,0111; +0,0238] | 1,00 |
| mAP50-95 | YOLO11n − YOLOv8n | +0,0097 | [+0,0041; +0,0155] | 1,00 |
| AP50-95_chaleco | YOLO26n − YOLO11n | +0,0130 | [+0,0040; +0,0226] | 1,00 |
| AP50-95_chaleco | YOLO26n − YOLOv8n | +0,0273 | [+0,0167; +0,0371] | 1,00 |
| AP50-95_chaleco | YOLO11n − YOLOv8n | +0,0143 | [+0,0043; +0,0243] | 1,00 |
| AP50-95_casco | YOLO26n − YOLO11n | +0,0025 | [-0,0011; +0,0066] | 0,91 |
| AP50-95_casco | YOLO26n − YOLOv8n | +0,0075 | [+0,0025; +0,0137] | 1,00 |
| AP50-95_casco | YOLO11n − YOLOv8n | +0,0050 | [+0,0005; +0,0098] | 0,99 |

## Lectura

- Orden por mAP50-95 medio: completo YOLO26n > YOLO11n > YOLOv8n; lejano YOLO26n > YOLO11n > YOLOv8n (se mantiene).
- YOLOv8n: 0,487 en el test completo y 0,477 en el lejano (-0,009).
- YOLO11n: 0,495 en el test completo y 0,487 en el lejano (-0,008).
- YOLO26n: 0,504 en el test completo y 0,495 en el lejano (-0,009).
- YOLO26n − YOLO11n en el test lejano: +0,0078, IC 95 % sin el cero.
- YOLO26n − YOLOv8n en el test lejano: +0,0174, IC 95 % sin el cero.
- YOLO11n − YOLOv8n en el test lejano: +0,0097, IC 95 % sin el cero.

Limitaciones: el corte de similitud es una elección del análisis (se muestran también las bandas); DINOv2 mide parecido visual global, no identidad de escena; las bandas pequeñas tienen AP ruidoso.
