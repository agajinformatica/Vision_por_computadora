# Análisis de sensibilidad por similitud con train (DINOv2)

Generado 2026-12-05 02:20 · semillas [42, 7, 123, 2026] · 3142 imágenes de test · B = 1000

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

## mAP50-95 (media ± sd entre 4 semillas)

| subconjunto | YOLOv8n | YOLO11n | YOLO26n | YOLO26n − YOLO11n | YOLO26n − YOLOv8n | YOLO11n − YOLOv8n |
|---|---:|---:|---:|---:|---:|---:|
| completo | 0,486 ± 0,001 | 0,493 ± 0,002 | 0,505 ± 0,002 | +0,012 (4/4 semillas > 0) | +0,019 (4/4 semillas > 0) | +0,007 (4/4 semillas > 0) |
| lejano (<0.75) | 0,477 ± 0,001 | 0,485 ± 0,002 | 0,497 ± 0,003 | +0,012 (4/4 semillas > 0) | +0,020 (4/4 semillas > 0) | +0,008 (4/4 semillas > 0) |
| cercano (≥0.75) | 0,528 ± 0,004 | 0,530 ± 0,002 | 0,542 ± 0,006 | +0,012 (4/4 semillas > 0) | +0,014 (4/4 semillas > 0) | +0,002 (3/4 semillas > 0) |
| banda [0.00, 0.65) | 0,485 ± 0,002 | 0,496 ± 0,005 | 0,506 ± 0,001 | +0,009 (4/4 semillas > 0) | +0,021 (4/4 semillas > 0) | +0,011 (4/4 semillas > 0) |
| banda [0.65, 0.75) | 0,473 ± 0,004 | 0,479 ± 0,003 | 0,493 ± 0,004 | +0,014 (4/4 semillas > 0) | +0,020 (4/4 semillas > 0) | +0,006 (3/4 semillas > 0) |
| banda [0.75, 0.85) | 0,520 ± 0,003 | 0,524 ± 0,002 | 0,535 ± 0,006 | +0,011 (4/4 semillas > 0) | +0,015 (4/4 semillas > 0) | +0,004 (3/4 semillas > 0) |
| banda [0.85, 1.00] | 0,619 ± 0,008 | 0,607 ± 0,007 | 0,629 ± 0,001 | +0,023 (4/4 semillas > 0) | +0,011 (4/4 semillas > 0) | -0,012 (0/4 semillas > 0) |

## mAP50 (media ± sd entre 4 semillas)

| subconjunto | YOLOv8n | YOLO11n | YOLO26n | YOLO26n − YOLO11n | YOLO26n − YOLOv8n | YOLO11n − YOLOv8n |
|---|---:|---:|---:|---:|---:|---:|
| completo | 0,810 ± 0,002 | 0,815 ± 0,004 | 0,830 ± 0,003 | +0,015 (4/4 semillas > 0) | +0,020 (4/4 semillas > 0) | +0,005 (4/4 semillas > 0) |
| lejano (<0.75) | 0,800 ± 0,001 | 0,807 ± 0,003 | 0,822 ± 0,004 | +0,015 (4/4 semillas > 0) | +0,022 (4/4 semillas > 0) | +0,007 (4/4 semillas > 0) |
| cercano (≥0.75) | 0,857 ± 0,003 | 0,852 ± 0,006 | 0,867 ± 0,002 | +0,015 (4/4 semillas > 0) | +0,010 (4/4 semillas > 0) | -0,005 (0/4 semillas > 0) |
| banda [0.00, 0.65) | 0,807 ± 0,003 | 0,819 ± 0,009 | 0,831 ± 0,004 | +0,012 (4/4 semillas > 0) | +0,024 (4/4 semillas > 0) | +0,012 (3/4 semillas > 0) |
| banda [0.65, 0.75) | 0,797 ± 0,002 | 0,800 ± 0,004 | 0,818 ± 0,005 | +0,018 (4/4 semillas > 0) | +0,021 (4/4 semillas > 0) | +0,003 (3/4 semillas > 0) |
| banda [0.75, 0.85) | 0,849 ± 0,004 | 0,845 ± 0,004 | 0,859 ± 0,003 | +0,015 (4/4 semillas > 0) | +0,011 (4/4 semillas > 0) | -0,004 (0/4 semillas > 0) |
| banda [0.85, 1.00] | 0,919 ± 0,008 | 0,899 ± 0,014 | 0,917 ± 0,011 | +0,019 (4/4 semillas > 0) | -0,002 (1/4 semillas > 0) | -0,021 (0/4 semillas > 0) |

## AP50-95_chaleco (media ± sd entre 4 semillas)

| subconjunto | YOLOv8n | YOLO11n | YOLO26n | YOLO26n − YOLO11n | YOLO26n − YOLOv8n | YOLO11n − YOLOv8n |
|---|---:|---:|---:|---:|---:|---:|
| completo | 0,460 ± 0,001 | 0,467 ± 0,004 | 0,488 ± 0,004 | +0,021 (4/4 semillas > 0) | +0,029 (4/4 semillas > 0) | +0,007 (4/4 semillas > 0) |
| lejano (<0.75) | 0,441 ± 0,002 | 0,450 ± 0,005 | 0,472 ± 0,006 | +0,022 (4/4 semillas > 0) | +0,031 (4/4 semillas > 0) | +0,009 (4/4 semillas > 0) |
| cercano (≥0.75) | 0,541 ± 0,007 | 0,539 ± 0,003 | 0,558 ± 0,010 | +0,019 (4/4 semillas > 0) | +0,017 (4/4 semillas > 0) | -0,002 (2/4 semillas > 0) |
| banda [0.00, 0.65) | 0,451 ± 0,005 | 0,466 ± 0,011 | 0,484 ± 0,003 | +0,018 (4/4 semillas > 0) | +0,033 (4/4 semillas > 0) | +0,015 (3/4 semillas > 0) |
| banda [0.65, 0.75) | 0,437 ± 0,006 | 0,442 ± 0,005 | 0,467 ± 0,007 | +0,025 (4/4 semillas > 0) | +0,030 (4/4 semillas > 0) | +0,005 (3/4 semillas > 0) |
| banda [0.75, 0.85) | 0,530 ± 0,005 | 0,532 ± 0,003 | 0,549 ± 0,011 | +0,017 (4/4 semillas > 0) | +0,019 (4/4 semillas > 0) | +0,002 (3/4 semillas > 0) |
| banda [0.85, 1.00] | 0,639 ± 0,019 | 0,616 ± 0,015 | 0,643 ± 0,005 | +0,026 (4/4 semillas > 0) | +0,003 (2/4 semillas > 0) | -0,023 (0/4 semillas > 0) |

## AP50-95_casco (media ± sd entre 4 semillas)

| subconjunto | YOLOv8n | YOLO11n | YOLO26n | YOLO26n − YOLO11n | YOLO26n − YOLOv8n | YOLO11n − YOLOv8n |
|---|---:|---:|---:|---:|---:|---:|
| completo | 0,513 ± 0,001 | 0,519 ± 0,002 | 0,522 ± 0,001 | +0,003 (4/4 semillas > 0) | +0,009 (4/4 semillas > 0) | +0,006 (4/4 semillas > 0) |
| lejano (<0.75) | 0,513 ± 0,002 | 0,520 ± 0,001 | 0,522 ± 0,000 | +0,003 (4/4 semillas > 0) | +0,009 (4/4 semillas > 0) | +0,007 (4/4 semillas > 0) |
| cercano (≥0.75) | 0,514 ± 0,001 | 0,520 ± 0,001 | 0,525 ± 0,004 | +0,005 (3/4 semillas > 0) | +0,011 (4/4 semillas > 0) | +0,006 (4/4 semillas > 0) |
| banda [0.00, 0.65) | 0,519 ± 0,002 | 0,526 ± 0,002 | 0,528 ± 0,002 | +0,001 (2/4 semillas > 0) | +0,009 (4/4 semillas > 0) | +0,008 (4/4 semillas > 0) |
| banda [0.65, 0.75) | 0,510 ± 0,003 | 0,516 ± 0,002 | 0,519 ± 0,002 | +0,004 (4/4 semillas > 0) | +0,010 (4/4 semillas > 0) | +0,006 (4/4 semillas > 0) |
| banda [0.75, 0.85) | 0,511 ± 0,001 | 0,516 ± 0,002 | 0,521 ± 0,004 | +0,005 (3/4 semillas > 0) | +0,010 (4/4 semillas > 0) | +0,006 (4/4 semillas > 0) |
| banda [0.85, 1.00] | 0,598 ± 0,005 | 0,597 ± 0,011 | 0,616 ± 0,006 | +0,019 (3/4 semillas > 0) | +0,018 (4/4 semillas > 0) | -0,001 (2/4 semillas > 0) |

## IC 95 % bootstrap de la diferencia en el test lejano (2554 imágenes)

Se remuestrean los 1054 grupos (escena o copias conectadas) del test lejano con reposición (mismos índices para todas las semillas y modelos); en cada remuestreo se promedia la diferencia entre semillas. Recoge sólo la variabilidad por las imágenes de test, no la de entrenamiento.

| métrica | par | diferencia media | IC 95 % | P(dif > 0) |
|---|---|---:|---|---:|
| mAP50-95 | YOLO26n − YOLO11n | +0,0122 | [+0,0073; +0,0173] | 1,00 |
| mAP50-95 | YOLO26n − YOLOv8n | +0,0202 | [+0,0149; +0,0262] | 1,00 |
| mAP50-95 | YOLO11n − YOLOv8n | +0,0080 | [+0,0033; +0,0128] | 1,00 |
| AP50-95_chaleco | YOLO26n − YOLO11n | +0,0219 | [+0,0132; +0,0301] | 1,00 |
| AP50-95_chaleco | YOLO26n − YOLOv8n | +0,0312 | [+0,0216; +0,0402] | 1,00 |
| AP50-95_chaleco | YOLO11n − YOLOv8n | +0,0094 | [-0,0000; +0,0179] | 0,97 |
| AP50-95_casco | YOLO26n − YOLO11n | +0,0025 | [-0,0007; +0,0061] | 0,93 |
| AP50-95_casco | YOLO26n − YOLOv8n | +0,0092 | [+0,0048; +0,0144] | 1,00 |
| AP50-95_casco | YOLO11n − YOLOv8n | +0,0067 | [+0,0028; +0,0109] | 1,00 |

## Lectura

- Orden por mAP50-95 medio: completo YOLO26n > YOLO11n > YOLOv8n; lejano YOLO26n > YOLO11n > YOLOv8n (se mantiene).
- YOLOv8n: 0,486 en el test completo y 0,477 en el lejano (-0,009).
- YOLO11n: 0,493 en el test completo y 0,485 en el lejano (-0,008).
- YOLO26n: 0,505 en el test completo y 0,497 en el lejano (-0,008).
- YOLO26n − YOLO11n en el test lejano: +0,0122, IC 95 % sin el cero.
- YOLO26n − YOLOv8n en el test lejano: +0,0202, IC 95 % sin el cero.
- YOLO11n − YOLOv8n en el test lejano: +0,0080, IC 95 % sin el cero.

Limitaciones: el corte de similitud es una elección del análisis (se muestran también las bandas); DINOv2 mide parecido visual global, no identidad de escena; las bandas pequeñas tienen AP ruidoso.
