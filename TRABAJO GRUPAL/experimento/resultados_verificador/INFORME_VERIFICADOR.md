# Verificador de cabeza · resultados de las semillas 7, 42, 123, 2026

Generado por `10_agregar_verificador.py`. Media ± sd entre semillas. Condiciones: **sin** = detector del paper; **con** = detector + verificador (θ en validación); **alto** = subir τ del casco hasta perder en validación lo mismo que el verificador. «Δ» = diferencia por semilla: media ± sd [mín; máx].

## Datos del verificador (recortes por clase)

| semilla | train casco | train sin_casco | razón train | val casco | val sin_casco | razón val |
|---|---|---|---|---|---|---|
| 7 | 34524 | 11508 | 3,0:1 | 8072 | 1974 | 4,1:1 |
| 42 | 34878 | 11626 | 3,0:1 | 8140 | 2014 | 4,0:1 |
| 123 | 34314 | 11438 | 3,0:1 | 8221 | 1959 | 4,2:1 |
| 2026 | 33852 | 11284 | 3,0:1 | 8417 | 1977 | 4,3:1 |

Detalle por fuente y tipo (semilla 7): train/casco/corpus/minado = 33413, train/casco/sh17/anotacion = 536, train/casco/sh17/minado = 575, train/sin_casco/sh17/anotacion = 8496, train/sin_casco/sh17/minado = 3012, val/casco/corpus/minado = 7734, val/casco/sh17/anotacion = 191, val/casco/sh17/minado = 147, val/sin_casco/sh17/anotacion = 1436, val/sin_casco/sh17/minado = 538

## Umbrales (elegidos en validación)

| semilla | τ F2 | θ | pérdida val (verificador) | τ alto | θ clásico | cascos val / sin_casco val |
|---|---|---|---|---|---|---|
| 7 | 0,130 | 0,1194 | 0,0099 | 0,144 | 0,8689 | 7158 / 341 |
| 42 | 0,130 | 0,3111 | 0,0099 | 0,142 | 0,8845 | 7138 / 311 |
| 123 | 0,145 | 0,2088 | 0,0100 | 0,159 | 0,8849 | 7015 / 291 |
| 2026 | 0,140 | 0,2132 | 0,0100 | 0,150 | 0,8777 | 7230 / 284 |

## Clasificación de candidatos (con τ de F2)

Cada candidato «casco» del detector con conf >= τ y etiqueta conocida. «Siempre casco» = la clase mayoritaria del entrenamiento: es lo que hace el detector sin verificador. Las tres reglas de descarte usan el mismo coste fijado en validación; la clásica es HOG + regresión logística sobre los mismos recortes.

### Validación

| método | exactitud | exactitud «siempre casco» | macro-F1 | macro-F1 «siempre casco» | P casco | R casco | P sin_casco | R sin_casco | n |
|---|---|---|---|---|---|---|---|---|---|
| verificador | 0,989 ± 0,000 | 0,959 ± 0,003 | 0,939 ± 0,003 | 0,489 ± 0,001 | 0,999 ± 0,000 | 0,990 ± 0,000 | 0,808 ± 0,012 | 0,977 ± 0,007 | 7499 |
| subir τ (alto) | 0,951 ± 0,003 | 0,959 ± 0,003 | 0,523 ± 0,005 | 0,489 ± 0,001 | 0,960 ± 0,003 | 0,990 ± 0,000 | 0,164 ± 0,031 | 0,045 ± 0,006 | 7499 |
| HOG + reg. logística (clásica) | 0,957 ± 0,002 | 0,959 ± 0,003 | 0,624 ± 0,014 | 0,489 ± 0,001 | 0,966 ± 0,002 | 0,990 ± 0,000 | 0,454 ± 0,044 | 0,193 ± 0,022 | 7499 |

Matriz del verificador, suma de las 4 semillas (filas = real, columnas = predicho):

| | pred. casco | pred. sin_casco |
|---|---|---|
| real casco | 28257 | 284 |
| real sin_casco | 29 | 1198 |

### Prueba SH17 (grupos no vistos)

| método | exactitud | exactitud «siempre casco» | macro-F1 | macro-F1 «siempre casco» | P casco | R casco | P sin_casco | R sin_casco | n |
|---|---|---|---|---|---|---|---|---|---|
| verificador | 0,910 ± 0,013 | 0,260 ± 0,019 | 0,885 ± 0,013 | 0,206 ± 0,012 | 0,822 ± 0,049 | 0,841 ± 0,039 | 0,943 ± 0,017 | 0,935 ± 0,023 | 420 |
| subir τ (alto) | 0,292 ± 0,016 | 0,260 ± 0,019 | 0,254 ± 0,010 | 0,206 ± 0,012 | 0,267 ± 0,018 | 0,990 ± 0,014 | 0,936 ± 0,088 | 0,046 ± 0,005 | 420 |
| HOG + reg. logística (clásica) | 0,413 ± 0,038 | 0,260 ± 0,019 | 0,408 ± 0,040 | 0,206 ± 0,012 | 0,299 ± 0,019 | 0,939 ± 0,031 | 0,913 ± 0,042 | 0,228 ± 0,054 | 420 |

Matriz del verificador, suma de las 4 semillas (filas = real, columnas = predicho):

| | pred. casco | pred. sin_casco |
|---|---|---|
| real casco | 346 | 65 |
| real sin_casco | 77 | 1102 |

## E1 · Prueba por grupos del corpus (3142 imágenes), τ de F2

La condición «sin» reproduce exactamente las cifras del paper (TP/FP/FN, conteo y AP por tamaño: assert en cada kernel). Sin etiqueta de cabeza descubierta en el corpus, E1 mide el **coste** del verificador (cascos reales perdidos) más que su beneficio.

| métrica | sin | con | alto | Δ con − sin | signo | Δ con − alto | signo |
|---|---|---|---|---|---|---|---|
| P casco | 0,747 ± 0,002 | 0,752 ± 0,002 | 0,757 ± 0,002 | +0,005 ± 0,001 [+0,004; +0,006] | 4↑ 0↓ de 4 | -0,005 ± 0,001 [-0,006; -0,005] | 0↑ 4↓ de 4 |
| R casco | 0,925 ± 0,001 | 0,917 ± 0,002 | 0,923 ± 0,001 | -0,008 ± 0,001 [-0,009; -0,007] | 0↑ 4↓ de 4 | -0,006 ± 0,001 [-0,007; -0,004] | 0↑ 4↓ de 4 |
| F1 casco | 0,827 ± 0,001 | 0,826 ± 0,001 | 0,832 ± 0,001 | -0,001 ± 0,001 [-0,001; +0,000] | 1↑ 3↓ de 4 | -0,006 ± 0,000 [-0,006; -0,005] | 0↑ 4↓ de 4 |
| F2 casco | 0,883 ± 0,001 | 0,878 ± 0,001 | 0,884 ± 0,001 | -0,005 ± 0,001 [-0,006; -0,004] | 0↑ 4↓ de 4 | -0,006 ± 0,001 [-0,007; -0,005] | 0↑ 4↓ de 4 |
| TP casco | 6620 ± 7 | 6561 ± 11 | 6604 ± 5 | -59 ± 8 [-66; -50] | 0↑ 4↓ de 4 | -44 ± 9 [-52; -31] | 0↑ 4↓ de 4 |
| FP casco | 2236 ± 18 | 2162 ± 24 | 2116 ± 20 | -74 ± 15 [-96; -64] | 0↑ 4↓ de 4 | +46 ± 10 [+35; +59] | 4↑ 0↓ de 4 |
| FN casco | 535 ± 7 | 594 ± 11 | 551 ± 5 | +59 ± 8 [+50; +66] | 4↑ 0↓ de 4 | +44 ± 9 [+31; +52] | 4↑ 0↓ de 4 |
| R chaleco (control) | 0,821 ± 0,010 | 0,821 ± 0,010 | 0,821 ± 0,010 | +0,000 ± 0,000 [+0,000; +0,000] | 0↑ 0↓ de 4 | +0,000 ± 0,000 [+0,000; +0,000] | 0↑ 0↓ de 4 |
| macro-F1 | 0,755 ± 0,003 | 0,754 ± 0,003 | 0,757 ± 0,003 | -0,000 ± 0,000 [-0,001; +0,000] | 1↑ 3↓ de 4 | -0,003 ± 0,000 [-0,003; -0,003] | 0↑ 4↓ de 4 |
| F2 casco · τ = 0,25 | 0,882 ± 0,004 | 0,876 ± 0,004 | 0,882 ± 0,004 | -0,006 ± 0,001 [-0,006; -0,005] | 0↑ 4↓ de 4 | -0,006 ± 0,001 [-0,006; -0,005] | 0↑ 4↓ de 4 |
| MAE conteo casco | 0,674 ± 0,007 | 0,670 ± 0,007 | 0,642 ± 0,008 | -0,004 ± 0,005 [-0,011; -0,001] | 0↑ 4↓ de 4 | +0,028 ± 0,003 [+0,024; +0,031] | 4↑ 0↓ de 4 |
| sesgo conteo casco | 0,541 ± 0,005 | 0,499 ± 0,010 | 0,498 ± 0,006 | -0,042 ± 0,007 [-0,052; -0,036] | 0↑ 4↓ de 4 | +0,001 ± 0,006 [-0,005; +0,009] | 2↑ 2↓ de 4 |
| MAE conteo casco · τ = 0,25 | 0,489 ± 0,012 | 0,497 ± 0,012 | 0,489 ± 0,012 | +0,009 ± 0,003 [+0,005; +0,012] | 4↑ 0↓ de 4 | +0,009 ± 0,003 [+0,005; +0,012] | 4↑ 0↓ de 4 |
| P casco · anotación completa | 0,827 ± 0,009 | 0,849 ± 0,006 | 0,838 ± 0,009 | +0,022 ± 0,007 [+0,015; +0,031] | 4↑ 0↓ de 4 | +0,011 ± 0,005 [+0,005; +0,015] | 4↑ 0↓ de 4 |
| R casco · anotación completa | 0,885 ± 0,005 | 0,862 ± 0,004 | 0,884 ± 0,006 | -0,023 ± 0,006 [-0,030; -0,016] | 0↑ 4↓ de 4 | -0,023 ± 0,007 [-0,030; -0,014] | 0↑ 4↓ de 4 |
| MAE conteo casco · anotación completa | 0,352 ± 0,035 | 0,356 ± 0,032 | 0,332 ± 0,029 | +0,004 ± 0,018 [-0,019; +0,022] | 2↑ 1↓ de 4 | +0,023 ± 0,005 [+0,016; +0,027] | 4↑ 0↓ de 4 |

### AP (pycocotools, maxDets 100) por clase y tamaño COCO

| clase | tamaño | AP50-95 sin | AP50-95 con | Δ | AP50 sin | AP50 con | Δ |
|---|---|---|---|---|---|---|---|
| casco | all | 0,522 ± 0,001 | 0,519 ± 0,001 | -0,003 ± 0,000 [-0,004; -0,003] | 0,894 ± 0,000 | 0,888 ± 0,002 | -0,006 ± 0,002 [-0,007; -0,004] |
| casco | small | 0,347 ± 0,004 | 0,346 ± 0,004 | -0,001 ± 0,001 [-0,002; -0,000] | 0,797 ± 0,004 | 0,794 ± 0,005 | -0,004 ± 0,002 [-0,006; -0,001] |
| casco | medium | 0,542 ± 0,002 | 0,540 ± 0,002 | -0,002 ± 0,001 [-0,002; -0,001] | 0,912 ± 0,002 | 0,909 ± 0,003 | -0,003 ± 0,002 [-0,006; -0,001] |
| casco | large | 0,643 ± 0,003 | 0,633 ± 0,003 | -0,011 ± 0,001 [-0,011; -0,010] | 0,942 ± 0,002 | 0,924 ± 0,003 | -0,017 ± 0,003 [-0,019; -0,014] |
| chaleco | all | 0,488 ± 0,004 | 0,488 ± 0,004 | -0,000 ± 0,000 [-0,000; -0,000] | 0,766 ± 0,006 | 0,766 ± 0,006 | -0,000 ± 0,000 [-0,000; -0,000] |
| chaleco | small | 0,125 ± 0,036 | 0,125 ± 0,036 | -0,000 ± 0,000 [-0,000; +0,000] | 0,386 ± 0,048 | 0,386 ± 0,048 | -0,000 ± 0,000 [-0,000; +0,000] |
| chaleco | medium | 0,382 ± 0,005 | 0,382 ± 0,005 | -0,000 ± 0,000 [-0,000; -0,000] | 0,687 ± 0,007 | 0,687 ± 0,007 | -0,000 ± 0,000 [-0,000; -0,000] |
| chaleco | large | 0,550 ± 0,003 | 0,550 ± 0,003 | -0,000 ± 0,000 [-0,000; +0,000] | 0,813 ± 0,008 | 0,813 ± 0,008 | -0,000 ± 0,000 [-0,000; +0,000] |

## E2 · Prueba de SH17 (grupos no vistos por ningún modelo), τ de F2

«Cabezas tomadas por casco»: cabezas sin casco con el centro de un casco predicho dentro. «Exhaustividad del casco»: cascos anotados con un casco predicho a IoU >= 0,3. IC 95 %: bootstrap que remuestrea grupos completos de SH17 (grupos_sh17.csv), B = 1000, mismos índices en todas las semillas.

| métrica | alto de cabeza a 640 px | n | sin | con | alto | Δ con − sin [IC 95 %] | Δ con − alto [IC 95 %] |
|---|---|---|---|---|---|---|---|
| cabezas tomadas por casco | todas | 1302 | 0,204 ± 0,018 | 0,013 ± 0,005 | 0,197 ± 0,018 | -0,191 [-0,215; -0,168] | -0,184 [-0,208; -0,162] |
| cabezas tomadas por casco | <32 | 357 | 0,138 ± 0,011 | 0,007 ± 0,005 | 0,130 ± 0,013 | -0,131 [-0,187; -0,089] | -0,123 [-0,178; -0,083] |
| cabezas tomadas por casco | 32-96 | 484 | 0,241 ± 0,021 | 0,021 ± 0,007 | 0,232 ± 0,022 | -0,220 [-0,258; -0,184] | -0,212 [-0,249; -0,175] |
| cabezas tomadas por casco | >=96 | 461 | 0,217 ± 0,033 | 0,011 ± 0,004 | 0,213 ± 0,029 | -0,207 [-0,238; -0,178] | -0,202 [-0,232; -0,174] |
| exhaustividad del casco | todas | 120 | 0,792 ± 0,007 | 0,671 ± 0,028 | 0,790 ± 0,010 | -0,121 [-0,178; -0,071] | -0,119 [-0,175; -0,069] |
| exhaustividad del casco | <32 | 65 | 0,650 ± 0,008 | 0,538 ± 0,031 | 0,646 ± 0,013 | -0,112 [-0,190; -0,050] | -0,108 [-0,186; -0,048] |
| exhaustividad del casco | 32-96 | 48 | 0,969 ± 0,012 | 0,823 ± 0,036 | 0,969 ± 0,012 | -0,146 [-0,250; -0,064] | -0,146 [-0,250; -0,064] |
| exhaustividad del casco | >=96 | 7 | 0,893 ± 0,071 | 0,857 ± 0,000 | 0,893 ± 0,071 | -0,036 [-0,125; +0,000] | -0,036 [-0,125; +0,000] |

Figuras por semilla en `semilla_<S>/figuras/`: compromiso pérdida ↔ rechazo en validación (verificador vs subir τ), curva de θ, y mosaicos de peores casos en la prueba de SH17.

## E3 · Conjunto de desafío (fotos de Wikimedia, anotación cerrada; verificadores sin reentrenar)

210 fotos. «Cabezas tomadas por casco»: cabezas descubiertas con el centro de un casco predicho (conf >= τ de F2) dentro. Cascos y chalecos detectados: IoU >= 0,5. IC 95 %: bootstrap por FOTO, B = 1000, mismos índices en todas las semillas.

| métrica | subconjunto | n | sin | con | alto | Δ con − sin [IC 95 %] | Δ con − alto [IC 95 %] |
|---|---|---|---|---|---|---|---|
| cabezas tomadas por casco | todas | 451 | 0,310 ± 0,008 | 0,052 ± 0,007 | 0,304 ± 0,010 | -0,259 [-0,323; -0,212] | -0,253 [-0,315; -0,207] |
| cabezas tomadas por casco | calvo | 105 | 0,336 ± 0,028 | 0,012 ± 0,009 | 0,321 ± 0,038 | -0,324 [-0,427; -0,236] | -0,310 [-0,410; -0,224] |
| cabezas tomadas por casco | cabello | 133 | 0,103 ± 0,013 | 0,034 ± 0,013 | 0,103 ± 0,013 | -0,070 [-0,127; -0,029] | -0,070 [-0,127; -0,029] |
| cabezas tomadas por casco | gorra | 115 | 0,350 ± 0,011 | 0,048 ± 0,021 | 0,346 ± 0,018 | -0,302 [-0,474; -0,193] | -0,298 [-0,467; -0,190] |
| cabezas tomadas por casco | sombrero | 90 | 0,564 ± 0,011 | 0,133 ± 0,029 | 0,556 ± 0,016 | -0,431 [-0,591; -0,314] | -0,422 [-0,581; -0,306] |
| cabezas tomadas por casco | casco | 8 | 0,000 ± 0,000 | 0,000 ± 0,000 | 0,000 ± 0,000 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| cabezas tomadas por casco | encuadre cerca | 276 | 0,351 ± 0,024 | 0,043 ± 0,009 | 0,342 ± 0,028 | -0,308 [-0,390; -0,245] | -0,299 [-0,378; -0,238] |
| cabezas tomadas por casco | encuadre lejos | 175 | 0,246 ± 0,026 | 0,064 ± 0,016 | 0,244 ± 0,024 | -0,181 [-0,280; -0,121] | -0,180 [-0,278; -0,121] |
| cascos detectados | todas | 135 | 0,878 ± 0,015 | 0,793 ± 0,028 | 0,872 ± 0,009 | -0,085 [-0,161; -0,041] | -0,080 [-0,154; -0,036] |
| cascos detectados | cabello | 2 | 0,750 ± 0,289 | 0,750 ± 0,289 | 0,750 ± 0,289 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| cascos detectados | casco | 133 | 0,880 ± 0,014 | 0,793 ± 0,031 | 0,874 ± 0,007 | -0,086 [-0,164; -0,042] | -0,081 [-0,157; -0,036] |
| cascos detectados | encuadre cerca | 19 | 0,829 ± 0,079 | 0,803 ± 0,090 | 0,829 ± 0,079 | -0,026 [-0,072; +0,000] | -0,026 [-0,072; +0,000] |
| cascos detectados | encuadre lejos | 116 | 0,886 ± 0,013 | 0,791 ± 0,037 | 0,879 ± 0,007 | -0,095 [-0,185; -0,044] | -0,088 [-0,176; -0,038] |
| chalecos detectados | todas | 215 | 0,860 ± 0,017 | 0,860 ± 0,017 | 0,860 ± 0,017 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| chalecos detectados | calvo | 1 | 1,000 ± 0,000 | 1,000 ± 0,000 | 1,000 ± 0,000 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| chalecos detectados | cabello | 68 | 0,893 ± 0,037 | 0,893 ± 0,037 | 0,893 ± 0,037 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| chalecos detectados | gorra | 27 | 0,815 ± 0,052 | 0,815 ± 0,052 | 0,815 ± 0,052 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| chalecos detectados | casco | 119 | 0,851 ± 0,024 | 0,851 ± 0,024 | 0,851 ± 0,024 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| chalecos detectados | encuadre cerca | 47 | 0,872 ± 0,017 | 0,872 ± 0,017 | 0,872 ± 0,017 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| chalecos detectados | encuadre lejos | 168 | 0,857 ± 0,020 | 0,857 ± 0,020 | 0,857 ± 0,020 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| fotos sin chaleco con chaleco predicho | todas | 144 | 0,156 ± 0,020 | 0,156 ± 0,020 | 0,156 ± 0,020 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| fotos sin chaleco con chaleco predicho | calvo | 60 | 0,137 ± 0,028 | 0,137 ± 0,028 | 0,137 ± 0,028 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| fotos sin chaleco con chaleco predicho | cabello | 5 | 0,250 ± 0,100 | 0,250 ± 0,100 | 0,250 ± 0,100 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| fotos sin chaleco con chaleco predicho | gorra | 26 | 0,250 ± 0,080 | 0,250 ± 0,080 | 0,250 ± 0,080 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| fotos sin chaleco con chaleco predicho | sombrero | 49 | 0,133 ± 0,042 | 0,133 ± 0,042 | 0,133 ± 0,042 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| fotos sin chaleco con chaleco predicho | casco | 4 | 0,000 ± 0,000 | 0,000 ± 0,000 | 0,000 ± 0,000 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| fotos sin chaleco con chaleco predicho | encuadre cerca | 115 | 0,157 ± 0,026 | 0,157 ± 0,026 | 0,157 ± 0,026 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |
| fotos sin chaleco con chaleco predicho | encuadre lejos | 29 | 0,155 ± 0,020 | 0,155 ± 0,020 | 0,155 ± 0,020 | +0,000 [+0,000; +0,000] | +0,000 [+0,000; +0,000] |

