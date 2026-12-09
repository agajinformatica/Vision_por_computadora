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
# GENERADO por extraer_funciones_05.py — NO EDITAR A MANO.
# Funciones copiadas literalmente de 05_entrenamiento_semillas.ipynb
SHA1_NOTEBOOK_05 = '6945d71e54fec7522804deefbf07554c9c3e9c0b'

import io, json, contextlib
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image
from ultralytics.data.utils import exif_size

# Constantes de 05 que usan estas funciones (mismos valores).
CLASES = ['casco', 'chaleco']
NC = len(CLASES)
IOU_EMPAREJAMIENTO = 0.5
VACIO = np.zeros((0, 6))


def ruta_etiqueta(img):
    s = str(img)
    return Path('/labels/'.join(s.rsplit('/images/', 1))).with_suffix('.txt')


def leer_gt(img):
    """Devuelve {'W','H','cajas'}; cajas (n,5) = [clase, x1, y1, x2, y2] en px originales."""
    with Image.open(img) as imagen:
        W, H = exif_size(imagen)
        rotada = (W, H) != imagen.size
    filas = []
    lbl = ruta_etiqueta(img)
    if lbl.is_file():
        for linea in lbl.read_text().splitlines():
            v = linea.split()
            if not v:
                continue
            c, xy = float(v[0]), np.array(v[1:], dtype=np.float32)
            if len(xy) == 4:                       # caja xywh normalizada
                xc, yc, w, h = xy
            else:                                  # polígono: Ultralytics usa su caja envolvente
                xs, ys = xy[0::2], xy[1::2]
                xc, yc, w, h = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, np.ptp(xs), np.ptp(ys)
            filas.append([c, xc, yc, w, h])
    lb = np.unique(np.array(filas, dtype=np.float32).reshape(-1, 5), axis=0)
    cajas = np.zeros((len(lb), 5))
    if len(lb):
        cajas[:, 0] = lb[:, 0]
        cajas[:, 1] = (lb[:, 1] - lb[:, 3] / 2) * W
        cajas[:, 2] = (lb[:, 2] - lb[:, 4] / 2) * H
        cajas[:, 3] = (lb[:, 1] + lb[:, 3] / 2) * W
        cajas[:, 4] = (lb[:, 2] + lb[:, 4] / 2) * H
    return {'W': int(W), 'H': int(H), 'cajas': cajas, 'rotada': rotada}


def iou_matriz(a, b):
    """IoU entre cajas xyxy: a (n,4) y b (m,4) -> (n,m)."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area_a = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])
    area_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return inter / np.maximum(area_a[:, None] + area_b[None, :] - inter, 1e-12)


def emparejar(pred, gt, iou_min=IOU_EMPAREJAMIENTO, misma_clase=True):
    """Emparejamiento voraz por confianza descendente, uno a uno.

    pred: (n,6) [x1,y1,x2,y2,conf,clase]   gt: (m,5) [clase,x1,y1,x2,y2]
    Cada predicción, de mayor a menor confianza, toma el GT libre con mayor IoU si IoU >= iou_min.
    misma_clase=True solo admite pares de la misma clase (aciertos); False admite cualquier par.
    Devuelve (n,) con el índice del GT asignado o -1.
    """
    asignado = np.full(len(pred), -1, dtype=int)
    if len(pred) == 0 or len(gt) == 0:
        return asignado
    iou = iou_matriz(pred[:, :4], gt[:, 1:5])
    if misma_clase:
        iou = np.where(pred[:, 5][:, None] == gt[:, 0][None, :], iou, -1.0)
    orden = np.argsort(-pred[:, 4], kind='stable')
    orden = orden[(iou[orden] >= iou_min).any(1)]      # las demás no pueden emparejarse
    libre = np.ones(len(gt), dtype=bool)
    for i in orden:
        fila = np.where(libre, iou[i], -1.0)
        j = int(fila.argmax())
        if fila[j] >= iou_min:
            asignado[i] = j
            libre[j] = False
    return asignado


def filtrar(pred, tau_clase):
    """Cajas con confianza >= tau de su clase. tau_clase: array (NC,)."""
    if len(pred) == 0:
        return pred
    return pred[pred[:, 4] >= np.asarray(tau_clase)[pred[:, 5].astype(int)]]


def tabla_emparejamientos(preds, gts):
    """Empareja todas las imágenes a conf mínima y concatena conf, clase, acierto e imagen."""
    conf, cls, tp, img = [], [], [], []
    n_gt = np.zeros(NC, dtype=int)
    for k, (clave, g) in enumerate(gts.items()):
        p = preds.get(clave, VACIO)
        a = emparejar(p, g['cajas'])
        conf.append(p[:, 4]); cls.append(p[:, 5].astype(int)); tp.append(a >= 0); img.append(np.full(len(p), k))
        n_gt += np.bincount(g['cajas'][:, 0].astype(int), minlength=NC)
    return {'conf': np.concatenate(conf), 'cls': np.concatenate(cls), 'tp': np.concatenate(tp),
            'img': np.concatenate(img), 'n_gt': n_gt}


def conteos_tau(tabla, taus):
    """TP, FP, FN por clase para cada τ. taus: (T,) común o (T,NC) por clase. Devuelve 3 arrays (T,NC)."""
    taus = np.asarray(taus, dtype=float)
    taus = np.repeat(taus[:, None], NC, axis=1) if taus.ndim == 1 else taus
    TP, FP, FN = (np.zeros(taus.shape) for _ in range(3))
    for c in range(NC):
        sel = tabla['cls'] == c
        s, t = tabla['conf'][sel], tabla['tp'][sel]
        o = np.argsort(-s, kind='stable')
        s, t = s[o], t[o]
        acum = np.concatenate([[0], np.cumsum(t)])
        k = np.searchsorted(-s, -taus[:, c], side='right')     # nº de cajas con conf >= τ
        TP[:, c] = acum[k]; FP[:, c] = k - acum[k]; FN[:, c] = tabla['n_gt'][c] - acum[k]
    return TP, FP, FN


def div(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return np.divide(a, b, out=np.zeros(np.broadcast(a, b).shape), where=b > 0)


def prf(TP, FP, FN):
    """Devuelve P, R, F1, F2 (mismo shape que la entrada). Sin cajas -> P = 0."""
    P, R = div(TP, TP + FP), div(TP, TP + FN)
    return P, R, div(2 * P * R, P + R), div(5 * P * R, 4 * P + R)


def resumen_operacion(TP, FP, FN, taus_clase):
    """Métricas en un único punto de operación. TP, FP, FN: (NC,)."""
    P, R, F1, F2 = prf(TP, FP, FN)
    Pm, Rm, F1m, F2m = prf(TP.sum(), FP.sum(), FN.sum())
    return {'tau': {c: float(taus_clase[i]) for i, c in enumerate(CLASES)},
            'por_clase': {c: {'TP': int(TP[i]), 'FP': int(FP[i]), 'FN': int(FN[i]), 'P': P[i], 'R': R[i],
                              'F1': F1[i], 'F2': F2[i]} for i, c in enumerate(CLASES)},
            'macro': {'P': P.mean(), 'R': R.mean(), 'F1': F1.mean(), 'F2': F2.mean()},
            'micro': {'P': Pm, 'R': Rm, 'F1': F1m, 'F2': F2m}}


def ap_101(tabla, c):
    """AP50 de la clase c con el emparejamiento propio: media de la precisión envolvente en 101 puntos
    de recall, como COCO y como compute_ap de Ultralytics 8.4 (cero más allá del recall máximo)."""
    n = tabla['n_gt'][c]
    if n == 0:
        return None
    sel = tabla['cls'] == c
    t = tabla['tp'][sel][np.argsort(-tabla['conf'][sel], kind='stable')]
    if len(t) == 0:
        return 0.0
    tpc = np.cumsum(t)
    rec, prec = tpc / n, tpc / np.arange(1, len(t) + 1)
    env = np.maximum.accumulate(prec[::-1])[::-1]
    i = np.searchsorted(rec, np.linspace(0, 1, 101), side='left')
    return float(np.where(i < len(env), env[np.minimum(i, len(env) - 1)], 0.0).mean())


def leer_predicciones(json_path, claves):
    """predictions.json de Ultralytics -> {ruta: (n,6) [x1,y1,x2,y2,conf,clase]} en px originales."""
    por_nombre = {Path(k).name: k for k in claves}
    filas = defaultdict(list)
    if json_path is not None and Path(json_path).exists():
        for d in json.loads(Path(json_path).read_text()):
            x, y, w, h = d['bbox']
            filas[por_nombre[d['file_name']]].append([x, y, x + w, y + h, d['score'], d['category_id'] - 1])
    preds = {k: np.array(v, dtype=float).reshape(-1, 6) for k, v in filas.items()}
    ids = np.concatenate([p[:, 5] for p in preds.values()] + [np.zeros(0)])
    assert set(np.unique(ids)) <= set(range(NC)), f'category_id inesperado: {np.unique(ids) + 1}'
    return preds


def preparar_coco(preds, gts, max_det=100):
    """GT y predicciones en formato COCO (px originales). Devuelve (coco_gt, coco_dt, id_por_clave) o None."""
    from pycocotools.coco import COCO
    imagenes, anotaciones, dets, ids = [], [], [], {}
    for k, (clave, g) in enumerate(gts.items(), start=1):
        ids[clave] = k
        imagenes.append({'id': k, 'width': g['W'], 'height': g['H'], 'file_name': Path(clave).name})
        for c, x1, y1, x2, y2 in g['cajas']:
            w, h = x2 - x1, y2 - y1
            anotaciones.append({'id': len(anotaciones) + 1, 'image_id': k, 'category_id': int(c) + 1,
                                'bbox': [x1, y1, w, h], 'area': w * h, 'iscrowd': 0})
        p = preds.get(clave, VACIO)
        p = p[np.argsort(-p[:, 4], kind='stable')[:max_det]]
        for x1, y1, x2, y2, s, c in p:
            dets.append([k, x1, y1, x2 - x1, y2 - y1, s, int(c) + 1])
    if not dets or not anotaciones:
        return None
    coco_gt = COCO()
    coco_gt.dataset = {'images': imagenes, 'annotations': anotaciones,
                       'categories': [{'id': i + 1, 'name': c} for i, c in enumerate(CLASES)]}
    with contextlib.redirect_stdout(io.StringIO()):
        coco_gt.createIndex()
        coco_dt = coco_gt.loadRes(np.array(dets, dtype=float))
    return coco_gt, coco_dt, ids


def resumir_coco(coco_gt, coco_dt, ids, img_ids=None, max_det=100):
    """AP50-95 y AP50 global y por clase, por tamaño COCO, sobre todas las imágenes o sobre img_ids."""
    from pycocotools.cocoeval import COCOeval
    E = COCOeval(coco_gt, coco_dt, 'bbox')
    E.params.maxDets = [1, 10, max_det]
    if img_ids is not None:
        E.params.imgIds = sorted(img_ids)
    with contextlib.redirect_stdout(io.StringIO()):
        E.evaluate(); E.accumulate(); E.summarize()
    prec = E.eval['precision'][..., -1]          # [IoU, recall, clase, área]
    areas = ['all', 'small', 'medium', 'large']

    def media(x):
        v = x[x > -1]
        return float(v.mean()) if v.size else None

    salida = {'herramienta': 'pycocotools', 'maxDets': max_det,
              'stats_coco': dict(zip(['AP', 'AP50', 'AP75', 'AP_small', 'AP_medium', 'AP_large'],
                                     map(float, E.stats[:6])))}
    for nombre, k in [('global', slice(None))] + [(c, [i]) for i, c in enumerate(CLASES)]:
        salida[nombre] = {a: {'AP50-95': media(prec[:, :, k, j]), 'AP50': media(prec[0, :, k, j])}
                          for j, a in enumerate(areas)}
    return salida


def conteos_por_foto(preds, gts, tau_clase):
    """Arrays (n_imagenes, NC): objetos predichos (conf >= τ) y objetos etiquetados."""
    pc = np.array([np.bincount(filtrar(preds.get(k, VACIO), tau_clase)[:, 5].astype(int), minlength=NC)
                   for k in gts])
    gc_ = np.array([np.bincount(g['cajas'][:, 0].astype(int), minlength=NC) for g in gts.values()])
    return pc.reshape(-1, NC), gc_.reshape(-1, NC)


def resumen_conteo(pc, gc_):
    err = pc - gc_
    return {c: {'MAE': np.abs(err[:, i]).mean(), 'sesgo': err[:, i].mean(),
                'pct_exacto': 100 * (err[:, i] == 0).mean(), 'n_imagenes': len(err),
                'objetos_reales': int(gc_[:, i].sum()), 'objetos_predichos': int(pc[:, i].sum())}
            for i, c in enumerate(CLASES)}

# — copiado literalmente de 09_verificador_cabeza.py por generar_externo.py —
CONF_MIN        = 0.05

IOU_NMS         = 0.7

IMGSZ_DET       = 640

IMGSZ_CLS       = 128

CONTEXTO        = 1.6

IOU_POSITIVO    = 0.5

IOU_POS_SH17    = 0.3

IOA_CASCO_EN_CABEZA = 0.3

SH17 = {'helmet': 10, 'head': 12, 'safety-vest': 16}

CLASES_VERIF = ['casco', 'sin_casco']

CONDICIONES = ('sin_verificador', 'con_verificador', 'umbral_alto')

def log(*a):
    print(f'[{(time.time() - T0) / 60:6.1f} min]', *a, flush=True)

def buscar(base, condicion, max_prof=7):
    cola = [(Path(base), 0)]
    while cola:
        d, p = cola.pop(0)
        try:
            if condicion(d):
                return d
            if p < max_prof:
                cola += [(s, p + 1) for s in sorted(d.iterdir())
                         if s.is_dir() and s.name not in ('images', 'labels')]
        except (PermissionError, OSError):
            pass
    return None

def gt_sh17(img):
    """Cascos, cabezas y chalecos de SH17 en px originales (orientación EXIF aplicada, como cv2)."""
    if not (RAIZ_SH17 / 'labels' / (img.stem + '.txt')).is_file():
        return None
    g = leer_gt(img)             # busca la etiqueta cambiando /images/ por /labels/
    c = g['cajas']
    return {'W': g['W'], 'H': g['H'],
            'casco': c[c[:, 0] == SH17['helmet'], 1:5],
            'cabeza': c[c[:, 0] == SH17['head'], 1:5],
            'chaleco': c[c[:, 0] == SH17['safety-vest'], 1:5]}

def ioa(a, b):
    """Fracción del área de cada caja de a cubierta por cada caja de b: (n,m)."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    return inter / np.maximum(((a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1]))[:, None], 1e-12)

def cabezas_descubiertas(g):
    """Máscara de las cabezas de SH17 sin casco encima."""
    if len(g['cabeza']) == 0:
        return np.zeros(0, bool)
    if len(g['casco']) == 0:
        return np.ones(len(g['cabeza']), bool)
    return ioa(g['cabeza'], g['casco']).max(1) < IOA_CASCO_EN_CABEZA

def centro_dentro(p, cajas):
    """(n,m): el centro de cada caja de p cae dentro de cada caja de cajas."""
    if len(p) == 0 or len(cajas) == 0:
        return np.zeros((len(p), len(cajas)), bool)
    cx, cy = (p[:, 0] + p[:, 2]) / 2, (p[:, 1] + p[:, 3]) / 2
    return ((cx[:, None] >= cajas[None, :, 0]) & (cx[:, None] <= cajas[None, :, 2]) &
            (cy[:, None] >= cajas[None, :, 1]) & (cy[:, None] <= cajas[None, :, 3]))

def etiquetar_sh17(p, g):
    """Etiqueta de cada candidato p (n,>=4) en SH17: 'casco', 'sin_casco' o None (descartado)."""
    if len(p) == 0:
        return []
    iou_c = iou_matriz(p[:, :4], g['casco']).max(1) if len(g['casco']) else np.zeros(len(p))
    desc = cabezas_descubiertas(g)
    en_desc = centro_dentro(p, g['cabeza'][desc]).any(1) if desc.any() else np.zeros(len(p), bool)
    return ['casco' if iou_c[k] >= IOU_POS_SH17 else ('sin_casco' if en_desc[k] else None) for k in range(len(p))]

def leer_bgr(ruta):
    img = cv2.imread(str(ruta))                # aplica la orientación EXIF, como Ultralytics
    assert img is not None, ruta
    return img

def recorte(img, caja):
    """Cuadrado centrado en la caja, de lado CONTEXTO × max(w, h), relleno gris fuera de la imagen,
    redimensionado a IMGSZ_CLS. Devuelve BGR uint8."""
    x1, y1, x2, y2 = caja[:4]
    lado = max(x2 - x1, y2 - y1, 2) * CONTEXTO
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    a, b = int(round(cx - lado / 2)), int(round(cy - lado / 2))
    L = int(round(lado))
    H, W = img.shape[:2]
    lienzo = np.full((L, L, 3), 114, np.uint8)
    xa, ya, xb, yb = max(a, 0), max(b, 0), min(a + L, W), min(b + L, H)
    if xb > xa and yb > ya:
        lienzo[ya - b:yb - b, xa - a:xb - a] = img[ya:yb, xa:xb]
    return cv2.resize(lienzo, (IMGSZ_CLS, IMGSZ_CLS), interpolation=cv2.INTER_AREA)

def predecir(rutas, clases=(0,), lote=16):
    """{ruta: (n,6) [x1,y1,x2,y2,conf,clase]} con conf >= CONF_MIN."""
    salida = {}
    for i in range(0, len(rutas), lote):
        trozo = rutas[i:i + lote]
        for r, res in zip(trozo, DETECTOR.predict([str(x) for x in trozo], conf=CONF_MIN, iou=IOU_NMS,
                                                  imgsz=IMGSZ_DET, classes=list(clases), device=DISPOSITIVO,
                                                  verbose=False)):
            b = res.boxes
            salida[r] = np.concatenate([b.xyxy.cpu().numpy(), b.conf.cpu().numpy()[:, None],
                                        b.cls.cpu().numpy()[:, None]], 1) if len(b) else np.zeros((0, 6))
    return salida

def p_sin_casco(crops, lote=512):
    """p(sin_casco) de una lista de recortes BGR IMGSZ_CLS×IMGSZ_CLS."""
    salida = []
    for i in range(0, len(crops), lote):
        res = VERIF.predict(crops[i:i + lote], imgsz=IMGSZ_CLS, device=DISPOSITIVO, verbose=False)
        salida += [float(r.probs.data[1]) for r in res]
    return np.array(salida)

def puntuar(cajas, img):
    return p_sin_casco([recorte(img, c) for c in cajas]) if len(cajas) else np.zeros(0)

def metricas_cls(es_sin, descarta):
    """Matriz 2×2 (filas real casco/sin_casco, columnas predicho), P/R/F1 por clase, macro-F1, exactitud y
    'exactitud_mayoritaria' = fracción de la clase MÁS FRECUENTE DE ESTE CONJUNTO (en validación es «casco»; en
    la prueba de SH17 es «sin casco»). La línea base del paper es la clase mayoritaria del ENTRENAMIENTO, «casco»
    (= el detector solo); su exactitud, n_casco / n, la calcula 10_agregar_verificador.py desde la matriz."""
    es_sin, descarta = np.asarray(es_sin, bool), np.asarray(descarta, bool)
    M = [[int((~es_sin & ~descarta).sum()), int((~es_sin & descarta).sum())],
         [int((es_sin & ~descarta).sum()), int((es_sin & descarta).sum())]]
    pc = {}
    for i, c in enumerate(CLASES_VERIF):
        tp, fp, fn = M[i][i], M[1 - i][i], M[i][1 - i]
        P = tp / (tp + fp) if tp + fp else 0.0
        R = tp / (tp + fn) if tp + fn else 0.0
        pc[c] = {'P': P, 'R': R, 'F1': 2 * P * R / (P + R) if P + R else 0.0, 'n': tp + fn}
    n = len(es_sin)
    return {'matriz': M, 'por_clase': pc, 'macro_F1': np.mean([pc[c]['F1'] for c in CLASES_VERIF]),
            'exactitud': (M[0][0] + M[1][1]) / n if n else None,
            'exactitud_mayoritaria': max(es_sin.mean(), 1 - es_sin.mean()) if n else None, 'n': n}

def aplicar(p, img, cond):
    """Predicciones (n,6) tras la condición. Solo se tocan los cascos con conf >= CONF_MIN."""
    if cond == 'sin_verificador' or len(p) == 0:
        return p
    sel = np.flatnonzero((p[:, 5] == 0) & (p[:, 4] >= CONF_MIN))
    keep = np.ones(len(p), bool)
    if cond == 'umbral_alto':
        keep[sel] = p[sel, 4] >= TAU_ALTO
    elif len(sel):
        keep[sel] = puntuar(p[sel, :4], img) < THETA
    return p[keep]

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
