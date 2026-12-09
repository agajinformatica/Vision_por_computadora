"""E3 · paso 3: valida el conjunto de desafío ya CORREGIDO por el equipo y calcula el encuadre.

  python3 15_cerrar_desafio.py

Comprueba que cada foto tenga su .txt, clases 0–2, coordenadas en [0, 1], al menos una cabeza (0 o 2) y que
las fotos de escenario «casco» no tengan cabezas descubiertas ni las demás cascos (avisa, no corrige).
encuadre = «cerca» si la cabeza más alta ocupa ≥ 15 % del alto de la imagen; «lejos» si no.
Reescribe desafio.csv y muestra cuántas fotos hay por celda escenario × chaleco × encuadre.
"""
import csv
from collections import Counter
from pathlib import Path

DES = Path(__file__).resolve().parent.parent / 'desafio'
CERCA = 0.15
filas = list(csv.DictReader(open(DES / 'desafio.csv')))
errores, avisos = [], []
for f in filas:
    lbl = DES / 'labels' / (Path(f['archivo']).stem + '.txt')
    if not (DES / 'images' / f['archivo']).is_file() or not lbl.is_file():
        errores.append(f"{f['archivo']}: falta imagen o etiqueta"); continue
    L = [l.split() for l in lbl.read_text().splitlines() if l.strip()]
    cab = []
    for l in L:
        if len(l) != 5 or l[0] not in ('0', '1', '2') or not all(0 <= float(v) <= 1 for v in l[1:]):
            errores.append(f"{f['archivo']}: línea inválida {' '.join(l)}"); continue
        if l[0] in ('0', '2'):
            cab.append((l[0], float(l[4])))
    if not cab:
        errores.append(f"{f['archivo']}: sin cabeza anotada"); continue
    if f['escenario'] == 'casco' and any(k == '2' for k, _ in cab):
        avisos.append(f"{f['archivo']}: escenario casco con cabeza descubierta")
    if f['escenario'] != 'casco' and any(k == '0' for k, _ in cab):
        avisos.append(f"{f['archivo']}: escenario {f['escenario']} con casco")
    tiene_chaleco = any(l[0] == '1' for l in L)
    if (f['chaleco'] == 'si') != tiene_chaleco:
        avisos.append(f"{f['archivo']}: chaleco={f['chaleco']} pero {'hay' if tiene_chaleco else 'no hay'} caja de chaleco")
    f['encuadre'] = 'cerca' if max(h for _, h in cab) >= CERCA else 'lejos'

print('\n'.join(['ERROR ' + e for e in errores] + ['aviso ' + a for a in avisos]) or 'sin errores ni avisos')
assert not errores, f'{len(errores)} errores: corregir antes de cerrar'
with open(DES / 'desafio.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
for k, n in sorted(Counter((f['escenario'], f['chaleco'], f['encuadre']) for f in filas).items()):
    print(f'{k[0]:9s} chaleco={k[1]:2s} {k[2]:5s} {n:4d}')
print('total', len(filas))
