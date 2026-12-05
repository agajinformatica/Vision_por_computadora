# Informe agregado: YOLOv8n, YOLO11n y YOLO26n en casco y chaleco, varias semillas

Generado el 2026-12-05 02:19 con `06_agregar_semillas.py`. Semillas leídas: 42, 7, 123, 2026. Todas las métricas son sobre el test limpio y en tanto por uno.

> Todas las comprobaciones de validez pasaron.

## 1 · Comprobaciones de validez

| comprobación | resultado | detalle |
|---|---|---|
| Semillas esperadas presentes | OK | esperadas [42, 7, 123, 2026]; presentes [7, 42, 123, 2026] |
| Una carpeta por semilla (sin repetidas) | OK | sin repetidas |
| Esquema del JSON | OK | esquema esperado epp-semillas/2; encontrado {123: 'epp-semillas/2', 2026: 'epp-semillas/2', 42: 'epp-semillas/2', 7: 'epp-semillas/2'} |
| prueba_rapida == False | OK | prueba_rapida por semilla: {123: False, 2026: False, 42: False, 7: False} |
| Sin errores registrados (`errores` vacío) | OK | nº de errores por semilla: {123: 0, 2026: 0, 42: 0, 7: 0} |
| Los 3 modelos evaluados en cada semilla | OK | modelos evaluados: 123: 3/3; 2026: 3/3; 42: 3/3; 7: 3/3 |
| Mismo sha1 de la lista train.txt | OK | e31d3b48bb5555a54280d247636037c153a055ad en todas |
| Mismo sha1 de la lista val.txt | OK | 09811c4e0c312fe55af60b2f0a96f5ea67767eeb en todas |
| Mismo sha1 de la lista test.txt | OK | befa363b9b2fd75de5449c38c045a1309c182542 en todas |
| Misma versión de ultralytics | OK | 8.4.226 en todas |
| Misma GPU | OK | Tesla T4 en todas |
| La GPU es una Tesla T4 (como 03) | OK | GPU: ['Tesla T4'] |
| Misma versión de torch | OK | igual en todas |
| Misma versión de cuda | OK | igual en todas |
| Misma versión de pycocotools | OK | igual en todas |
| Misma versión de python | OK | igual en todas |
| Mismo protocolo de entrenamiento (salvo la semilla) | OK | {"epochs": 50, "imgsz": 640, "batch": 32, "optimizer": "auto", "patience": 15, "device": 0, "workers": 4, "val": true, "plots": true, "exist_ok": true} |
| protocolo.seed coincide con la semilla del archivo | OK | coincide en todas |
| Misma configuración de evaluación | OK | igual en todas |
| Optimizador registrado en cada modelo y semilla | OK | registrado |
| Mismo optimizador y lr0 por modelo entre semillas | OK | {'yolov8n': 'MuSGD', 'yolo11n': 'MuSGD', 'yolo26n': 'MuSGD'} |
| metricas_semilla_<S>.csv coincide con el JSON | OK | coincide |
| AP50 propio ≈ AP50 de Ultralytics y mismas instancias (comprobaciones del notebook) | OK | coinciden |
| Pesos entrenados en la propia sesión | OK | todos entrenados en la sesión |
| Bootstrap: misma lista de imágenes de test en todas las semillas | OK | 3142 imágenes |
| Bootstrap: nº de imágenes de test = el del JSON | OK | lista 3142, JSON [3142] |
| Bootstrap: instancias de test leídas = las del JSON | OK | leídas {'casco': 7155, 'chaleco': 1477}; JSON {'casco': 7155, 'chaleco': 1477} |
| Bootstrap: predicciones de test presentes | OK | 12 archivos |
| Bootstrap: imágenes de test con grupo conocido | OK | 3142 de 3142 (1178 unidades remuestreables) |
| Bootstrap: AP propio con todas las imágenes = pycocotools | OK | diferencia máxima 0.00e+00 |
| Bootstrap: AP ponderado de un remuestreo = pycocotools con imágenes duplicadas | OK | diferencia máxima 0.00e+00 (sólo por el orden de empates de puntuación) |
| AP COCO recalculado = map_por_tamano del JSON | OK | coincide (±2e-4) |

`FALLA` invalida el agregado; `aviso` se informa pero no lo invalida.

Épocas entrenadas por semilla (en el orden de las semillas): YOLOv8n: 50, 50, 50, 50; YOLO11n: 50, 50, 50, 50; YOLO26n: 50, 50, 50, 50.

## 2 · Media ± desviación estándar por modelo (4 semillas)

Cada celda: media ± desviación estándar (n − 1) [mínimo–máximo]. `n=` aparece si algún modelo tiene menos semillas. Valores completos en `tabla_por_modelo.csv`, por semilla en `metricas_por_semilla.csv`.

#### A · Detección en test (Ultralytics, conf 0,001)

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| mAP50 | 0,810 ± 0,002 [0,809–0,812] | 0,815 ± 0,004 [0,810–0,818] | 0,830 ± 0,003 [0,826–0,833] |
| mAP50-95 | 0,486 ± 0,001 [0,485–0,487] | 0,493 ± 0,002 [0,491–0,495] | 0,505 ± 0,002 [0,503–0,507] |
| AP50 casco | 0,883 ± 0,003 [0,879–0,886] | 0,888 ± 0,001 [0,887–0,889] | 0,894 ± 0,000 [0,894–0,895] |
| AP50-95 casco | 0,513 ± 0,001 [0,511–0,514] | 0,519 ± 0,001 [0,518–0,521] | 0,522 ± 0,001 [0,522–0,523] |
| AP50 chaleco | 0,738 ± 0,001 [0,736–0,739] | 0,742 ± 0,007 [0,732–0,747] | 0,766 ± 0,006 [0,758–0,772] |
| AP50-95 chaleco | 0,459 ± 0,001 [0,458–0,460] | 0,466 ± 0,005 [0,461–0,470] | 0,488 ± 0,004 [0,484–0,493] |

#### B · Macro-F1 antes y después del umbral

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| macro-F1 con τ = 0,25 | 0,766 ± 0,002 [0,764–0,769] | 0,774 ± 0,002 [0,771–0,775] | 0,783 ± 0,002 [0,781–0,785] |
| macro-F1 con τ F2 global | 0,744 ± 0,005 [0,737–0,749] | 0,752 ± 0,004 [0,747–0,757] | 0,755 ± 0,003 [0,751–0,758] |
| macro-F1 con τ por clase | 0,741 ± 0,009 [0,732–0,750] | 0,749 ± 0,004 [0,744–0,753] | 0,757 ± 0,010 [0,744–0,768] |
| τ F2 global (elegido en val) | 0,163 ± 0,014 [0,145–0,180] | 0,159 ± 0,013 [0,140–0,170] | 0,136 ± 0,007 [0,130–0,145] |
| τ casco (val) | 0,186 ± 0,009 [0,175–0,195] | 0,181 ± 0,015 [0,160–0,195] | 0,174 ± 0,010 [0,160–0,185] |
| τ chaleco (val) | 0,133 ± 0,033 [0,100–0,170] | 0,126 ± 0,029 [0,100–0,160] | 0,119 ± 0,023 [0,095–0,145] |

#### C · Recall del chaleco (y precisión) según el umbral

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| R chaleco, τ = 0,25 | 0,734 ± 0,003 [0,731–0,737] | 0,730 ± 0,008 [0,722–0,741] | 0,756 ± 0,011 [0,745–0,769] |
| R chaleco, τ F2 global | 0,790 ± 0,011 [0,774–0,798] | 0,789 ± 0,009 [0,779–0,802] | 0,821 ± 0,010 [0,810–0,833] |
| R chaleco, τ por clase | 0,805 ± 0,019 [0,781–0,823] | 0,808 ± 0,015 [0,791–0,823] | 0,832 ± 0,019 [0,819–0,861] |
| P chaleco, τ = 0,25 | 0,644 ± 0,005 [0,637–0,648] | 0,667 ± 0,009 [0,659–0,680] | 0,667 ± 0,008 [0,658–0,674] |
| P chaleco, τ F2 global | 0,580 ± 0,012 [0,566–0,595] | 0,596 ± 0,010 [0,583–0,608] | 0,584 ± 0,011 [0,569–0,596] |
| P chaleco, τ por clase | 0,550 ± 0,035 [0,513–0,586] | 0,565 ± 0,026 [0,541–0,591] | 0,566 ± 0,034 [0,519–0,596] |
| F1 chaleco, τ = 0,25 | 0,686 ± 0,003 [0,681–0,689] | 0,697 ± 0,003 [0,694–0,700] | 0,708 ± 0,002 [0,707–0,710] |
| F1 chaleco, τ F2 global | 0,669 ± 0,005 [0,662–0,673] | 0,679 ± 0,005 [0,675–0,686] | 0,682 ± 0,006 [0,676–0,690] |
| F1 chaleco, τ por clase | 0,653 ± 0,019 [0,632–0,670] | 0,664 ± 0,013 [0,652–0,677] | 0,673 ± 0,019 [0,648–0,690] |

#### D · Error de conteo por foto (MAE, objetos)

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| MAE casco, τ F2 global | 0,699 ± 0,036 [0,648–0,734] | 0,669 ± 0,025 [0,643–0,702] | 0,674 ± 0,007 [0,664–0,681] |
| MAE chaleco, τ F2 global | 0,321 ± 0,014 [0,303–0,338] | 0,306 ± 0,009 [0,293–0,315] | 0,321 ± 0,012 [0,308–0,337] |
| MAE casco, τ = 0,25 | 0,537 ± 0,006 [0,531–0,546] | 0,513 ± 0,010 [0,501–0,523] | 0,489 ± 0,012 [0,478–0,504] |
| MAE chaleco, τ = 0,25 | 0,278 ± 0,004 [0,275–0,282] | 0,266 ± 0,007 [0,256–0,273] | 0,262 ± 0,005 [0,256–0,266] |
| MAE casco, τ por clase | 0,636 ± 0,020 [0,616–0,658] | 0,613 ± 0,025 [0,587–0,641] | 0,590 ± 0,038 [0,554–0,640] |
| MAE chaleco, τ por clase | 0,354 ± 0,041 [0,311–0,402] | 0,340 ± 0,030 [0,313–0,366] | 0,343 ± 0,041 [0,308–0,400] |
| MAE casco, τ mín. MAE (val) | 0,497 ± 0,004 [0,494–0,502] | 0,473 ± 0,012 [0,458–0,486] | 0,462 ± 0,008 [0,453–0,472] |
| MAE chaleco, τ mín. MAE (val) | 0,264 ± 0,005 [0,259–0,269] | 0,256 ± 0,005 [0,250–0,261] | 0,246 ± 0,003 [0,244–0,250] |
| sesgo casco, τ F2 global | 0,528 ± 0,061 [0,445–0,591] | 0,510 ± 0,030 [0,480–0,551] | 0,541 ± 0,005 [0,535–0,547] |
| sesgo chaleco, τ F2 global | 0,170 ± 0,021 [0,142–0,192] | 0,153 ± 0,017 [0,138–0,176] | 0,191 ± 0,019 [0,176–0,219] |
| MAE casco, línea base (mediana de train) | 1,557 ± 0,000 [1,557–1,557] | 1,557 ± 0,000 [1,557–1,557] | 1,557 ± 0,000 [1,557–1,557] |
| MAE chaleco, línea base (mediana de train) | 0,470 ± 0,000 [0,470–0,470] | 0,470 ± 0,000 [0,470–0,470] | 0,470 ± 0,000 [0,470–0,470] |

#### E · AP por tamaño de objeto (pycocotools)

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| AP50-95 casco small | 0,340 ± 0,003 [0,338–0,343] | 0,346 ± 0,002 [0,344–0,349] | 0,347 ± 0,004 [0,342–0,350] |
| AP50 casco small | 0,785 ± 0,005 [0,780–0,791] | 0,798 ± 0,006 [0,790–0,803] | 0,797 ± 0,004 [0,792–0,801] |
| AP50-95 casco medium | 0,533 ± 0,003 [0,529–0,535] | 0,537 ± 0,001 [0,536–0,538] | 0,542 ± 0,002 [0,539–0,543] |
| AP50 casco medium | 0,902 ± 0,004 [0,896–0,906] | 0,905 ± 0,002 [0,902–0,906] | 0,912 ± 0,002 [0,909–0,914] |
| AP50-95 casco large | 0,628 ± 0,005 [0,622–0,634] | 0,640 ± 0,004 [0,634–0,643] | 0,643 ± 0,003 [0,641–0,648] |
| AP50 casco large | 0,933 ± 0,003 [0,928–0,935] | 0,936 ± 0,002 [0,934–0,939] | 0,942 ± 0,002 [0,939–0,944] |
| AP50-95 chaleco small | 0,115 ± 0,024 [0,090–0,145] | 0,083 ± 0,033 [0,053–0,122] | 0,125 ± 0,036 [0,088–0,172] |
| AP50 chaleco small | 0,319 ± 0,042 [0,261–0,353] | 0,284 ± 0,104 [0,192–0,407] | 0,386 ± 0,048 [0,344–0,430] |
| AP50-95 chaleco medium | 0,355 ± 0,006 [0,348–0,361] | 0,357 ± 0,005 [0,352–0,363] | 0,382 ± 0,005 [0,376–0,388] |
| AP50 chaleco medium | 0,652 ± 0,005 [0,648–0,657] | 0,662 ± 0,006 [0,656–0,671] | 0,687 ± 0,007 [0,682–0,697] |
| AP50-95 chaleco large | 0,518 ± 0,003 [0,515–0,521] | 0,530 ± 0,005 [0,524–0,533] | 0,550 ± 0,003 [0,547–0,553] |
| AP50 chaleco large | 0,789 ± 0,002 [0,786–0,791] | 0,791 ± 0,007 [0,781–0,796] | 0,813 ± 0,008 [0,801–0,820] |

#### F · Por fuente del test

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| AP50 casco · roboflow | 0,884 ± 0,004 [0,880–0,889] | 0,890 ± 0,001 [0,888–0,891] | 0,896 ± 0,001 [0,894–0,897] |
| AP50-95 casco · roboflow | 0,516 ± 0,002 [0,513–0,517] | 0,522 ± 0,002 [0,520–0,525] | 0,525 ± 0,000 [0,525–0,526] |
| F1 casco · roboflow (τ F2) | 0,815 ± 0,005 [0,808–0,820] | 0,822 ± 0,004 [0,817–0,826] | 0,824 ± 0,002 [0,822–0,826] |
| AP50 chaleco · roboflow | 0,654 ± 0,003 [0,651–0,658] | 0,666 ± 0,008 [0,655–0,672] | 0,687 ± 0,003 [0,684–0,691] |
| AP50-95 chaleco · roboflow | 0,445 ± 0,003 [0,443–0,448] | 0,455 ± 0,007 [0,444–0,459] | 0,477 ± 0,003 [0,474–0,479] |
| F1 chaleco · roboflow (τ F2) | 0,600 ± 0,007 [0,590–0,607] | 0,619 ± 0,006 [0,611–0,625] | 0,617 ± 0,009 [0,604–0,623] |
| AP50 casco · construction-ppe | 0,793 ± 0,003 [0,789–0,796] | 0,806 ± 0,011 [0,795–0,818] | 0,809 ± 0,015 [0,788–0,822] |
| AP50-95 casco · construction-ppe | 0,382 ± 0,006 [0,377–0,390] | 0,388 ± 0,008 [0,378–0,396] | 0,387 ± 0,007 [0,381–0,396] |
| F1 casco · construction-ppe (τ F2) | 0,793 ± 0,023 [0,759–0,809] | 0,795 ± 0,012 [0,782–0,810] | 0,801 ± 0,011 [0,790–0,814] |
| AP50 chaleco · construction-ppe | 0,806 ± 0,007 [0,796–0,812] | 0,790 ± 0,020 [0,769–0,813] | 0,811 ± 0,016 [0,798–0,829] |
| AP50-95 chaleco · construction-ppe | 0,450 ± 0,005 [0,443–0,454] | 0,458 ± 0,010 [0,446–0,469] | 0,468 ± 0,010 [0,461–0,483] |
| F1 chaleco · construction-ppe (τ F2) | 0,765 ± 0,006 [0,757–0,770] | 0,760 ± 0,019 [0,742–0,782] | 0,766 ± 0,028 [0,732–0,796] |
| AP50 casco · chv | 0,914 ± 0,003 [0,910–0,918] | 0,920 ± 0,004 [0,916–0,924] | 0,923 ± 0,002 [0,921–0,925] |
| AP50-95 casco · chv | 0,548 ± 0,002 [0,546–0,551] | 0,554 ± 0,004 [0,549–0,559] | 0,557 ± 0,006 [0,549–0,562] |
| F1 casco · chv (τ F2) | 0,877 ± 0,011 [0,867–0,892] | 0,874 ± 0,007 [0,865–0,881] | 0,881 ± 0,008 [0,874–0,889] |
| AP50 chaleco · chv | 0,871 ± 0,005 [0,864–0,877] | 0,865 ± 0,003 [0,860–0,868] | 0,888 ± 0,007 [0,879–0,897] |
| AP50-95 chaleco · chv | 0,484 ± 0,005 [0,476–0,487] | 0,485 ± 0,006 [0,478–0,492] | 0,509 ± 0,009 [0,497–0,517] |
| F1 chaleco · chv (τ F2) | 0,817 ± 0,007 [0,808–0,823] | 0,800 ± 0,005 [0,795–0,807] | 0,819 ± 0,006 [0,815–0,828] |
| AP50-95 global · roboflow | 0,480 ± 0,002 [0,478–0,483] | 0,489 ± 0,003 [0,484–0,491] | 0,501 ± 0,001 [0,500–0,502] |
| AP50-95 global · construction-ppe | 0,416 ± 0,004 [0,413–0,422] | 0,423 ± 0,007 [0,416–0,431] | 0,428 ± 0,004 [0,422–0,432] |
| AP50-95 global · chv | 0,516 ± 0,003 [0,511–0,518] | 0,520 ± 0,005 [0,514–0,526] | 0,533 ± 0,007 [0,523–0,539] |
| macro-F1 (τ F2) · roboflow | 0,707 ± 0,006 [0,699–0,711] | 0,720 ± 0,004 [0,717–0,725] | 0,721 ± 0,005 [0,713–0,723] |
| macro-F1 (τ F2) · construction-ppe | 0,779 ± 0,014 [0,758–0,790] | 0,778 ± 0,007 [0,772–0,787] | 0,784 ± 0,016 [0,763–0,802] |
| macro-F1 (τ F2) · chv | 0,847 ± 0,008 [0,840–0,857] | 0,837 ± 0,005 [0,831–0,844] | 0,850 ± 0,007 [0,844–0,858] |

![Resultado por semilla](figuras/fig1_puntos_por_semilla.png)

![Antes y después del umbral](figuras/fig2_antes_despues_umbral.png)

![MAE de conteo](figuras/fig3_mae_conteo.png)

## 3 · Orden de los modelos por semilla

| semilla | orden en mAP50-95 (Ultralytics) | orden en AP50-95 del chaleco |
|---|---|---|
| 42 | YOLO26n (0,504) > YOLO11n (0,494) > YOLOv8n (0,486) | YOLO26n (0,486) > YOLO11n (0,470) > YOLOv8n (0,459) |
| 7 | YOLO26n (0,503) > YOLO11n (0,495) > YOLOv8n (0,487) | YOLO26n (0,484) > YOLO11n (0,470) > YOLOv8n (0,460) |
| 123 | YOLO26n (0,506) > YOLO11n (0,491) > YOLOv8n (0,485) | YOLO26n (0,488) > YOLO11n (0,461) > YOLOv8n (0,458) |
| 2026 | YOLO26n (0,507) > YOLO11n (0,491) > YOLOv8n (0,486) | YOLO26n (0,493) > YOLO11n (0,465) > YOLOv8n (0,459) |

Victorias (primer puesto) y rango medio (1 = mejor):

| métrica | semillas | victorias YOLOv8n | victorias YOLO11n | victorias YOLO26n | rango medio YOLOv8n | rango medio YOLO11n | rango medio YOLO26n |
|---|---|---|---|---|---|---|---|
| mAP50-95 | 4 | 0/4 | 0/4 | 4/4 | 3,00 | 2,00 | 1,00 |
| AP50-95 del chaleco | 4 | 0/4 | 0/4 | 4/4 | 3,00 | 2,00 | 1,00 |

## 4 · Diferencias pareadas por semilla

Diferencia = primer modelo − segundo, calculada semilla a semilla (mismo valor de semilla en ambos modelos). En las filas de MAE, **menos es mejor**: una diferencia negativa favorece al primer modelo.

#### YOLO26n − YOLO11n

| métrica | n | media | sd | mín | máx | signo constante |
|---|---|---|---|---|---|---|
| mAP50 | 4 | 0,0153 | 0,0054 | 0,0087 | 0,0210 | sí (todas +) |
| mAP50-95 | 4 | 0,0122 | 0,0038 | 0,0081 | 0,0161 | sí (todas +) |
| AP50 del casco | 4 | 0,0062 | 0,0009 | 0,0054 | 0,0074 | sí (todas +) |
| AP50-95 del casco | 4 | 0,0030 | 0,0011 | 0,0018 | 0,0044 | sí (todas +) |
| AP50 del chaleco | 4 | 0,0244 | 0,0100 | 0,0119 | 0,0346 | sí (todas +) |
| AP50-95 del chaleco | 4 | 0,0215 | 0,0073 | 0,0138 | 0,0278 | sí (todas +) |
| macro-F1 con τ = 0,25 | 4 | 0,0094 | 0,0015 | 0,0076 | 0,0112 | sí (todas +) |
| macro-F1 con τ F2 | 4 | 0,0029 | 0,0043 | -0,0034 | 0,0065 | no (3+/1−) |
| macro-F1 con τ por clase | 4 | 0,0080 | 0,0133 | -0,0081 | 0,0241 | no (3+/1−) |
| recall del chaleco con τ = 0,25 | 4 | 0,0257 | 0,0138 | 0,0088 | 0,0420 | sí (todas +) |
| recall del chaleco con τ F2 | 4 | 0,0317 | 0,0069 | 0,0230 | 0,0399 | sí (todas +) |
| recall del chaleco con τ por clase | 4 | 0,0235 | 0,0274 | -0,0041 | 0,0589 | no (3+/1−) |
| MAE de conteo del casco | 4 | 0,0047 | 0,0228 | -0,0210 | 0,0344 | no (3+/1−) |
| MAE de conteo del chaleco | 4 | 0,0152 | 0,0129 | -0,0006 | 0,0283 | no (3+/1−) |

#### YOLO26n − YOLOv8n

| métrica | n | media | sd | mín | máx | signo constante |
|---|---|---|---|---|---|---|
| mAP50 | 4 | 0,0199 | 0,0046 | 0,0134 | 0,0241 | sí (todas +) |
| mAP50-95 | 4 | 0,0191 | 0,0026 | 0,0162 | 0,0216 | sí (todas +) |
| AP50 del casco | 4 | 0,0118 | 0,0031 | 0,0078 | 0,0154 | sí (todas +) |
| AP50-95 del casco | 4 | 0,0094 | 0,0020 | 0,0079 | 0,0122 | sí (todas +) |
| AP50 del chaleco | 4 | 0,0279 | 0,0069 | 0,0191 | 0,0358 | sí (todas +) |
| AP50-95 del chaleco | 4 | 0,0289 | 0,0040 | 0,0246 | 0,0338 | sí (todas +) |
| macro-F1 con τ = 0,25 | 4 | 0,0172 | 0,0030 | 0,0138 | 0,0203 | sí (todas +) |
| macro-F1 con τ F2 | 4 | 0,0109 | 0,0069 | 0,0024 | 0,0185 | sí (todas +) |
| macro-F1 con τ por clase | 4 | 0,0158 | 0,0148 | -0,0062 | 0,0262 | no (3+/1−) |
| recall del chaleco con τ = 0,25 | 4 | 0,0220 | 0,0108 | 0,0135 | 0,0366 | sí (todas +) |
| recall del chaleco con τ F2 | 4 | 0,0311 | 0,0194 | 0,0162 | 0,0596 | sí (todas +) |
| recall del chaleco con τ por clase | 4 | 0,0266 | 0,0363 | -0,0020 | 0,0792 | no (3+/1−) |
| MAE de conteo del casco | 4 | -0,0251 | 0,0403 | -0,0611 | 0,0325 | no (1+/3−) |
| MAE de conteo del chaleco | 4 | 0,0008 | 0,0239 | -0,0197 | 0,0341 | no (2+/2−) |

#### YOLO11n − YOLOv8n

| métrica | n | media | sd | mín | máx | signo constante |
|---|---|---|---|---|---|---|
| mAP50 | 4 | 0,0045 | 0,0028 | 0,0005 | 0,0067 | sí (todas +) |
| mAP50-95 | 4 | 0,0069 | 0,0012 | 0,0055 | 0,0081 | sí (todas +) |
| AP50 del casco | 4 | 0,0056 | 0,0024 | 0,0024 | 0,0080 | sí (todas +) |
| AP50-95 del casco | 4 | 0,0064 | 0,0027 | 0,0048 | 0,0104 | sí (todas +) |
| AP50 del chaleco | 4 | 0,0035 | 0,0070 | -0,0069 | 0,0077 | no (3+/1−) |
| AP50-95 del chaleco | 4 | 0,0075 | 0,0040 | 0,0023 | 0,0108 | sí (todas +) |
| macro-F1 con τ = 0,25 | 4 | 0,0078 | 0,0037 | 0,0026 | 0,0113 | sí (todas +) |
| macro-F1 con τ F2 | 4 | 0,0081 | 0,0068 | -0,0012 | 0,0137 | no (3+/1−) |
| macro-F1 con τ por clase | 4 | 0,0078 | 0,0102 | -0,0020 | 0,0210 | no (3+/1−) |
| recall del chaleco con τ = 0,25 | 4 | -0,0037 | 0,0059 | -0,0088 | 0,0047 | no (1+/3−) |
| recall del chaleco con τ F2 | 4 | -0,0005 | 0,0191 | -0,0142 | 0,0278 | no (1+/3−) |
| recall del chaleco con τ por clase | 4 | 0,0030 | 0,0257 | -0,0318 | 0,0244 | no (2+/2−) |
| MAE de conteo del casco | 4 | -0,0298 | 0,0569 | -0,0668 | 0,0535 | no (1+/3−) |
| MAE de conteo del chaleco | 4 | -0,0144 | 0,0189 | -0,0302 | 0,0115 | no (1+/3−) |

## 5 · Bootstrap pareado (por grupo de imágenes)

**Unidad de remuestreo: el grupo.** Las 3142 imágenes de test forman 1178 grupos (copias aumentadas y fotos de la misma escena, de `particiones_grupos/grupos.csv`); no son independientes, así que se sortean grupos completos. Remuestrear imágenes sueltas daría intervalos demasiado estrechos.

B = 1000 remuestreos con reposición, semilla del generador fija (20260101); mismos índices en todas las semillas y modelos. AP recalculado con COCO (pycocotools, IoU 0,5:0,95, hasta 100 cajas por imagen) sobre las predicciones guardadas; tiempo de cálculo 33 s con 2 proceso(s).

**Método de combinación entre semillas.** En cada remuestreo b se promedian las diferencias de las S semillas, `D_b = media_s(M_a,s,b − M_b,s,b)`, y el IC 95 % es el percentil 2,5–97,5 de las B diferencias `D_b` (ámbito «combinado»). Los índices de imagen son los mismos para todas las semillas porque el test es el mismo conjunto: así, la variabilidad por imágenes no se promedia como si fuera independiente entre semillas. Este IC refleja **sólo** la incertidumbre por las imágenes del test; la variabilidad de entrenamiento entre semillas está en la sección 4. El ámbito «imagenes+semillas» (secundario) sortea además S semillas con reposición en cada remuestreo; con 4 semillas es una aproximación gruesa. Los ámbitos `semilla_<S>` son el IC de cada semilla por separado.

El mAP50-95 de esta sección es el de COCO sobre las predicciones guardadas; puede diferir en milésimas del de Ultralytics de la sección 2 (distinto emparejamiento).

#### mAP50-95

| par | ámbito | diferencia (completa) | IC 95 % | 0 | P(dif > 0) |
|---|---|---|---|---|---|
| YOLO26n − YOLO11n | combinado | 0,0121 | [0,0079, 0,0167] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | imagenes+semillas | 0,0121 | [0,0060, 0,0183] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | semilla_42 | 0,0098 | [0,0029, 0,0163] | excluye 0 | 0,998 |
| YOLO26n − YOLO11n | semilla_7 | 0,0080 | [0,0021, 0,0141] | excluye 0 | 0,998 |
| YOLO26n − YOLO11n | semilla_123 | 0,0148 | [0,0073, 0,0224] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | semilla_2026 | 0,0160 | [0,0090, 0,0228] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | combinado | 0,0189 | [0,0141, 0,0238] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | imagenes+semillas | 0,0189 | [0,0128, 0,0252] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_42 | 0,0174 | [0,0105, 0,0244] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_7 | 0,0159 | [0,0096, 0,0226] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_123 | 0,0209 | [0,0128, 0,0283] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_2026 | 0,0215 | [0,0148, 0,0285] | excluye 0 | 1,000 |
| YOLO11n − YOLOv8n | combinado | 0,0068 | [0,0026, 0,0110] | excluye 0 | 0,999 |
| YOLO11n − YOLOv8n | imagenes+semillas | 0,0068 | [0,0017, 0,0118] | excluye 0 | 0,996 |
| YOLO11n − YOLOv8n | semilla_42 | 0,0076 | [0,0007, 0,0142] | excluye 0 | 0,985 |
| YOLO11n − YOLOv8n | semilla_7 | 0,0080 | [0,0021, 0,0142] | excluye 0 | 0,996 |
| YOLO11n − YOLOv8n | semilla_123 | 0,0062 | [-0,0019, 0,0135] | incluye 0 | 0,932 |
| YOLO11n − YOLOv8n | semilla_2026 | 0,0055 | [-0,0008, 0,0128] | incluye 0 | 0,959 |

#### AP50 del chaleco

| par | ámbito | diferencia (completa) | IC 95 % | 0 | P(dif > 0) |
|---|---|---|---|---|---|
| YOLO26n − YOLO11n | combinado | 0,0245 | [0,0153, 0,0339] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | imagenes+semillas | 0,0245 | [0,0096, 0,0383] | excluye 0 | 0,998 |
| YOLO26n − YOLO11n | semilla_42 | 0,0121 | [-0,0051, 0,0265] | incluye 0 | 0,921 |
| YOLO26n − YOLO11n | semilla_7 | 0,0212 | [0,0091, 0,0338] | excluye 0 | 0,999 |
| YOLO26n − YOLO11n | semilla_123 | 0,0348 | [0,0198, 0,0498] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | semilla_2026 | 0,0298 | [0,0149, 0,0459] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | combinado | 0,0279 | [0,0155, 0,0387] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | imagenes+semillas | 0,0279 | [0,0136, 0,0416] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_42 | 0,0193 | [0,0026, 0,0340] | excluye 0 | 0,992 |
| YOLO26n − YOLOv8n | semilla_7 | 0,0292 | [0,0132, 0,0447] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_123 | 0,0275 | [0,0079, 0,0424] | excluye 0 | 0,998 |
| YOLO26n − YOLOv8n | semilla_2026 | 0,0358 | [0,0199, 0,0517] | excluye 0 | 1,000 |
| YOLO11n − YOLOv8n | combinado | 0,0035 | [-0,0066, 0,0128] | incluye 0 | 0,741 |
| YOLO11n − YOLOv8n | imagenes+semillas | 0,0035 | [-0,0100, 0,0154] | incluye 0 | 0,715 |
| YOLO11n − YOLOv8n | semilla_42 | 0,0072 | [-0,0064, 0,0226] | incluye 0 | 0,845 |
| YOLO11n − YOLOv8n | semilla_7 | 0,0079 | [-0,0067, 0,0210] | incluye 0 | 0,856 |
| YOLO11n − YOLOv8n | semilla_123 | -0,0073 | [-0,0237, 0,0066] | incluye 0 | 0,170 |
| YOLO11n − YOLOv8n | semilla_2026 | 0,0060 | [-0,0106, 0,0224] | incluye 0 | 0,756 |

#### AP50-95 del chaleco

| par | ámbito | diferencia (completa) | IC 95 % | 0 | P(dif > 0) |
|---|---|---|---|---|---|
| YOLO26n − YOLO11n | combinado | 0,0214 | [0,0134, 0,0293] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | imagenes+semillas | 0,0214 | [0,0104, 0,0324] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | semilla_42 | 0,0165 | [0,0040, 0,0280] | excluye 0 | 0,996 |
| YOLO26n − YOLO11n | semilla_7 | 0,0136 | [0,0044, 0,0240] | excluye 0 | 0,999 |
| YOLO26n − YOLO11n | semilla_123 | 0,0278 | [0,0141, 0,0415] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | semilla_2026 | 0,0275 | [0,0152, 0,0402] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | combinado | 0,0286 | [0,0202, 0,0364] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | imagenes+semillas | 0,0286 | [0,0182, 0,0378] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_42 | 0,0268 | [0,0147, 0,0383] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_7 | 0,0240 | [0,0132, 0,0344] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_123 | 0,0297 | [0,0161, 0,0416] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_2026 | 0,0336 | [0,0205, 0,0461] | excluye 0 | 1,000 |
| YOLO11n − YOLOv8n | combinado | 0,0072 | [-0,0004, 0,0142] | incluye 0 | 0,966 |
| YOLO11n − YOLOv8n | imagenes+semillas | 0,0072 | [-0,0024, 0,0159] | incluye 0 | 0,921 |
| YOLO11n − YOLOv8n | semilla_42 | 0,0104 | [-0,0021, 0,0223] | incluye 0 | 0,944 |
| YOLO11n − YOLOv8n | semilla_7 | 0,0105 | [0,0000, 0,0207] | excluye 0 | 0,975 |
| YOLO11n − YOLOv8n | semilla_123 | 0,0019 | [-0,0115, 0,0145] | incluye 0 | 0,599 |
| YOLO11n − YOLOv8n | semilla_2026 | 0,0061 | [-0,0058, 0,0185] | incluye 0 | 0,827 |

![Bootstrap](figuras/fig4_bootstrap_diferencias.png)

## 6 · Lectura

**Lo que se sostiene** (signo constante entre semillas y diferencia media mayor que la desviación entre semillas; en las métricas con bootstrap, además, un IC 95 % que no incluye 0):

- YOLO26n supera a YOLO11n en mAP50-95 en 4/4 semillas (diferencia media 0,012 ± 0,004; IC 95 % bootstrap [0,008, 0,017] (diferencia COCO 0,012)).
- YOLO26n supera a YOLO11n en AP50-95 del chaleco en 4/4 semillas (diferencia media 0,021 ± 0,007; IC 95 % bootstrap [0,013, 0,029] (diferencia COCO 0,021)).
- YOLO26n supera a YOLO11n en AP50 del chaleco en 4/4 semillas (diferencia media 0,024 ± 0,010; IC 95 % bootstrap [0,015, 0,034] (diferencia COCO 0,024)).
- YOLO26n supera a YOLO11n en recall del chaleco con τ F2 en 4/4 semillas (diferencia media 0,032 ± 0,007).
- YOLO26n supera a YOLOv8n en mAP50-95 en 4/4 semillas (diferencia media 0,019 ± 0,003; IC 95 % bootstrap [0,014, 0,024] (diferencia COCO 0,019)).
- YOLO26n supera a YOLOv8n en AP50-95 del chaleco en 4/4 semillas (diferencia media 0,029 ± 0,004; IC 95 % bootstrap [0,020, 0,036] (diferencia COCO 0,029)).
- YOLO26n supera a YOLOv8n en AP50 del chaleco en 4/4 semillas (diferencia media 0,028 ± 0,007; IC 95 % bootstrap [0,016, 0,039] (diferencia COCO 0,028)).
- YOLO26n supera a YOLOv8n en macro-F1 con τ F2 en 4/4 semillas (diferencia media 0,011 ± 0,007).
- YOLO26n supera a YOLOv8n en recall del chaleco con τ F2 en 4/4 semillas (diferencia media 0,031 ± 0,019).
- YOLO11n supera a YOLOv8n en mAP50-95 en 4/4 semillas (diferencia media 0,007 ± 0,001; IC 95 % bootstrap [0,003, 0,011] (diferencia COCO 0,007)).

**Lo que no se sostiene o queda incierto:**

- En macro-F1 con τ F2, YOLO26n y YOLO11n no mantienen el orden entre semillas: la diferencia favorece a YOLO26n en 3 de 4 (diferencia media 0,003 ± 0,004).
- En MAE de conteo del chaleco, YOLO26n y YOLO11n no mantienen el orden entre semillas: la diferencia favorece a YOLO26n en 1 de 4 (diferencia media 0,015 ± 0,013).
- En MAE de conteo del casco, YOLO26n y YOLO11n no mantienen el orden entre semillas: la diferencia favorece a YOLO26n en 1 de 4 (diferencia media 0,005 ± 0,023).
- En MAE de conteo del chaleco, YOLO26n y YOLOv8n no mantienen el orden entre semillas: la diferencia favorece a YOLO26n en 2 de 4 (diferencia media 0,001 ± 0,024).
- En MAE de conteo del casco, YOLO26n y YOLOv8n no mantienen el orden entre semillas: la diferencia favorece a YOLO26n en 3 de 4 (diferencia media -0,025 ± 0,040).
- YOLO11n supera a YOLOv8n en AP50-95 del chaleco en 4/4 semillas (diferencia media 0,007 ± 0,004; IC 95 % bootstrap [-0,000, 0,014] (diferencia COCO 0,007)) — no concluyente: el IC incluye 0.
- En AP50 del chaleco, YOLO11n y YOLOv8n no mantienen el orden entre semillas: la diferencia favorece a YOLO11n en 3 de 4 (diferencia media 0,003 ± 0,007; IC 95 % bootstrap [-0,007, 0,013] (diferencia COCO 0,003)).
- En macro-F1 con τ F2, YOLO11n y YOLOv8n no mantienen el orden entre semillas: la diferencia favorece a YOLO11n en 3 de 4 (diferencia media 0,008 ± 0,007).
- En recall del chaleco con τ F2, YOLO11n y YOLOv8n no mantienen el orden entre semillas: la diferencia favorece a YOLO11n en 1 de 4 (diferencia media -0,001 ± 0,019).
- En MAE de conteo del chaleco, YOLO11n y YOLOv8n no mantienen el orden entre semillas: la diferencia favorece a YOLO11n en 3 de 4 (diferencia media -0,014 ± 0,019).
- En MAE de conteo del casco, YOLO11n y YOLOv8n no mantienen el orden entre semillas: la diferencia favorece a YOLO11n en 3 de 4 (diferencia media -0,030 ± 0,057).

**Reparto del primer puesto por semilla:**

- En mAP50-95, el primer puesto por semilla se reparte así: YOLOv8n 0/4, YOLO11n 0/4, YOLO26n 4/4.
- En AP50-95 del chaleco, el primer puesto por semilla se reparte así: YOLOv8n 0/4, YOLO11n 0/4, YOLO26n 4/4.

**Cautelas.** Con 4 semillas, la desviación estándar entre semillas es una estimación gruesa (n − 1 = 3 grados de libertad) y el mínimo-máximo muestra todo el rango observado. Los IC bootstrap sólo recogen el muestreo del test, no la variabilidad del entrenamiento. Se remuestrean grupos de imágenes (misma escena o copias) cuando se usa `--remuestreo grupos`; aun así, fotos distintas de una misma sesión pueden caer en grupos distintos (ver `08_sensibilidad_similitud.py`). La clase chaleco es minoritaria (pocas instancias en test), de modo que sus métricas son más inestables. Las comparaciones se hacen sobre muchas métricas y no se corrigen por comparaciones múltiples: una diferencia aislada debe leerse con prudencia.

## 7 · Archivos

`comprobaciones.csv`, `metricas_por_semilla.csv`, `tabla_por_modelo.csv`, `tabla_por_modelo.md`, `orden_por_semilla.csv`, `diferencias_pareadas.csv`, `bootstrap_pareado.csv`, `bootstrap_replicas.npz` (diferencias por remuestreo y semilla), `figuras/`.
