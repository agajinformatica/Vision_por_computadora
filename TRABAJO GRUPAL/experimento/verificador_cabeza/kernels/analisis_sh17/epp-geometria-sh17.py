#!/usr/bin/env python3
"""
Geometría cabeza–casco en SH17: ¿la caja «head» incluye el casco o queda debajo de él?

Motivo: la prueba rápida del verificador mostró cascos reales etiquetados como «cabeza sin casco». La regla
inicial (una cabeza lleva casco si un casco cubre >= 30 % de SU caja) falla si SH17 dibuja la cabeza sin el
casco. Este análisis mide, para cada casco anotado, cuánto de él cae dentro de la cabeza más cercana, y
compara reglas alternativas. Salida: geometria_sh17.json y un mosaico de ejemplos.
"""
import json, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps

RAIZ = next(p.parent for p in Path('/kaggle/input').rglob('train_files.txt'))
SAL = Path('/kaggle/working')
HELMET, HEAD = 10, 12


def cajas(lbl, W, H):
    filas = [l.split() for l in lbl.read_text().splitlines() if len(l.split()) == 5]
    a = np.array([[float(x) for x in f] for f in filas]).reshape(-1, 5)
    c = a[:, 0].astype(int)
    xy = np.stack([(a[:, 1] - a[:, 3] / 2) * W, (a[:, 2] - a[:, 4] / 2) * H,
                   (a[:, 1] + a[:, 3] / 2) * W, (a[:, 2] + a[:, 4] / 2) * H], 1)
    return xy[c == HELMET], xy[c == HEAD]


def inter(a, b):
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    return np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)


def area(a):
    return (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])


def ampliar_arriba(h, f):
    g = h.copy(); g[:, 1] -= f * (h[:, 3] - h[:, 1]); return g


lbls = sorted((RAIZ / 'labels').glob('*.txt'))
st = {'imagenes': len(lbls), 'cascos': 0, 'cabezas': 0}
frac_casco_en_cabeza, frac_cabeza_cubierta, centro_casco_dentro = [], [], []
reglas = {'ioa_cabeza>=0.3 (inicial)': 0, 'casco_dentro_cabeza_ampliada_50%>=0.5': 0,
          'ioa_cabeza>=0.3 o casco_en_ampliada>=0.5': 0}
ejemplos = []
for lbl in lbls:
    img = RAIZ / 'images' / (lbl.stem + '.jpg')
    if not img.is_file():
        cand = list((RAIZ / 'images').glob(lbl.stem + '.*'))
        if not cand:
            continue
        img = cand[0]
    with Image.open(img) as im:
        W, H = ImageOps.exif_transpose(im).size if False else im.size
    he, hd = cajas(lbl, W, H)
    st['cascos'] += len(he); st['cabezas'] += len(hd)
    if len(he) and len(hd):
        I = inter(he, hd)
        frac_casco_en_cabeza += list((I / area(he)[:, None]).max(1))
        cx, cy = (he[:, 0] + he[:, 2]) / 2, (he[:, 1] + he[:, 3]) / 2
        centro_casco_dentro += list(((cx[:, None] >= hd[None, :, 0]) & (cx[:, None] <= hd[None, :, 2]) &
                                     (cy[:, None] >= hd[None, :, 1]) & (cy[:, None] <= hd[None, :, 3])).any(1))
        frac_cabeza_cubierta += list((I / area(hd)[None, :]).max(0))
    if len(hd):
        cub0 = (inter(hd, he) / area(hd)[:, None]).max(1) >= 0.3 if len(he) else np.zeros(len(hd), bool)
        amp = ampliar_arriba(hd, 0.5)
        cub1 = (inter(he, amp) / area(he)[:, None]).max(0) >= 0.5 if len(he) else np.zeros(len(hd), bool)
        reglas['ioa_cabeza>=0.3 (inicial)'] += int(cub0.sum())
        reglas['casco_dentro_cabeza_ampliada_50%>=0.5'] += int(cub1.sum())
        reglas['ioa_cabeza>=0.3 o casco_en_ampliada>=0.5'] += int((cub0 | cub1).sum())
        for k in np.flatnonzero(cub1 & ~cub0):
            ejemplos.append((img, hd[k], he))
q = lambda v: {p: round(float(np.percentile(v, p)), 3) for p in (5, 25, 50, 75, 95)} if len(v) else None
st['fraccion_del_casco_dentro_de_su_cabeza'] = q(frac_casco_en_cabeza)
st['cascos_con_centro_dentro_de_una_cabeza'] = round(float(np.mean(centro_casco_dentro)), 3)
st['fraccion_de_la_cabeza_cubierta_por_casco'] = q(frac_cabeza_cubierta)
st['cabezas_con_casco_segun_regla'] = reglas
st['cabezas_que_cambian_a_con_casco'] = len(ejemplos)
print(json.dumps(st, indent=1, ensure_ascii=False))
(SAL / 'geometria_sh17.json').write_text(json.dumps(st, indent=1, ensure_ascii=False))

random.Random(0).shuffle(ejemplos)
tiles = []
for img, h, he in ejemplos[:24]:
    with Image.open(img) as im:
        im = im.convert('RGB')
        x1, y1, x2, y2 = h; l = max(x2 - x1, y2 - y1) * 2.2; cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 - 0.3 * (y2 - y1)
        t = im.crop((int(cx - l / 2), int(cy - l / 2), int(cx + l / 2), int(cy + l / 2))).resize((160, 160))
        tiles.append(t)
if tiles:
    M = Image.new('RGB', (160 * 8, 160 * ((len(tiles) + 7) // 8)), 'white')
    for i, t in enumerate(tiles):
        M.paste(t, ((i % 8) * 160, (i // 8) * 160))
    M.save(SAL / 'cabezas_que_cambian.jpg', quality=90)
