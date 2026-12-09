"""E3 · paso 2 (alternativa a makesense.ai): corrección de las cajas por fichero de correcciones.

  python3 17_revisar_desafio.py ver d001 [carpeta]           foto con las cajas numeradas y regla en píxeles
  python3 17_revisar_desafio.py zoom d001 x1 y1 x2 y2 [carp]  recorte ampliado con rejilla en píxeles originales
  python3 17_revisar_desafio.py aplicar                       aplica correcciones/*.json a las etiquetas

Las cajas propuestas por 14_preparar_desafio.py se guardan intactas en labels_propuesta/ la primera vez que se
aplica; `aplicar` parte SIEMPRE de ellas, así que se puede repetir. Cada foto revisada tiene un JSON en
desafio/correcciones/dNNN.json:

  {"borrar": [3],                         números (#) de las cajas propuestas que sobran
   "cambiar": {"4": [0, x1, y1, x2, y2]}, caja # que pasa a otra clase y/o posición (px de la imagen original)
   "anadir": [[1, x1, y1, x2, y2]],       cajas nuevas: clase 0 casco, 1 chaleco, 2 cabeza descubierta
   "chaleco": "si",                       opcional: corrige la columna chaleco de desafio.csv
   "descartar": false,                    true = la foto no sirve; se quita de desafio.csv
   "nota": "qué se corrigió"}

Se escriben labels/, revision/ (cajas corregidas) y correcciones_resumen.csv.
"""
import csv
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DES = Path(__file__).resolve().parent.parent / 'desafio'
PROP = DES / 'labels_propuesta'
COR = DES / 'correcciones'
COLOR = {0: (255, 200, 0), 1: (0, 200, 0), 2: (255, 0, 0)}
NOMBRE = {0: 'casco', 1: 'chaleco', 2: 'cabeza'}


def fuente(t):
    try:
        return ImageFont.load_default(size=t)
    except TypeError:
        return ImageFont.load_default()


def leer(lbl, W, H):
    cajas = []
    for l in Path(lbl).read_text().splitlines():
        if l.strip():
            k, cx, cy, w, h = l.split()
            cx, cy, w, h = float(cx) * W, float(cy) * H, float(w) * W, float(h) * H
            cajas.append([int(k), cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2])
    return cajas


def escribir(lbl, cajas, W, H):
    with open(lbl, 'w') as fh:
        for k, a, b, c, d in cajas:
            a, c = sorted((max(0, min(W, a)), max(0, min(W, c))))
            b, d = sorted((max(0, min(H, b)), max(0, min(H, d))))
            if c - a < 2 or d - b < 2:
                raise ValueError(f'{lbl.name}: caja degenerada {k, a, b, c, d}')
            fh.write(f'{k} {(a + c) / 2 / W:.6f} {(b + d) / 2 / H:.6f} {(c - a) / W:.6f} {(d - b) / H:.6f}\n')


def etiquetas_base(nombre):
    return (PROP if PROP.is_dir() else DES / 'labels') / f'{nombre}.txt'


def dibujar(im, cajas, numerar=True, desplaz=(0, 0), escala=1.0):
    dib = ImageDraw.Draw(im)
    ox, oy = desplaz
    g = max(2, round(im.width / 400))
    f = fuente(max(14, im.width // 55))
    for i, (k, a, b, c, d) in enumerate(cajas, 1):
        r = [(a - ox) * escala, (b - oy) * escala, (c - ox) * escala, (d - oy) * escala]
        dib.rectangle(r, outline=COLOR[k], width=g)
        if numerar:
            t = f'#{i} {NOMBRE[k]}'
            x, y = r[0], max(0, r[1] - f.size - 4)
            dib.rectangle([x, y, x + dib.textlength(t, font=f) + 4, y + f.size + 4], fill=(0, 0, 0))
            dib.text((x + 2, y + 2), t, fill=COLOR[k], font=f)
    return im


def regla(im, paso, desplaz=(0, 0), escala=1.0, rejilla=False):
    """Marcas cada `paso` px (de la imagen original) en los bordes; con rejilla, líneas finas."""
    dib = ImageDraw.Draw(im)
    f = fuente(max(12, im.width // 80))
    ox, oy = desplaz
    v0 = (int(ox) // paso + 1) * paso
    for v in range(v0, int(ox + im.width / escala), paso):
        x = (v - ox) * escala
        if rejilla:
            dib.line([x, 0, x, im.height], fill=(0, 255, 255), width=1)
        dib.line([x, 0, x, 12], fill=(255, 255, 255), width=2)
        dib.text((x + 2, 12), str(v), fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    v0 = (int(oy) // paso + 1) * paso
    for v in range(v0, int(oy + im.height / escala), paso):
        y = (v - oy) * escala
        if rejilla:
            dib.line([0, y, im.width, y], fill=(0, 255, 255), width=1)
        dib.line([0, y, 12, y], fill=(255, 255, 255), width=2)
        dib.text((14, y - 6), str(v), fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    return im


def ver(nombre, carpeta):
    im = Image.open(DES / 'images' / f'{nombre}.jpg').convert('RGB')
    W, H = im.size
    cajas = leer(etiquetas_base(nombre), W, H)
    regla(dibujar(im, cajas), 100)
    sal = Path(carpeta) / f'ver_{nombre}.jpg'
    im.save(sal, quality=88)
    fila = next(f for f in csv.DictReader(open(DES / 'desafio.csv')) if f['archivo'] == f'{nombre}.jpg')
    print(f'{nombre}: {W}x{H} px · escenario={fila["escenario"]} chaleco={fila["chaleco"]} → {sal}')
    for i, (k, a, b, c, d) in enumerate(cajas, 1):
        print(f'  #{i} {NOMBRE[k]:7s} [{a:.0f}, {b:.0f}, {c:.0f}, {d:.0f}]')


def zoom(nombre, x1, y1, x2, y2, carpeta):
    im = Image.open(DES / 'images' / f'{nombre}.jpg').convert('RGB')
    W, H = im.size
    x1, y1, x2, y2 = max(0, x1), max(0, y1), min(W, x2), min(H, y2)
    rec = im.crop((x1, y1, x2, y2))
    escala = 1000 / max(x2 - x1, y2 - y1)
    rec = rec.resize((round((x2 - x1) * escala), round((y2 - y1) * escala)), Image.LANCZOS)
    cajas = leer(etiquetas_base(nombre), W, H)
    paso = next(p for p in (5, 10, 20, 25, 50, 100, 200) if (max(x2 - x1, y2 - y1)) / p <= 20)
    regla(dibujar(rec, cajas, desplaz=(x1, y1), escala=escala), paso, (x1, y1), escala, rejilla=True)
    sal = Path(carpeta) / f'zoom_{nombre}_{x1}_{y1}.jpg'
    rec.save(sal, quality=90)
    print(f'{nombre} zoom [{x1}, {y1}, {x2}, {y2}] rejilla cada {paso} px → {sal}')


def aplicar():
    if not PROP.is_dir():
        shutil.copytree(DES / 'labels', PROP)
        print('propuestas guardadas en', PROP)
    if not (DES / 'revision_propuesta').is_dir():
        shutil.copytree(DES / 'revision', DES / 'revision_propuesta')
    filas = list(csv.DictReader(open(DES / 'desafio.csv')))
    resumen, quitar = [], set()
    for f in filas:
        nombre = Path(f['archivo']).stem
        im = Image.open(DES / 'images' / f['archivo']).convert('RGB')
        W, H = im.size
        cajas = leer(PROP / f'{nombre}.txt', W, H)
        j = COR / f'{nombre}.json'
        c = json.loads(j.read_text()) if j.is_file() else None
        n_prop = len(cajas)
        if c:
            for i, (k, *xy) in c.get('cambiar', {}).items():
                assert 1 <= int(i) <= n_prop and k in (0, 1, 2) and len(xy) == 4, (nombre, i)
                cajas[int(i) - 1] = [k, *xy]
            borrar = {int(i) for i in c.get('borrar', [])}
            assert all(1 <= i <= n_prop for i in borrar), (nombre, borrar)
            cajas = [b for i, b in enumerate(cajas, 1) if i not in borrar]
            for k, *xy in c.get('anadir', []):
                assert k in (0, 1, 2) and len(xy) == 4, (nombre, k, xy)
                cajas.append([k, *xy])
            if c.get('chaleco') in ('si', 'no'):
                f['chaleco'] = c['chaleco']
            if c.get('descartar'):
                quitar.add(f['archivo'])
        escribir(DES / 'labels' / f'{nombre}.txt', cajas, W, H)
        dibujar(im, cajas, numerar=False).save(DES / 'revision' / f['archivo'], quality=85)
        resumen.append({'archivo': f['archivo'], 'revisada': bool(c), 'propuestas': n_prop,
                        'borradas': len(c.get('borrar', [])) if c else 0,
                        'cambiadas': len(c.get('cambiar', {})) if c else 0,
                        'anadidas': len(c.get('anadir', [])) if c else 0, 'final': len(cajas),
                        'descartada': f['archivo'] in quitar, 'nota': c.get('nota', '') if c else ''})
    filas = [f for f in filas if f['archivo'] not in quitar]
    with open(DES / 'desafio.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
    with open(DES / 'correcciones_resumen.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(resumen[0].keys())); w.writeheader(); w.writerows(resumen)
    tot = lambda k: sum(r[k] for r in resumen)
    print(f"revisadas {sum(r['revisada'] for r in resumen)}/{len(resumen)} · propuestas {tot('propuestas')} · "
          f"borradas {tot('borradas')} · cambiadas {tot('cambiadas')} · añadidas {tot('anadidas')} · "
          f"final {tot('final')} · descartadas {len(quitar)} · fotos en desafio.csv {len(filas)}")


if __name__ == '__main__':
    a = sys.argv[1:]
    carpeta = lambda i: a[i] if len(a) > i else '.'
    if a[0] == 'ver':
        ver(a[1], carpeta(2))
    elif a[0] == 'zoom':
        zoom(a[1], *map(int, a[2:6]), carpeta(6))
    elif a[0] == 'aplicar':
        aplicar()
