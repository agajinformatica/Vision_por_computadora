# Evaluación de la fuga (paso 1)

`07_evaluar_fuga.py` evalúa los pesos del artículo (semilla 42, `resultados/entregables/*_best.pt`) con
ultralytics 8.4.226 en CPU (conf 0,001, IoU 0,7) sobre tres subconjuntos del test original:

| Conjunto | Imágenes | Qué es |
|---|---|---|
| completo | 2 171 | test original, tal como se usó en el artículo |
| copias | 1 797 | imágenes de test con copia, copia aumentada o misma escena en train/val (`particiones_limpias/excluidas.csv`) |
| estricto | 374 | imágenes de test sin ninguna gemela en train/val (`particiones_limpias/test.txt`) |

Resultado (`resultados_paso1.csv`): sin copias, YOLO26n baja de 0,856 a 0,821 de mAP50 y de 0,531 a 0,504 de
mAP50-95; en mAP50-95 los tres modelos quedan a menos de 0,007 entre sí sobre el test estricto.
