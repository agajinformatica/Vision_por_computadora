"""E3 · paso 2: mosaicos de revisión y pre-anotación del conjunto de desafío.

  python3 14_preparar_desafio.py mosaicos [ronda]
      Hojas de contacto (30 candidatas por hoja, con su id) en desafio_bruto/mosaicos/ para elegir a ojo.

  python3 14_preparar_desafio.py armar seleccion.csv [--forzar]
      seleccion.csv: id, escenario (casco|calvo|cabello|gorra|sombrero), chaleco (si|no)
      Copia las elegidas a experimento/desafio/images/dNNN.jpg y propone cajas YOLO en labels/:
        0 casco · 1 chaleco · 2 cabeza_descubierta
      Propuestas (el equipo las CORRIGE a mano; no son la verdad de terreno):
        - personas: yolo26n de COCO (preentrenado de Ultralytics), conf ≥ 0,25 a 1280 px (personas lejanas)
        - cabeza: la caja «casco» de nuestro detector (conf ≥ 0,05) que cae en la parte alta de la persona;
          si no hay, una caja geométrica en la parte alta de la persona. Clase 0 si el escenario es casco,
          2 en los demás.
        - chaleco: nuestro detector, conf ≥ 0,25 (solo si la foto está marcada con chaleco)
      Deja también revision/<archivo>.jpg con las cajas dibujadas y desafio.csv (el encuadre se recalcula con
      15_cerrar_desafio.py después de la corrección).
"""
import csv
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
EXP = AQUI.parent
BRUTO = EXP / 'desafio_bruto'
DES = EXP / 'desafio'
CAND = {f['id']: f for f in csv.DictReader(open(BRUTO / 'candidatas.csv'))}
FUENTE = ImageFont.load_default(size=22)


def mosaicos(lado=256, cols=6, filas=5, ronda=None):
    sal = BRUTO / ('mosaicos' if ronda is None else f'mosaicos_r{ronda}'); sal.mkdir(exist_ok=True)
    ids = sorted(i for i, c in CAND.items() if (BRUTO / 'candidatas' / f'{i}.jpg').exists()   # borradas: fuera
                 and (ronda is None or str(c.get('ronda')) == str(ronda)))
    por = cols * filas
    for h in range(0, len(ids), por):
        hoja = Image.new('RGB', (cols * lado, filas * lado), (255, 255, 255))
        for k, i in enumerate(ids[h:h + por]):
            im = Image.open(BRUTO / 'candidatas' / f'{i}.jpg').convert('RGB')
            im.thumbnail((lado - 4, lado - 30))
            x, y = (k % cols) * lado, (k // cols) * lado
            hoja.paste(im, (x + 2, y + 28))
            ImageDraw.Draw(hoja).text((x + 4, y + 2), f"{i} {CAND[i]['escenario_consulta']}", fill=(200, 0, 0),
                                      font=FUENTE)
        hoja.save(sal / f'hoja_{h // por:02d}.jpg', quality=80)
    print(len(ids), 'candidatas →', sal)


def armar(sel_csv):
    from ultralytics import YOLO
    det = YOLO(str(EXP / 'despliegue' / 'pesos' / 'best.pt'))            # nuestro detector (semilla 42)
    coco = YOLO(str(EXP / 'resultados' / 'weights' / 'yolo26n.pt'))       # preentrenado COCO: personas
    sel = list(csv.DictReader(open(sel_csv)))
    # no pisar correcciones del equipo: solo se rehace si se pide expresamente
    if DES.exists():
        assert '--forzar' in sys.argv, f'{DES} ya existe (¿correcciones del equipo?): usar --forzar para rehacerlo'
        shutil.rmtree(DES)
    for d in ('images', 'labels', 'revision'):
        (DES / d).mkdir(parents=True, exist_ok=True)
    salida, creditos = [], []
    for n, s in enumerate(sel):
        c = CAND[s['id']]
        arch = f'd{n:03d}.jpg'
        shutil.copy(BRUTO / 'candidatas' / f"{s['id']}.jpg", DES / 'images' / arch)
        im = Image.open(DES / 'images' / arch).convert('RGB'); W, H = im.size
        r = det.predict(im, conf=0.05, iou=0.7, verbose=False)[0].boxes
        b, cl, cf = r.xyxy.numpy(), r.cls.numpy().astype(int), r.conf.numpy()
        cas = b[(cl == 0)]
        chal = b[(cl == 1) & (cf >= 0.25)]
        p = coco.predict(im, conf=0.25, imgsz=1280, classes=[0], verbose=False)[0].boxes.xyxy.numpy()
        cajas = []
        cls_cab = 0 if s['escenario'] == 'casco' else 2
        usadas = set()
        for x1, y1, x2, y2 in p:
            w, h = x2 - x1, y2 - y1
            alto = y1 + 0.35 * h
            cand = [k for k, (a, bb, cc, dd) in enumerate(cas)
                    if k not in usadas and x1 <= (a + cc) / 2 <= x2 and y1 - 0.1 * h <= (bb + dd) / 2 <= alto]
            if cand:
                k = cand[0]; usadas.add(k); cajas.append((cls_cab, *cas[k]))
            else:                                   # caja geométrica: busto (h/w < 1,6) o cuerpo entero
                fw = 0.55 if h / max(w, 1) < 1.6 else 0.35
                hw = fw * w; cx = (x1 + x2) / 2
                cajas.append((cls_cab, cx - hw / 2, y1, cx + hw / 2, min(y2, y1 + 1.2 * hw)))
        if s['chaleco'] == 'si':
            cajas += [(1, *v) for v in chal]
        with open(DES / 'labels' / f'd{n:03d}.txt', 'w') as fh:
            for k, a, bb, cc, dd in cajas:
                fh.write(f'{k} {(a + cc) / 2 / W:.6f} {(bb + dd) / 2 / H:.6f} {(cc - a) / W:.6f} {(dd - bb) / H:.6f}\n')
        dib = ImageDraw.Draw(im)
        col = {0: (255, 200, 0), 1: (0, 200, 0), 2: (255, 0, 0)}
        for k, a, bb, cc, dd in cajas:
            dib.rectangle([a, bb, cc, dd], outline=col[k], width=max(2, W // 300))
        im.save(DES / 'revision' / arch, quality=85)
        salida.append({'archivo': arch, 'escenario': s['escenario'], 'chaleco': s['chaleco'], 'encuadre': '',
                       'id_candidata': s['id']})
        creditos.append({'archivo': arch, **{k: c[k] for k in ('titulo', 'pagina', 'autor', 'licencia', 'url_licencia')}})
    for nombre, filas in (('desafio.csv', salida), ('creditos.csv', creditos)):
        with open(DES / nombre, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
    (DES / 'clases.txt').write_text('casco\nchaleco\ncabeza_descubierta\n')
    print(len(salida), 'fotos →', DES)


if __name__ == '__main__':
    {'mosaicos': lambda: mosaicos(ronda=sys.argv[2] if len(sys.argv) > 2 else None), 'armar': lambda: armar(sys.argv[2])}[sys.argv[1]]()
