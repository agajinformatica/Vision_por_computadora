# Informe agregado: YOLOv8n, YOLO11n y YOLO26n en casco y chaleco, varias semillas

Generado el 2026-12-04 19:32 con `06_agregar_semillas.py`. Semillas leídas: 42, 7. Todas las métricas son sobre el test limpio y en tanto por uno.

> Todas las comprobaciones de validez pasaron.

## 1 · Comprobaciones de validez

| comprobación | resultado | detalle |
|---|---|---|
| Semillas esperadas presentes | OK | esperadas [42, 7]; presentes [7, 42] |
| Una carpeta por semilla (sin repetidas) | OK | sin repetidas |
| Esquema del JSON | OK | esquema esperado epp-semillas/2; encontrado {42: 'epp-semillas/2', 7: 'epp-semillas/2'} |
| prueba_rapida == False | OK | prueba_rapida por semilla: {42: False, 7: False} |
| Sin errores registrados (`errores` vacío) | OK | nº de errores por semilla: {42: 0, 7: 0} |
| Los 3 modelos evaluados en cada semilla | OK | modelos evaluados: 42: 3/3; 7: 3/3 |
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
| Bootstrap: predicciones de test presentes | OK | 6 archivos |
| Bootstrap: imágenes de test con grupo conocido | OK | 3142 de 3142 (1178 unidades remuestreables) |
| Bootstrap: AP propio con todas las imágenes = pycocotools | OK | diferencia máxima 0.00e+00 |
| Bootstrap: AP ponderado de un remuestreo = pycocotools con imágenes duplicadas | OK | diferencia máxima 0.00e+00 (sólo por el orden de empates de puntuación) |
| AP COCO recalculado = map_por_tamano del JSON | OK | coincide (±2e-4) |

`FALLA` invalida el agregado; `aviso` se informa pero no lo invalida.

Épocas entrenadas por semilla (en el orden de las semillas): YOLOv8n: 50, 50; YOLO11n: 50, 50; YOLO26n: 50, 50.

## 2 · Media ± desviación estándar por modelo (2 semillas)

Cada celda: media ± desviación estándar (n − 1) [mínimo–máximo]. `n=` aparece si algún modelo tiene menos semillas. Valores completos en `tabla_por_modelo.csv`, por semilla en `metricas_por_semilla.csv`.

#### A · Detección en test (Ultralytics, conf 0,001)

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| mAP50 | 0,812 ± 0,001 [0,811–0,812] | 0,817 ± 0,000 [0,817–0,818] | 0,829 ± 0,004 [0,826–0,831] |
| mAP50-95 | 0,487 ± 0,000 [0,486–0,487] | 0,494 ± 0,001 [0,494–0,495] | 0,504 ± 0,001 [0,503–0,504] |
| AP50 casco | 0,885 ± 0,002 [0,883–0,886] | 0,889 ± 0,000 [0,889–0,889] | 0,894 ± 0,000 [0,894–0,894] |
| AP50-95 casco | 0,514 ± 0,000 [0,514–0,514] | 0,519 ± 0,000 [0,519–0,519] | 0,522 ± 0,000 [0,522–0,522] |
| AP50 chaleco | 0,739 ± 0,000 [0,739–0,739] | 0,746 ± 0,001 [0,746–0,747] | 0,763 ± 0,007 [0,758–0,768] |
| AP50-95 chaleco | 0,459 ± 0,000 [0,459–0,460] | 0,470 ± 0,001 [0,470–0,470] | 0,485 ± 0,001 [0,484–0,486] |

#### B · Macro-F1 antes y después del umbral

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| macro-F1 con τ = 0,25 | 0,765 ± 0,001 [0,764–0,765] | 0,775 ± 0,001 [0,775–0,775] | 0,784 ± 0,000 [0,784–0,785] |
| macro-F1 con τ F2 global | 0,744 ± 0,000 [0,744–0,744] | 0,754 ± 0,003 [0,752–0,757] | 0,756 ± 0,004 [0,753–0,758] |
| macro-F1 con τ por clase | 0,741 ± 0,007 [0,736–0,746] | 0,745 ± 0,001 [0,744–0,746] | 0,763 ± 0,008 [0,757–0,768] |
| τ F2 global (elegido en val) | 0,163 ± 0,004 [0,160–0,165] | 0,165 ± 0,007 [0,160–0,170] | 0,130 ± 0,000 [0,130–0,130] |
| τ casco (val) | 0,182 ± 0,011 [0,175–0,190] | 0,193 ± 0,004 [0,190–0,195] | 0,180 ± 0,007 [0,175–0,185] |
| τ chaleco (val) | 0,130 ± 0,028 [0,110–0,150] | 0,103 ± 0,004 [0,100–0,105] | 0,117 ± 0,018 [0,105–0,130] |

#### C · Recall del chaleco (y precisión) según el umbral

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| R chaleco, τ = 0,25 | 0,734 ± 0,004 [0,731–0,737] | 0,732 ± 0,014 [0,722–0,741] | 0,747 ± 0,004 [0,745–0,750] |
| R chaleco, τ F2 global | 0,793 ± 0,000 [0,793–0,793] | 0,783 ± 0,005 [0,779–0,787] | 0,814 ± 0,007 [0,810–0,819] |
| R chaleco, τ por clase | 0,808 ± 0,013 [0,799–0,818] | 0,820 ± 0,004 [0,817–0,823] | 0,823 ± 0,005 [0,819–0,827] |
| P chaleco, τ = 0,25 | 0,641 ± 0,005 [0,637–0,644] | 0,670 ± 0,015 [0,659–0,680] | 0,674 ± 0,001 [0,674–0,674] |
| P chaleco, τ F2 global | 0,580 ± 0,004 [0,577–0,583] | 0,602 ± 0,008 [0,596–0,608] | 0,590 ± 0,009 [0,583–0,596] |
| P chaleco, τ por clase | 0,551 ± 0,032 [0,528–0,574] | 0,542 ± 0,001 [0,541–0,543] | 0,579 ± 0,023 [0,563–0,596] |
| F1 chaleco, τ = 0,25 | 0,684 ± 0,005 [0,681–0,687] | 0,699 ± 0,002 [0,698–0,700] | 0,709 ± 0,002 [0,707–0,710] |
| F1 chaleco, τ F2 global | 0,670 ± 0,003 [0,668–0,672] | 0,681 ± 0,007 [0,676–0,686] | 0,684 ± 0,009 [0,678–0,690] |
| F1 chaleco, τ por clase | 0,655 ± 0,018 [0,642–0,668] | 0,653 ± 0,000 [0,652–0,653] | 0,680 ± 0,014 [0,670–0,690] |

#### D · Error de conteo por foto (MAE, objetos)

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| MAE casco, τ F2 global | 0,706 ± 0,004 [0,703–0,709] | 0,653 ± 0,014 [0,643–0,663] | 0,670 ± 0,009 [0,664–0,677] |
| MAE chaleco, τ F2 global | 0,320 ± 0,001 [0,320–0,321] | 0,301 ± 0,011 [0,293–0,309] | 0,315 ± 0,009 [0,308–0,321] |
| MAE casco, τ = 0,25 | 0,541 ± 0,007 [0,535–0,546] | 0,509 ± 0,012 [0,501–0,518] | 0,479 ± 0,002 [0,478–0,480] |
| MAE chaleco, τ = 0,25 | 0,282 ± 0,000 [0,281–0,282] | 0,264 ± 0,012 [0,256–0,273] | 0,258 ± 0,004 [0,256–0,261] |
| MAE casco, τ por clase | 0,653 ± 0,007 [0,648–0,658] | 0,592 ± 0,006 [0,587–0,596] | 0,562 ± 0,011 [0,554–0,569] |
| MAE chaleco, τ por clase | 0,352 ± 0,031 [0,330–0,374] | 0,366 ± 0,001 [0,365–0,366] | 0,328 ± 0,027 [0,308–0,347] |
| MAE casco, τ mín. MAE (val) | 0,498 ± 0,005 [0,494–0,502] | 0,465 ± 0,010 [0,458–0,473] | 0,456 ± 0,004 [0,453–0,458] |
| MAE chaleco, τ mín. MAE (val) | 0,264 ± 0,007 [0,259–0,269] | 0,256 ± 0,008 [0,250–0,261] | 0,247 ± 0,004 [0,244–0,250] |
| sesgo casco, τ F2 global | 0,538 ± 0,004 [0,535–0,541] | 0,493 ± 0,019 [0,480–0,506] | 0,538 ± 0,004 [0,535–0,541] |
| sesgo chaleco, τ F2 global | 0,173 ± 0,005 [0,169–0,176] | 0,141 ± 0,004 [0,138–0,144] | 0,179 ± 0,005 [0,176–0,183] |
| MAE casco, línea base (mediana de train) | 1,557 ± 0,000 [1,557–1,557] | 1,557 ± 0,000 [1,557–1,557] | 1,557 ± 0,000 [1,557–1,557] |
| MAE chaleco, línea base (mediana de train) | 0,470 ± 0,000 [0,470–0,470] | 0,470 ± 0,000 [0,470–0,470] | 0,470 ± 0,000 [0,470–0,470] |

#### E · AP por tamaño de objeto (pycocotools)

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| AP50-95 casco small | 0,340 ± 0,004 [0,338–0,343] | 0,345 ± 0,002 [0,344–0,347] | 0,346 ± 0,005 [0,342–0,349] |
| AP50 casco small | 0,785 ± 0,008 [0,780–0,791] | 0,798 ± 0,006 [0,794–0,802] | 0,798 ± 0,001 [0,797–0,799] |
| AP50-95 casco medium | 0,534 ± 0,002 [0,532–0,535] | 0,536 ± 0,001 [0,536–0,537] | 0,542 ± 0,000 [0,541–0,542] |
| AP50 casco medium | 0,904 ± 0,004 [0,901–0,906] | 0,904 ± 0,003 [0,902–0,906] | 0,912 ± 0,000 [0,911–0,912] |
| AP50-95 casco large | 0,630 ± 0,006 [0,625–0,634] | 0,642 ± 0,002 [0,640–0,643] | 0,642 ± 0,001 [0,641–0,643] |
| AP50 casco large | 0,934 ± 0,001 [0,933–0,935] | 0,937 ± 0,003 [0,936–0,939] | 0,942 ± 0,000 [0,941–0,942] |
| AP50-95 chaleco small | 0,135 ± 0,014 [0,125–0,145] | 0,110 ± 0,017 [0,098–0,122] | 0,109 ± 0,030 [0,088–0,130] |
| AP50 chaleco small | 0,351 ± 0,002 [0,349–0,353] | 0,370 ± 0,052 [0,333–0,407] | 0,385 ± 0,056 [0,346–0,425] |
| AP50-95 chaleco medium | 0,355 ± 0,006 [0,350–0,359] | 0,361 ± 0,003 [0,359–0,363] | 0,379 ± 0,004 [0,376–0,382] |
| AP50 chaleco medium | 0,653 ± 0,007 [0,648–0,657] | 0,666 ± 0,007 [0,661–0,671] | 0,684 ± 0,002 [0,682–0,686] |
| AP50-95 chaleco large | 0,518 ± 0,004 [0,515–0,521] | 0,533 ± 0,000 [0,533–0,533] | 0,547 ± 0,001 [0,547–0,548] |
| AP50 chaleco large | 0,789 ± 0,003 [0,786–0,791] | 0,796 ± 0,001 [0,795–0,796] | 0,811 ± 0,013 [0,801–0,820] |

#### F · Por fuente del test

| métrica | YOLOv8n | YOLO11n | YOLO26n |
|---|---|---|---|
| AP50 casco · roboflow | 0,887 ± 0,003 [0,885–0,889] | 0,891 ± 0,001 [0,890–0,891] | 0,896 ± 0,002 [0,894–0,897] |
| AP50-95 casco · roboflow | 0,517 ± 0,001 [0,516–0,517] | 0,522 ± 0,001 [0,522–0,523] | 0,526 ± 0,000 [0,525–0,526] |
| F1 casco · roboflow (τ F2) | 0,816 ± 0,001 [0,815–0,817] | 0,825 ± 0,000 [0,825–0,826] | 0,825 ± 0,002 [0,824–0,826] |
| AP50 chaleco · roboflow | 0,652 ± 0,002 [0,651–0,654] | 0,669 ± 0,003 [0,668–0,671] | 0,685 ± 0,001 [0,684–0,685] |
| AP50-95 chaleco · roboflow | 0,446 ± 0,004 [0,443–0,448] | 0,459 ± 0,000 [0,459–0,459] | 0,474 ± 0,001 [0,474–0,475] |
| F1 chaleco · roboflow (τ F2) | 0,604 ± 0,005 [0,600–0,607] | 0,618 ± 0,010 [0,611–0,625] | 0,621 ± 0,002 [0,619–0,623] |
| AP50 casco · construction-ppe | 0,795 ± 0,002 [0,794–0,796] | 0,804 ± 0,013 [0,795–0,813] | 0,802 ± 0,020 [0,788–0,816] |
| AP50-95 casco · construction-ppe | 0,384 ± 0,010 [0,377–0,390] | 0,386 ± 0,011 [0,378–0,394] | 0,385 ± 0,005 [0,382–0,389] |
| F1 casco · construction-ppe (τ F2) | 0,783 ± 0,033 [0,759–0,806] | 0,787 ± 0,008 [0,782–0,793] | 0,801 ± 0,009 [0,795–0,807] |
| AP50 chaleco · construction-ppe | 0,809 ± 0,005 [0,805–0,812] | 0,806 ± 0,010 [0,799–0,813] | 0,813 ± 0,022 [0,798–0,829] |
| AP50-95 chaleco · construction-ppe | 0,454 ± 0,001 [0,453–0,454] | 0,464 ± 0,008 [0,458–0,469] | 0,464 ± 0,004 [0,461–0,466] |
| F1 chaleco · construction-ppe (τ F2) | 0,763 ± 0,008 [0,757–0,768] | 0,775 ± 0,010 [0,768–0,782] | 0,764 ± 0,046 [0,732–0,796] |
| AP50 casco · chv | 0,917 ± 0,001 [0,916–0,918] | 0,921 ± 0,004 [0,919–0,924] | 0,923 ± 0,002 [0,921–0,924] |
| AP50-95 casco · chv | 0,546 ± 0,000 [0,546–0,546] | 0,554 ± 0,007 [0,549–0,559] | 0,552 ± 0,004 [0,549–0,555] |
| F1 casco · chv (τ F2) | 0,871 ± 0,006 [0,867–0,875] | 0,877 ± 0,004 [0,874–0,881] | 0,874 ± 0,000 [0,874–0,874] |
| AP50 chaleco · chv | 0,871 ± 0,009 [0,864–0,877] | 0,863 ± 0,003 [0,860–0,865] | 0,882 ± 0,004 [0,879–0,885] |
| AP50-95 chaleco · chv | 0,481 ± 0,007 [0,476–0,487] | 0,485 ± 0,010 [0,478–0,492] | 0,505 ± 0,012 [0,497–0,514] |
| F1 chaleco · chv (τ F2) | 0,811 ± 0,004 [0,808–0,814] | 0,801 ± 0,008 [0,795–0,807] | 0,815 ± 0,000 [0,815–0,815] |
| AP50-95 global · roboflow | 0,481 ± 0,002 [0,480–0,483] | 0,491 ± 0,000 [0,490–0,491] | 0,500 ± 0,001 [0,500–0,500] |
| AP50-95 global · construction-ppe | 0,419 ± 0,005 [0,415–0,422] | 0,425 ± 0,010 [0,418–0,431] | 0,424 ± 0,004 [0,422–0,427] |
| AP50-95 global · chv | 0,514 ± 0,004 [0,511–0,516] | 0,520 ± 0,009 [0,514–0,526] | 0,529 ± 0,008 [0,523–0,535] |
| macro-F1 (τ F2) · roboflow | 0,710 ± 0,002 [0,708–0,711] | 0,722 ± 0,005 [0,718–0,725] | 0,723 ± 0,000 [0,723–0,723] |
| macro-F1 (τ F2) · construction-ppe | 0,773 ± 0,020 [0,758–0,787] | 0,781 ± 0,009 [0,775–0,787] | 0,783 ± 0,027 [0,763–0,802] |
| macro-F1 (τ F2) · chv | 0,841 ± 0,001 [0,840–0,841] | 0,839 ± 0,006 [0,835–0,844] | 0,845 ± 0,000 [0,844–0,845] |

![Resultado por semilla](figuras/fig1_puntos_por_semilla.png)

![Antes y después del umbral](figuras/fig2_antes_despues_umbral.png)

![MAE de conteo](figuras/fig3_mae_conteo.png)

## 3 · Orden de los modelos por semilla

| semilla | orden en mAP50-95 (Ultralytics) | orden en AP50-95 del chaleco |
|---|---|---|
| 42 | YOLO26n (0,504) > YOLO11n (0,494) > YOLOv8n (0,486) | YOLO26n (0,486) > YOLO11n (0,470) > YOLOv8n (0,459) |
| 7 | YOLO26n (0,503) > YOLO11n (0,495) > YOLOv8n (0,487) | YOLO26n (0,484) > YOLO11n (0,470) > YOLOv8n (0,460) |

Victorias (primer puesto) y rango medio (1 = mejor):

| métrica | semillas | victorias YOLOv8n | victorias YOLO11n | victorias YOLO26n | rango medio YOLOv8n | rango medio YOLO11n | rango medio YOLO26n |
|---|---|---|---|---|---|---|---|
| mAP50-95 | 2 | 0/2 | 0/2 | 2/2 | 3,00 | 2,00 | 1,00 |
| AP50-95 del chaleco | 2 | 0/2 | 0/2 | 2/2 | 3,00 | 2,00 | 1,00 |

## 4 · Diferencias pareadas por semilla

Diferencia = primer modelo − segundo, calculada semilla a semilla (mismo valor de semilla en ambos modelos). En las filas de MAE, **menos es mejor**: una diferencia negativa favorece al primer modelo.

#### YOLO26n − YOLO11n

| métrica | n | media | sd | mín | máx | signo constante |
|---|---|---|---|---|---|---|
| mAP50 | 2 | 0,0112 | 0,0035 | 0,0087 | 0,0136 | sí (todas +) |
| mAP50-95 | 2 | 0,0090 | 0,0012 | 0,0081 | 0,0099 | sí (todas +) |
| AP50 del casco | 2 | 0,0056 | 0,0003 | 0,0054 | 0,0058 | sí (todas +) |
| AP50-95 del casco | 2 | 0,0029 | 0,0005 | 0,0025 | 0,0032 | sí (todas +) |
| AP50 del chaleco | 2 | 0,0167 | 0,0067 | 0,0119 | 0,0214 | sí (todas +) |
| AP50-95 del chaleco | 2 | 0,0152 | 0,0020 | 0,0138 | 0,0166 | sí (todas +) |
| macro-F1 con τ = 0,25 | 2 | 0,0094 | 0,0006 | 0,0090 | 0,0098 | sí (todas +) |
| macro-F1 con τ F2 | 2 | 0,0016 | 0,0070 | -0,0034 | 0,0065 | no (1+/1−) |
| macro-F1 con τ por clase | 2 | 0,0175 | 0,0093 | 0,0109 | 0,0241 | sí (todas +) |
| recall del chaleco con τ = 0,25 | 2 | 0,0159 | 0,0101 | 0,0088 | 0,0230 | sí (todas +) |
| recall del chaleco con τ F2 | 2 | 0,0315 | 0,0120 | 0,0230 | 0,0399 | sí (todas +) |
| recall del chaleco con τ por clase | 2 | 0,0027 | 0,0096 | -0,0041 | 0,0095 | no (1+/1−) |
| MAE de conteo del casco | 2 | 0,0177 | 0,0236 | 0,0010 | 0,0344 | sí (todas +) |
| MAE de conteo del chaleco | 2 | 0,0138 | 0,0205 | -0,0006 | 0,0283 | no (1+/1−) |

#### YOLO26n − YOLOv8n

| métrica | n | media | sd | mín | máx | signo constante |
|---|---|---|---|---|---|---|
| mAP50 | 2 | 0,0169 | 0,0049 | 0,0134 | 0,0203 | sí (todas +) |
| mAP50-95 | 2 | 0,0169 | 0,0009 | 0,0162 | 0,0175 | sí (todas +) |
| AP50 del casco | 2 | 0,0097 | 0,0026 | 0,0078 | 0,0115 | sí (todas +) |
| AP50-95 del casco | 2 | 0,0079 | 0,0000 | 0,0079 | 0,0080 | sí (todas +) |
| AP50 del chaleco | 2 | 0,0241 | 0,0071 | 0,0191 | 0,0292 | sí (todas +) |
| AP50-95 del chaleco | 2 | 0,0258 | 0,0018 | 0,0246 | 0,0271 | sí (todas +) |
| macro-F1 con τ = 0,25 | 2 | 0,0197 | 0,0008 | 0,0191 | 0,0203 | sí (todas +) |
| macro-F1 con τ F2 | 2 | 0,0115 | 0,0034 | 0,0091 | 0,0139 | sí (todas +) |
| macro-F1 con τ por clase | 2 | 0,0216 | 0,0007 | 0,0211 | 0,0221 | sí (todas +) |
| recall del chaleco con τ = 0,25 | 2 | 0,0139 | 0,0005 | 0,0135 | 0,0142 | sí (todas +) |
| recall del chaleco con τ F2 | 2 | 0,0210 | 0,0067 | 0,0162 | 0,0257 | sí (todas +) |
| recall del chaleco con τ por clase | 2 | 0,0146 | 0,0081 | 0,0088 | 0,0203 | sí (todas +) |
| MAE de conteo del casco | 2 | -0,0360 | 0,0050 | -0,0395 | -0,0325 | sí (todas −) |
| MAE de conteo del chaleco | 2 | -0,0056 | 0,0106 | -0,0130 | 0,0019 | no (1+/1−) |

#### YOLO11n − YOLOv8n

| métrica | n | media | sd | mín | máx | signo constante |
|---|---|---|---|---|---|---|
| mAP50 | 2 | 0,0057 | 0,0014 | 0,0048 | 0,0067 | sí (todas +) |
| mAP50-95 | 2 | 0,0079 | 0,0003 | 0,0077 | 0,0081 | sí (todas +) |
| AP50 del casco | 2 | 0,0040 | 0,0023 | 0,0024 | 0,0057 | sí (todas +) |
| AP50-95 del casco | 2 | 0,0051 | 0,0004 | 0,0048 | 0,0054 | sí (todas +) |
| AP50 del chaleco | 2 | 0,0075 | 0,0004 | 0,0072 | 0,0077 | sí (todas +) |
| AP50-95 del chaleco | 2 | 0,0107 | 0,0002 | 0,0105 | 0,0108 | sí (todas +) |
| macro-F1 con τ = 0,25 | 2 | 0,0103 | 0,0014 | 0,0093 | 0,0113 | sí (todas +) |
| macro-F1 con τ F2 | 2 | 0,0099 | 0,0036 | 0,0073 | 0,0124 | sí (todas +) |
| macro-F1 con τ por clase | 2 | 0,0041 | 0,0086 | -0,0020 | 0,0102 | no (1+/1−) |
| recall del chaleco con τ = 0,25 | 2 | -0,0020 | 0,0096 | -0,0088 | 0,0047 | no (1+/1−) |
| recall del chaleco con τ F2 | 2 | -0,0105 | 0,0053 | -0,0142 | -0,0068 | sí (todas −) |
| recall del chaleco con τ por clase | 2 | 0,0118 | 0,0177 | -0,0007 | 0,0244 | no (1+/1−) |
| MAE de conteo del casco | 2 | -0,0536 | 0,0187 | -0,0668 | -0,0404 | sí (todas −) |
| MAE de conteo del chaleco | 2 | -0,0194 | 0,0099 | -0,0264 | -0,0124 | sí (todas −) |

## 5 · Bootstrap pareado (por grupo de imágenes)

**Unidad de remuestreo: el grupo.** Las 3142 imágenes de test forman 1178 grupos (copias aumentadas y fotos de la misma escena, de `particiones_grupos/grupos.csv`); no son independientes, así que se sortean grupos completos. Remuestrear imágenes sueltas daría intervalos demasiado estrechos.

B = 1000 remuestreos con reposición, semilla del generador fija (20260101); mismos índices en todas las semillas y modelos. AP recalculado con COCO (pycocotools, IoU 0,5:0,95, hasta 100 cajas por imagen) sobre las predicciones guardadas; tiempo de cálculo 27 s con 2 proceso(s).

**Método de combinación entre semillas.** En cada remuestreo b se promedian las diferencias de las S semillas, `D_b = media_s(M_a,s,b − M_b,s,b)`, y el IC 95 % es el percentil 2,5–97,5 de las B diferencias `D_b` (ámbito «combinado»). Los índices de imagen son los mismos para todas las semillas porque el test es el mismo conjunto: así, la variabilidad por imágenes no se promedia como si fuera independiente entre semillas. Este IC refleja **sólo** la incertidumbre por las imágenes del test; la variabilidad de entrenamiento entre semillas está en la sección 4. El ámbito «imagenes+semillas» (secundario) sortea además S semillas con reposición en cada remuestreo; con 4 semillas es una aproximación gruesa. Los ámbitos `semilla_<S>` son el IC de cada semilla por separado.

El mAP50-95 de esta sección es el de COCO sobre las predicciones guardadas; puede diferir en milésimas del de Ultralytics de la sección 2 (distinto emparejamiento).

#### mAP50-95

| par | ámbito | diferencia (completa) | IC 95 % | 0 | P(dif > 0) |
|---|---|---|---|---|---|
| YOLO26n − YOLO11n | combinado | 0,0089 | [0,0040, 0,0135] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | imagenes+semillas | 0,0089 | [0,0031, 0,0149] | excluye 0 | 0,998 |
| YOLO26n − YOLO11n | semilla_42 | 0,0098 | [0,0029, 0,0163] | excluye 0 | 0,998 |
| YOLO26n − YOLO11n | semilla_7 | 0,0080 | [0,0021, 0,0141] | excluye 0 | 0,998 |
| YOLO26n − YOLOv8n | combinado | 0,0167 | [0,0112, 0,0226] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | imagenes+semillas | 0,0167 | [0,0104, 0,0232] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_42 | 0,0174 | [0,0105, 0,0244] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_7 | 0,0159 | [0,0096, 0,0226] | excluye 0 | 1,000 |
| YOLO11n − YOLOv8n | combinado | 0,0078 | [0,0028, 0,0129] | excluye 0 | 1,000 |
| YOLO11n − YOLOv8n | imagenes+semillas | 0,0078 | [0,0019, 0,0138] | excluye 0 | 0,997 |
| YOLO11n − YOLOv8n | semilla_42 | 0,0076 | [0,0007, 0,0142] | excluye 0 | 0,985 |
| YOLO11n − YOLOv8n | semilla_7 | 0,0080 | [0,0021, 0,0142] | excluye 0 | 0,996 |

#### AP50 del chaleco

| par | ámbito | diferencia (completa) | IC 95 % | 0 | P(dif > 0) |
|---|---|---|---|---|---|
| YOLO26n − YOLO11n | combinado | 0,0167 | [0,0061, 0,0271] | excluye 0 | 0,998 |
| YOLO26n − YOLO11n | imagenes+semillas | 0,0167 | [-0,0001, 0,0302] | incluye 0 | 0,974 |
| YOLO26n − YOLO11n | semilla_42 | 0,0121 | [-0,0051, 0,0265] | incluye 0 | 0,921 |
| YOLO26n − YOLO11n | semilla_7 | 0,0212 | [0,0091, 0,0338] | excluye 0 | 0,999 |
| YOLO26n − YOLOv8n | combinado | 0,0242 | [0,0106, 0,0366] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | imagenes+semillas | 0,0242 | [0,0065, 0,0406] | excluye 0 | 0,997 |
| YOLO26n − YOLOv8n | semilla_42 | 0,0193 | [0,0026, 0,0340] | excluye 0 | 0,992 |
| YOLO26n − YOLOv8n | semilla_7 | 0,0292 | [0,0132, 0,0447] | excluye 0 | 1,000 |
| YOLO11n − YOLOv8n | combinado | 0,0076 | [-0,0036, 0,0189] | incluye 0 | 0,901 |
| YOLO11n − YOLOv8n | imagenes+semillas | 0,0076 | [-0,0057, 0,0201] | incluye 0 | 0,868 |
| YOLO11n − YOLOv8n | semilla_42 | 0,0072 | [-0,0064, 0,0226] | incluye 0 | 0,845 |
| YOLO11n − YOLOv8n | semilla_7 | 0,0079 | [-0,0067, 0,0210] | incluye 0 | 0,856 |

#### AP50-95 del chaleco

| par | ámbito | diferencia (completa) | IC 95 % | 0 | P(dif > 0) |
|---|---|---|---|---|---|
| YOLO26n − YOLO11n | combinado | 0,0150 | [0,0065, 0,0235] | excluye 0 | 1,000 |
| YOLO26n − YOLO11n | imagenes+semillas | 0,0150 | [0,0051, 0,0250] | excluye 0 | 0,997 |
| YOLO26n − YOLO11n | semilla_42 | 0,0165 | [0,0040, 0,0280] | excluye 0 | 0,996 |
| YOLO26n − YOLO11n | semilla_7 | 0,0136 | [0,0044, 0,0240] | excluye 0 | 0,999 |
| YOLO26n − YOLOv8n | combinado | 0,0254 | [0,0163, 0,0346] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | imagenes+semillas | 0,0254 | [0,0146, 0,0361] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_42 | 0,0268 | [0,0147, 0,0383] | excluye 0 | 1,000 |
| YOLO26n − YOLOv8n | semilla_7 | 0,0240 | [0,0132, 0,0344] | excluye 0 | 1,000 |
| YOLO11n − YOLOv8n | combinado | 0,0104 | [0,0014, 0,0191] | excluye 0 | 0,989 |
| YOLO11n − YOLOv8n | imagenes+semillas | 0,0104 | [0,0002, 0,0204] | excluye 0 | 0,977 |
| YOLO11n − YOLOv8n | semilla_42 | 0,0104 | [-0,0021, 0,0223] | incluye 0 | 0,944 |
| YOLO11n − YOLOv8n | semilla_7 | 0,0105 | [0,0000, 0,0207] | excluye 0 | 0,975 |

![Bootstrap](figuras/fig4_bootstrap_diferencias.png)

## 6 · Lectura

**Lo que se sostiene** (signo constante entre semillas y diferencia media mayor que la desviación entre semillas; en las métricas con bootstrap, además, un IC 95 % que no incluye 0):

- YOLO26n supera a YOLO11n en mAP50-95 en 2/2 semillas (diferencia media 0,009 ± 0,001; IC 95 % bootstrap [0,004, 0,014] (diferencia COCO 0,009)).
- YOLO26n supera a YOLO11n en AP50-95 del chaleco en 2/2 semillas (diferencia media 0,015 ± 0,002; IC 95 % bootstrap [0,007, 0,023] (diferencia COCO 0,015)).
- YOLO26n supera a YOLO11n en AP50 del chaleco en 2/2 semillas (diferencia media 0,017 ± 0,007; IC 95 % bootstrap [0,006, 0,027] (diferencia COCO 0,017)).
- YOLO26n supera a YOLO11n en recall del chaleco con τ F2 en 2/2 semillas (diferencia media 0,031 ± 0,012).
- YOLO26n supera a YOLOv8n en mAP50-95 en 2/2 semillas (diferencia media 0,017 ± 0,001; IC 95 % bootstrap [0,011, 0,023] (diferencia COCO 0,017)).
- YOLO26n supera a YOLOv8n en AP50-95 del chaleco en 2/2 semillas (diferencia media 0,026 ± 0,002; IC 95 % bootstrap [0,016, 0,035] (diferencia COCO 0,025)).
- YOLO26n supera a YOLOv8n en AP50 del chaleco en 2/2 semillas (diferencia media 0,024 ± 0,007; IC 95 % bootstrap [0,011, 0,037] (diferencia COCO 0,024)).
- YOLO26n supera a YOLOv8n en macro-F1 con τ F2 en 2/2 semillas (diferencia media 0,011 ± 0,003).
- YOLO26n supera a YOLOv8n en recall del chaleco con τ F2 en 2/2 semillas (diferencia media 0,021 ± 0,007).
- YOLO26n tiene menor MAE de conteo del casco que YOLOv8n en 2/2 semillas (diferencia media -0,036 ± 0,005).
- YOLO11n supera a YOLOv8n en mAP50-95 en 2/2 semillas (diferencia media 0,008 ± 0,000; IC 95 % bootstrap [0,003, 0,013] (diferencia COCO 0,008)).
- YOLO11n supera a YOLOv8n en AP50-95 del chaleco en 2/2 semillas (diferencia media 0,011 ± 0,000; IC 95 % bootstrap [0,001, 0,019] (diferencia COCO 0,010)).
- YOLO11n supera a YOLOv8n en macro-F1 con τ F2 en 2/2 semillas (diferencia media 0,010 ± 0,004).
- YOLO11n queda por debajo de YOLOv8n en recall del chaleco con τ F2 en 2/2 semillas (diferencia media -0,010 ± 0,005).
- YOLO11n tiene menor MAE de conteo del chaleco que YOLOv8n en 2/2 semillas (diferencia media -0,019 ± 0,010).
- YOLO11n tiene menor MAE de conteo del casco que YOLOv8n en 2/2 semillas (diferencia media -0,054 ± 0,019).

**Lo que no se sostiene o queda incierto:**

- En macro-F1 con τ F2, YOLO26n y YOLO11n no mantienen el orden entre semillas: la diferencia favorece a YOLO26n en 1 de 2 (diferencia media 0,002 ± 0,007).
- En MAE de conteo del chaleco, YOLO26n y YOLO11n no mantienen el orden entre semillas: la diferencia favorece a YOLO26n en 1 de 2 (diferencia media 0,014 ± 0,020).
- YOLO26n tiene mayor MAE de conteo del casco que YOLO11n en 2/2 semillas (diferencia media 0,018 ± 0,024) — no concluyente: la diferencia media no supera la desviación estándar entre semillas.
- En MAE de conteo del chaleco, YOLO26n y YOLOv8n no mantienen el orden entre semillas: la diferencia favorece a YOLO26n en 1 de 2 (diferencia media -0,006 ± 0,011).
- YOLO11n supera a YOLOv8n en AP50 del chaleco en 2/2 semillas (diferencia media 0,007 ± 0,000; IC 95 % bootstrap [-0,004, 0,019] (diferencia COCO 0,008)) — no concluyente: el IC incluye 0.

**Reparto del primer puesto por semilla:**

- En mAP50-95, el primer puesto por semilla se reparte así: YOLOv8n 0/2, YOLO11n 0/2, YOLO26n 2/2.
- En AP50-95 del chaleco, el primer puesto por semilla se reparte así: YOLOv8n 0/2, YOLO11n 0/2, YOLO26n 2/2.

**Cautelas.** Con 2 semillas, la desviación estándar entre semillas es una estimación gruesa (n − 1 = 1 grados de libertad) y el mínimo-máximo muestra todo el rango observado. Los IC bootstrap sólo recogen el muestreo de imágenes del test, no la variabilidad del entrenamiento, y las imágenes de test no son independientes si hay escenas repetidas. La clase chaleco es minoritaria (pocas instancias en test), de modo que sus métricas son más inestables. Las comparaciones se hacen sobre muchas métricas y no se corrigen por comparaciones múltiples: una diferencia aislada debe leerse con prudencia.

## 7 · Archivos

`comprobaciones.csv`, `metricas_por_semilla.csv`, `tabla_por_modelo.csv`, `tabla_por_modelo.md`, `orden_por_semilla.csv`, `diferencias_pareadas.csv`, `bootstrap_pareado.csv`, `bootstrap_replicas.npz` (diferencias por remuestreo y semilla), `figuras/`.
