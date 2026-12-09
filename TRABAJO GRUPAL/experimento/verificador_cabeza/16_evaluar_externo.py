"""Evaluación con los verificadores YA ENTRENADOS (sin reentrenar): figura de peores casos y E3.

Kernel de Kaggle en GPU T4, como las semillas. Usa las salidas de los kernels de semilla (detector y verificador de cada semilla,
θ y τ alto) y las funciones de 09_verificador_cabeza.py copiadas literalmente por generar_externo.py
(marca <<FUNCIONES_09>>), de modo que la lógica es la misma que produjo los resultados del paper.

  A · Peores casos (semilla 42). Rehace los candidatos de la prueba de SH17 como 09, COMPRUEBA que la matriz
      del verificador es idéntica a la de resultados_verificador_s42.json y dibuja una figura limpia
      (fig_peores_limpia.png) con su tabla de p y conf (peores_casos_s42.csv).
  B · E3 (si el conjunto de desafío está montado): para cada semilla, cabezas tomadas por casco, cascos y
      chalecos detectados por escenario × chaleco × encuadre, en las tres condiciones de 09
      (e3_semillas.json, e3_filas.csv). Comprueba además que ninguna foto del desafío sea copia de una del
      corpus (md5 y dHash), como en la partición por grupos.
"""
import os, re, sys, subprocess, json, time, csv, hashlib
from pathlib import Path

VERSION_ULTRALYTICS = '8.4.226'
EN_KAGGLE = Path('/kaggle/input').exists()
if EN_KAGGLE:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', f'ultralytics=={VERSION_ULTRALYTICS}'], check=True)

import numpy as np
import cv2
import torch
import ultralytics
from ultralytics import YOLO
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

assert ultralytics.__version__ == VERSION_ULTRALYTICS
AQUI = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
if not EN_KAGGLE:
    sys.path.insert(0, str(AQUI))
T0 = time.time()
DISPOSITIVO = 0 if torch.cuda.is_available() else 'cpu'
SEMILLAS = (42, 7, 123, 2026)
SEMILLA_FIGURA = 42
PRUEBA_RAPIDA = False
# <<FUNCIONES_05>>
# <<FUNCIONES_09>>

ENTRADA = Path('/kaggle/input') if EN_KAGGLE else AQUI.parent
SALIDA = Path('/kaggle/working') if EN_KAGGLE else AQUI.parent / 'resultados_verificador' / 'externo'
SALIDA.mkdir(parents=True, exist_ok=True)

RAIZ_SH17 = buscar(ENTRADA if EN_KAGGLE else ENTRADA.parent / 'dataset',
                   lambda d: (d / 'train_files.txt').is_file() and (d / 'labels').is_dir())
DIR_GRUPOS = buscar(ENTRADA if EN_KAGGLE else AQUI, lambda d: (d / 'grupos_sh17.csv').is_file())
RAIZ_DESAFIO = buscar(ENTRADA, lambda d: (d / 'desafio.csv').is_file())
RAIZ_CORPUS = buscar(ENTRADA, lambda d: (d / 'data.yaml').is_file() and (d / 'train' / 'images').is_dir())
log('SH17:', RAIZ_SH17, '| grupos:', DIR_GRUPOS, '| desafío:', RAIZ_DESAFIO, '| corpus:', RAIZ_CORPUS)

GRUPOS = {f['imagen']: f for f in csv.DictReader(open(DIR_GRUPOS / 'grupos_sh17.csv'))}
SH17_TEST = sorted(RAIZ_SH17 / 'images' / n for n, f in GRUPOS.items() if f['split'] == 'test')


def cargar_semilla(s):
    """Detector, τ de F2, verificador, θ y τ alto de la semilla s (salidas de sus kernels)."""
    global DETECTOR, VERIF, TAU, THETA, TAU_ALTO, SEMILLA
    d_det = buscar(ENTRADA, lambda d: (d / f'resultados_semilla_{s}.json').is_file())
    d_ver = buscar(ENTRADA, lambda d: (d / f'resultados_verificador_s{s}.json').is_file())
    ref = json.loads((d_det / f'resultados_semilla_{s}.json').read_text())
    rv = json.loads((d_ver / f'resultados_verificador_s{s}.json').read_text())
    assert not rv['prueba_rapida'] and rv['semilla'] == s
    SEMILLA = s
    TAU = ref['modelos']['yolo26n']['test_tau_global']['tau']['casco']
    assert TAU == rv['detector']['tau_F2']
    THETA, TAU_ALTO = rv['umbral']['theta'], rv['umbral']['tau_alto']
    DETECTOR = YOLO(str(d_det / 'yolo26n_best.pt'))
    VERIF = YOLO(str(d_ver / f'verificador_s{s}.pt'))
    return rv


# ── A · Peores casos de la semilla 42, con comprobación de identidad ─────────────────────────────────
rv = cargar_semilla(SEMILLA_FIGURA)
log('A · candidatos de la prueba de SH17, semilla', SEMILLA)
cand = predecir(SH17_TEST)
CAND = []
for r in SH17_TEST:
    g = gt_sh17(r)
    if g is None:
        continue
    p = cand[r]
    img = leer_bgr(r) if len(p) else None
    ps = puntuar(p[:, :4], img) if len(p) else np.zeros(0)
    for k, et in enumerate(etiquetar_sh17(p, g)):
        if et and p[k, 4] >= TAU:
            CAND.append({'imagen': r.name, 'clase': et, 'p': float(ps[k]), 'conf': float(p[k, 4]),
                         'recorte': recorte(img, p[k])})
es_sin = np.array([c['clase'] == 'sin_casco' for c in CAND])
M = metricas_cls(es_sin, np.array([c['p'] for c in CAND]) >= THETA)['matriz']
M_ref = rv['E2_sh17']['clasificacion_candidatos_tau_F2']['verificador']['matriz']
log('matriz', M, '| publicada', M_ref)
assert M == M_ref, 'los candidatos no coinciden con los del kernel de la semilla'

fr = sorted([c for c in CAND if c['clase'] == 'casco' and c['p'] >= THETA], key=lambda c: -c['p'])[:8]
fa = sorted([c for c in CAND if c['clase'] == 'sin_casco' and c['p'] < THETA], key=lambda c: c['p'])[:8]
fig, axs = plt.subplots(2, 8, figsize=(8 * 1.25, 2 * 1.62))
for fila, (items, nombre) in enumerate(((fr, 'a'), (fa, 'b'))):
    for j in range(8):
        a = axs[fila, j]; a.set_xticks([]); a.set_yticks([])
        for lado in a.spines.values():
            lado.set_linewidth(0.4)
        if j < len(items):
            it = items[j]
            a.imshow(cv2.cvtColor(it['recorte'], cv2.COLOR_BGR2RGB))
            a.set_xlabel(f"p = {it['p']:.2f} · conf = {it['conf']:.2f}", fontsize=6.5, labelpad=2)
        else:
            a.axis('off')
    axs[fila, 0].set_ylabel(f'({nombre})', fontsize=9, rotation=0, labelpad=12, va='center')
fig.subplots_adjust(left=0.035, right=0.995, top=0.99, bottom=0.07, wspace=0.06, hspace=0.32)
fig.savefig(SALIDA / 'fig_peores_limpia.png', dpi=300)
plt.close(fig)
with open(SALIDA / f'peores_casos_s{SEMILLA}.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['fila', 'posicion', 'imagen', 'clase_real', 'p_sin_casco', 'conf', 'theta'])
    for fila, items in (('a_cascos_descartados', fr), ('b_cabezas_aceptadas', fa)):
        for j, it in enumerate(items):
            w.writerow([fila, j + 1, it['imagen'], it['clase'], it['p'], it['conf'], THETA])
log('A listo')

# ── B · E3: conjunto de desafío ──────────────────────────────────────────────────────────────────────
E3_RES = None
if RAIZ_DESAFIO is not None:
    filas = list(csv.DictReader(open(RAIZ_DESAFIO / 'desafio.csv')))

    # fuga: ¿alguna foto del desafío es copia (md5 o dHash ≤ 8) de una del corpus?
    def dhash(ruta):
        g = cv2.imread(str(ruta), cv2.IMREAD_GRAYSCALE)
        g = cv2.resize(g, (9, 8), interpolation=cv2.INTER_AREA)
        return int(''.join('1' if b else '0' for b in (g[:, 1:] > g[:, :-1]).ravel()), 2)
    md5 = lambda r: hashlib.md5(r.read_bytes()).hexdigest()
    fuga = None
    if RAIZ_CORPUS is not None:
        corpus = [p for s in ('train', 'valid', 'val', 'test') for p in (RAIZ_CORPUS / s / 'images').glob('*')
                  if (RAIZ_CORPUS / s / 'images').is_dir()]
        hc = np.array([dhash(p) for p in corpus], dtype=np.uint64)
        mc = {md5(p) for p in corpus}
        fuga = []
        for f in filas:
            r = RAIZ_DESAFIO / 'images' / f['archivo']
            h = np.uint64(dhash(r))
            dist = np.array([bin(int(x)).count('1') for x in (hc ^ h)])
            if md5(r) in mc or dist.min() <= 8:
                fuga.append({'archivo': f['archivo'], 'md5_igual': md5(r) in mc, 'dhash_min': int(dist.min())})
        log('fuga desafío↔corpus:', len(fuga), 'de', len(filas), '(corpus:', len(corpus), 'imágenes)')

    TODAS = []
    E3_RES = {}
    for s in SEMILLAS:
        cargar_semilla(s)
        log('E3 · semilla', s)
        E3_filas = []
        # — copia de la sección 7 de 09_verificador_cabeza.py —
        for f in filas:
            r = RAIZ_DESAFIO / 'images' / f['archivo']
            img = leer_bgr(r)
            H, W = img.shape[:2]
            lbl = RAIZ_DESAFIO / 'labels' / (Path(f['archivo']).stem + '.txt')
            L = np.array([list(map(float, l.split()[:5])) for l in lbl.read_text().splitlines() if l.strip()]).reshape(-1, 5)
            cajas = np.stack([L[:, 0], (L[:, 1] - L[:, 3] / 2) * W, (L[:, 2] - L[:, 4] / 2) * H,
                              (L[:, 1] + L[:, 3] / 2) * W, (L[:, 2] + L[:, 4] / 2) * H], 1)
            p = predecir([r], clases=(0, 1))[r]
            for cond in CONDICIONES:
                q = aplicar(p, img, cond)
                q = q[q[:, 4] >= TAU]
                qc, qv = q[q[:, 5] == 0], q[q[:, 5] == 1]
                for c in cajas[cajas[:, 0] == 2, 1:]:
                    E3_filas.append({**f, 'cond': cond, 'tipo': 'cabeza_tomada_por_casco',
                                     'evento': bool(centro_dentro(qc, c[None]).any())})
                for c in cajas[cajas[:, 0] == 0, 1:]:
                    E3_filas.append({**f, 'cond': cond, 'tipo': 'casco_detectado',
                                     'evento': bool(len(qc) and iou_matriz(c[None], qc[:, :4]).max() >= IOU_POSITIVO)})
                for c in cajas[cajas[:, 0] == 1, 1:]:
                    E3_filas.append({**f, 'cond': cond, 'tipo': 'chaleco_detectado',
                                     'evento': bool(len(qv) and iou_matriz(c[None], qv[:, :4]).max() >= IOU_POSITIVO)})
                if f['chaleco'] == 'no':
                    E3_filas.append({**f, 'cond': cond, 'tipo': 'foto_sin_chaleco_con_chaleco_predicho',
                                     'evento': bool(len(qv))})
        agg = {}
        for x in E3_filas:
            for enc in (x['encuadre'], 'todos'):
                for esc in (x['escenario'], 'todos'):
                    k = f"{x['cond']}/{x['tipo']}/{esc}/chaleco_{x['chaleco']}/{enc}"
                    agg.setdefault(k, []).append(x['evento'])
                    k2 = f"{x['cond']}/{x['tipo']}/{esc}/todos/{enc}"
                    if k2 != k:
                        agg.setdefault(k2, []).append(x['evento'])
        E3_RES[s] = {k: {'n': len(v), 'tasa': float(np.mean(v))} for k, v in agg.items()}
        TODAS += [{**x, 'semilla': s} for x in E3_filas]
        log('E3', s, {c: E3_RES[s].get(f'{c}/cabeza_tomada_por_casco/todos/todos/todos') for c in CONDICIONES})
    with open(SALIDA / 'e3_filas.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(TODAS[0].keys())); w.writeheader(); w.writerows(TODAS)
    (SALIDA / 'e3_semillas.json').write_text(json.dumps(
        {'version': 'epp-e3/1', 'fotos': len(filas), 'fuga_corpus': fuga, 'semillas': E3_RES,
         'criterios': {'cabeza_tomada': 'centro de un casco predicho (conf >= τ) dentro de la cabeza',
                       'casco_o_chaleco_detectado': f'IoU >= {IOU_POSITIVO}'}},
        indent=1, ensure_ascii=False))

(SALIDA / 'externo.json').write_text(json.dumps(
    {'figura_semilla': SEMILLA_FIGURA, 'matriz_verificada': M, 'n_peores': [len(fr), len(fa)],
     'e3': E3_RES is not None, 'minutos': (time.time() - T0) / 60}, indent=1))
log('listo')
