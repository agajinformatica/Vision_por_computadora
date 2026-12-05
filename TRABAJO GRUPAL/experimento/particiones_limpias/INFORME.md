# Deduplicación de particiones por contenido (fase 1 + 1b)

Generado por `04_deduplicar_particiones.py`. Regla fija: train no se toca; se quita de val toda imagen con gemela en train; se quita de test toda imagen con gemela en train o en la val ya limpia. Una imagen es gemela si cumple cualquiera (OR) de:

1. **copia_exacta**: md5 idéntico, o dHash Hamming<=8 y RMS miniaturas 32x32<=0.1.
2. **copia_aumentada** o 3. **misma_escena**: coseno >= 0.88 entre embeddings (ResNet50 ImageNet (torchvision IMAGENET1K_V1), GAP 2048-d, 224x224, TTA volteo horizontal, coseno), máximo entre la imagen y su reflejo horizontal; el motivo se asigna por geometría (ver calibración).

## Calibración visual

Mosaicos en `~/.cache/epp_vc/fase1/` (`mosaico_coseno_<split>_<banda>.png`, `escena_test_hamming_*.png`, 12 pares por banda, solo imágenes que la pasada exacta NO atrapó). Con ResNet50 ImageNet (GAP, 224 px):

- coseno >= 0.95: todas copias (recortes, rotación leve, color, reflejo) o fotogramas de la misma escena.
- 0.92-0.95 y 0.89-0.92: casi todas la misma foto con aumentos de Roboflow (reflejo en la mitad inferior, desplazamiento, marca de agua, mosaico espejo); unas 3 fotos distintas de 24 pares vistos.
- 0.86-0.89: mezcla, aprox. mitad copias (aumentos fuertes) y mitad fotos distintas de obras parecidas.
- 0.83-0.86: mayoría fotos distintas (2 de 12 copias con reflejo fuerte); 0.80-0.83: casi todas distintas (1 de 12).
- Banda dHash 9-12 (la que mostraba copias aumentadas): las copias tienen coseno 0.90-0.96; las fotos distintas, <0.77.
- Fotogramas de la misma cámara (Hamming <= 8, RMS 0.10-0.35, 42 669 pares entre splits): coseno p1 = 0.91, el 99.9 % >= 0.88.

Umbral 0.88: justo en el inicio de la banda mixta; por debajo domina lo distinto, por encima domina lo copiado. Motivo: `misma_escena` si el vecino está alineado (Hamming <= 8, RMS > 0.10, sin volteo: misma cámara, otra pose); `copia_aumentada` en el resto (recorte, volteo, reflejo, color). El umbral de escena es el que decide la exclusión.

## Imágenes por split y fuente (antes -> después)

| split | total | roboflow | construction-ppe | chv |
|---|---|---|---|---|
| train | 14729 -> 14729 | 12795 -> 12795 | 886 -> 886 | 1048 -> 1048 |
| val | 4044 -> 1044 | 3800 -> 981 | 113 -> 40 | 131 -> 23 |
| test | 2171 -> 374 | 1926 -> 333 | 114 -> 22 | 131 -> 19 |

## Instancias por split (antes -> después)

| split | casco | chaleco |
|---|---|---|
| train | 33099 -> 33099 | 7164 -> 7164 |
| val | 9512 -> 2386 | 1629 -> 368 |
| test | 5089 -> 837 | 1057 -> 168 |

## Exclusiones

- val: 3000 (fase 1 sola: 987); motivos {'copia_exacta': 987, 'copia_aumentada': 1628, 'misma_escena': 385}; gemela en {'train': 3000}.
- test: 1797 (fase 1 sola: 629); motivos {'copia_exacta': 577, 'copia_aumentada': 976, 'misma_escena': 244}; gemela en {'train': 1596, 'val': 201}.
- Con gemela de otra fuente: val 240, test 181. Por fuente de la excluida: {'val': {'chv': 108, 'construction-ppe': 73, 'roboflow': 2819}, 'test': {'chv': 112, 'construction-ppe': 92, 'roboflow': 1593}}.
- Pares gemelos exactos entre fuentes en el corpus: {'chv|roboflow': 2057, 'chv|construction-ppe': 20, 'construction-ppe|roboflow': 161}.
- Sin el mismo nombre base de Roboflow que su gemela: {'val': 2495, 'test': 1522}.
- Coseno máximo de las imágenes que se quedan: {'val': {'max': 0.8799, 'p99': 0.879, 'mediana': 0.8507}, 'test': {'max': 0.8799, 'p99': 0.8794, 'mediana': 0.8551}}.

## Fracción excluida por banda de dHash (distancia mínima a las imágenes de referencia)

| split | banda | consultas | excluidas | fracción |
|---|---|---|---|---|
| val | 0-6 | 1305 | 1294 | 0.9916 |
| val | 7-8 | 199 | 191 | 0.9598 |
| val | 9-10 | 289 | 247 | 0.8547 |
| val | 11-12 | 474 | 327 | 0.6899 |
| val | 13-14 | 762 | 436 | 0.5722 |
| val | 15-64 | 1015 | 505 | 0.4975 |
| test | 0-6 | 753 | 750 | 0.996 |
| test | 7-8 | 129 | 121 | 0.938 |
| test | 9-10 | 179 | 168 | 0.9385 |
| test | 11-12 | 253 | 208 | 0.8221 |
| test | 13-14 | 374 | 254 | 0.6791 |
| test | 15-64 | 483 | 296 | 0.6128 |

## Comparación con el método burdo

Burdo: test 333, val 530. Fase 1 (exacta): val 987, test 629. Fase 1b: val 3000, test 1797.

## Duplicados dentro de un mismo split (criterio exacto, solo informativo)

| split | pares antes | imágenes antes | pares después | imágenes después |
|---|---|---|---|---|
| train | 8714 | 4543 | 8714 | 4543 |
| val | 390 | 399 | 35 | 64 |
| test | 98 | 125 | 4 | 8 |

**AVISO: val o test quedan por debajo de los mínimos (600 imágenes / 200 chalecos). La regla NO se cambió; decide el coordinador.**

Ilegibles: 0. Etiquetas ausentes: {'train': 0, 'val': 0, 'test': 0}.
