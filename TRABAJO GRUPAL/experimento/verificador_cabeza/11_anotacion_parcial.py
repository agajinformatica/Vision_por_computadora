#!/usr/bin/env python3
"""
Anotación parcial del corpus: cuántas imágenes de cada subconjunto tienen anotadas las DOS clases.

«Personal Protective Equipment - Combined Model» (Roboflow, v8) es una unión de subconjuntos de una sola
tarea: en cada foto se anotó el casco (clase 3, Hardhat) o el chaleco (clase 13, Safety Vest), nunca
ambos. Una persona con chaleco en una foto del subconjunto de cascos aparece sin chaleco anotado, y un
chaleco predicho ahí cuenta como falso positivo. Construction-PPE y CHV anotan las dos clases.

Se lee la etiqueta ORIGINAL de Roboflow de cada imagen de la partición por grupos (vía manifiesto.csv).
Salida: anotacion_parcial.json (cifras citadas en el paper, sección de limitaciones y 2.6).

Uso:  python3 11_anotacion_parcial.py
"""
import csv, json
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EXP = AQUI.parent
DATASET = EXP.parent / 'dataset'
HARDHAT, VEST = 3, 13           # ids de Roboflow v8 (ver 01_preparar_dataset.py)

man = {r['archivo']: r for r in csv.DictReader(open(EXP / 'dataset_unificado' / 'manifiesto.csv'))}
salida = {}
for split in ('train', 'val', 'test'):
    c, inst = Counter(), Counter()
    for linea in (EXP / 'particiones_grupos' / f'{split}.txt').read_text().split():
        r = man[Path(linea).name]
        if r['fuente'] != 'roboflow':
            c[f"{r['fuente']} (anota ambas)"] += 1
            continue
        lbl = (DATASET / r['origen'].replace('/images/', '/labels/')).with_suffix('.txt')
        cls = [int(float(l.split()[0])) for l in lbl.read_text().splitlines() if len(l.split()) >= 5]
        s = {HARDHAT, VEST} & set(cls)
        k = {frozenset({HARDHAT}): 'roboflow solo casco', frozenset({VEST}): 'roboflow solo chaleco',
             frozenset({HARDHAT, VEST}): 'roboflow casco y chaleco', frozenset(): 'roboflow ninguna'}[frozenset(s)]
        c[k] += 1
        inst[f'{k} · cascos'] += cls.count(HARDHAT)
        inst[f'{k} · chalecos'] += cls.count(VEST)
    n = sum(c.values())
    parcial = sum(v for k, v in c.items() if k in ('roboflow solo casco', 'roboflow solo chaleco'))
    salida[split] = {'imagenes': n, 'por_tipo': dict(c), 'instancias': dict(inst),
                     'una_sola_clase_anotada': parcial, 'pct_una_sola_clase': round(100 * parcial / n, 1),
                     'anotacion_completa': n - parcial}
    assert c['roboflow casco y chaleco'] == 0, 'hay fotos de Roboflow con las dos clases'
(AQUI / 'anotacion_parcial.json').write_text(json.dumps(salida, indent=1, ensure_ascii=False))
print(json.dumps(salida, indent=1, ensure_ascii=False))
