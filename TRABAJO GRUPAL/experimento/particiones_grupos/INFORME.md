# Partición por grupos (sin fuga)

Generado por `04b_particion_por_grupos.py` (semilla 42). Grupo = componente conexa del grafo cuyas aristas son: md5 idéntico, dHash <= 8 con RMS <= 0.1, o coseno >= 0.88 (ResNet50 ImageNet, máximo orig·orig / flip·orig / orig·flip).

## Método de asignación

1. Grupos de más de 300 imágenes van a train (obligatorio).
2. Rasgos por grupo: imágenes, instancias de casco, de chaleco, imágenes con chaleco, imágenes por fuente. Objetivo por split: 70/15/15 % del total de cada rasgo.
3. Coste J = suma de peso x ((acumulado - objetivo)/objetivo)^2 (pesos: imágenes 10, casco 1, chaleco 3, imágenes con chaleco 1, fuentes 1.5).
4. Voraz: grupos por tamaño decreciente (empates barajados con la semilla); cada grupo al split que menos sube J (el de mayor déficit ponderado).
5. Búsqueda local: mover grupos y permutar pares entre splits mientras J baje (determinista con la semilla).

Grupos: 6872; mayores [6697, 906, 97, 78, 41, 28, 27, 18]; sueltos 2614.

## Distribución de tamaños de grupo

| tamaño | grupos | imágenes |
|---|---|---|
| 1-1 | 2614 | 2614 |
| 2-2 | 3239 | 6478 |
| 3-5 | 911 | 3172 |
| 6-10 | 86 | 603 |
| 11-50 | 18 | 299 |
| 51-300 | 2 | 175 |
| 301-max | 2 | 7603 |

## Por split y fuente (imágenes / casco / chaleco / imgs con casco / imgs con chaleco)

| split | fuente | imágenes | casco | chaleco | imgs con casco | imgs con chaleco |
|---|---|---|---|---|---|---|
| train | total | 14660 | 33390 | 6895 | 12406 | 3352 |
| train | roboflow | 12964 | 29653 | 4651 | 10767 | 2197 |
| train | construction-ppe | 779 | 1240 | 1181 | 736 | 747 |
| train | chv | 917 | 2497 | 1063 | 903 | 408 |
| val | total | 3142 | 7155 | 1478 | 2709 | 718 |
| val | roboflow | 2779 | 6429 | 908 | 2359 | 420 |
| val | construction-ppe | 167 | 226 | 223 | 155 | 153 |
| val | chv | 196 | 500 | 347 | 195 | 145 |
| test | total | 3142 | 7155 | 1477 | 2703 | 718 |
| test | roboflow | 2778 | 6346 | 889 | 2351 | 427 |
| test | construction-ppe | 167 | 268 | 214 | 156 | 148 |
| test | chv | 197 | 541 | 374 | 196 | 143 |

Proporción de imágenes: {'train': 0.7, 'val': 0.15, 'test': 0.15}. Proporción de cada fuente por split: {'train': {'roboflow': 0.7, 'construction-ppe': 0.6999, 'chv': 0.7}, 'val': {'roboflow': 0.15, 'construction-ppe': 0.15, 'chv': 0.1496}, 'test': {'roboflow': 0.15, 'construction-ppe': 0.15, 'chv': 0.1504}}.

Imágenes que cambian de split respecto al original: 9552 (Counter({'val->train': 2750, 'train->test': 2156, 'train->val': 2153, 'test->train': 1490, 'val->test': 654, 'test->val': 349})).

## Restricciones

- val_test_entre_14_y_16_pct: True
- razon_casco_chaleco_global: 4.8426
- razon_por_split: {'train': 4.8426, 'val': 4.841, 'test': 4.8443}
- desviacion_relativa_razon: {'train': 0.0, 'val': -0.0003, 'test': 0.0003}
- razon_dentro_de_10pct: True
- tres_fuentes_en_val_y_test: True
- train_mayor_igual_12801: True
- ceros_aristas_entre_splits: True

## Autoverificación (recalculada desde cero con los splits nuevos)

Aristas entre splits distintos: md5 0, dHash+RMS 0, coseno 0 (total 0). Aristas totales del corpus: dHash+RMS 14724, coseno 1103375.
