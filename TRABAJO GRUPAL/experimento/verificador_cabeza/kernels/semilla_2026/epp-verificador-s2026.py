#!/usr/bin/env python3
"""
Verificador de cabeza: segunda etapa que revisa cada «casco» del detector y descarta los que son una
cabeza descubierta (calva, con cabello, con gorra o sombrero).

    detector YOLO26n (sin cambios, el del paper) ──► caja «casco» ──► recorte ──► clasificador
                                                                                 casco | sin_casco

El detector NO se reentrena: las cifras de la comparación principal del paper no cambian. Este script
entrena y evalúa solo la segunda etapa, con la semilla del detector que recibe.

Responde, para la segunda etapa, las preguntas de las láminas del docente (2 dic 2026):
  · ¿cuántas fotos por clase?          → conteo de recortes por clase, fuente y tipo, y razón casco:sin_casco
  · ¿cuánto saca la clase mayoritaria? → exactitud del «siempre casco» junto a la del verificador
  · ¿macro-F1 y matriz?                → matriz 2×2, P/R/F1 por clase y macro-F1, en validación y prueba
  · ¿qué error cuesta más? / ¿umbral?  → θ elegido en VALIDACIÓN con un coste fijado antes (perder ≤ 1 % de
                                          cascos reales); curva de compromiso; antes/después con números
  · ¿contra qué línea base?            → clase mayoritaria, «subir el umbral del detector» al mismo coste y
                                          una técnica clásica (HOG + regresión logística) al mismo coste
  · ¿qué mAP?                          → AP50 y AP50-95 por clase y por tamaño, sin/con verificador
  · ¿contra qué cuentas?               → MAE del conteo por foto, sin/con verificador y umbral alto
  · ¿cómo partiste los datos?          → corpus: partición por grupos de la semilla; SH17: partición por
                                          grupos de 08_grupos_sh17.py (sesiones de Pexels juntas)
  · ¿preentrenado? peores casos        → yolo26n-cls de ImageNet; mosaico de falsos rechazos y aceptaciones

Pasos:
  1. Datos: listas de la semilla, corpus, SH17 y sus grupos.
  2. Minado: el detector de la semilla predice «casco» (conf >= CONF_MIN) sobre train/val del corpus y
     sobre el pool de SH17. Cada candidato se etiqueta con la anotación:
       - corpus: IoU >= 0,5 con un casco anotado -> casco. El resto se descarta: Roboflow anota una sola
         clase por foto y un candidato sin pareja puede ser un casco real sin anotar.
       - SH17 (anota cabeza y casco en todas las fotos): IoU >= 0,3 con un casco -> casco; centro dentro de
         una cabeza sin casco -> sin_casco; lo demás se descarta.
     Se añaden recortes de la anotación de SH17: cascos, y la mitad superior de cada cabeza descubierta.
  3. Entrenamiento de yolo26n-cls (preentrenado en ImageNet) con la semilla.
  4. θ en validación, sobre los candidatos con conf >= τ (el régimen de operación).
  5. Evaluación de tres condiciones: sin verificador, con verificador y umbral alto del detector.
       E1 · prueba por grupos del corpus, con el predictions.json de la semilla (las predicciones del paper)
            y las funciones copiadas de 05: «sin verificador» reproduce el paper exactamente (assert).
       E2 · prueba de SH17 (grupos solo del val oficial), no vista por ningún modelo.
       E3 · conjunto de desafío anotado a mano, si está montado.
"""
# ── Parámetros: generar_kernels.py sustituye estas dos líneas. No cambies su formato. ──────────────
SEMILLA       = 2026       # 42, 7, 123 o 2026 — la del detector que se verifica
PRUEBA_RAPIDA = False     # True = submuestra y 2 épocas, para comprobar que todo corre

# ── Entorno ───────────────────────────────────────────────────────────────────────────────────────
import os, re, sys, subprocess, platform, shutil, json, time, gzip, hashlib, random, datetime, csv
from pathlib import Path

VERSION_ULTRALYTICS = '8.4.226'          # la misma de las semillas del detector
EN_KAGGLE = Path('/kaggle/input').exists()
if EN_KAGGLE:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', f'ultralytics=={VERSION_ULTRALYTICS}',
                    'pycocotools', 'scikit-image', 'scikit-learn'], check=True)

import numpy as np
import cv2
import torch
import ultralytics
from ultralytics import YOLO
from concurrent.futures import ThreadPoolExecutor
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

assert ultralytics.__version__ == VERSION_ULTRALYTICS, f'ultralytics {ultralytics.__version__}'

AQUI = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
if not EN_KAGGLE:
    sys.path.insert(0, str(AQUI))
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

if 'SHA1_NOTEBOOK_05' not in globals():
    from funciones_05 import *              # noqa: F401,F403 — modo local

T0 = time.time()
DISPOSITIVO = 0 if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu')

# ── Constantes del protocolo (iguales en todas las semillas; fijadas ANTES de ver resultados) ──────
CONF_MIN        = 0.05    # confianza mínima de los candidatos; cubre τ de F2 (0,13–0,145) y 0,25
IOU_NMS         = 0.7     # como en la evaluación del detector
IMGSZ_DET       = 640
IMGSZ_CLS       = 128
CONTEXTO        = 1.6     # el recorte es un cuadrado de lado CONTEXTO × max(ancho, alto) de la caja
IOU_POSITIVO    = 0.5     # corpus: candidato = casco si IoU >= 0,5 con un casco anotado
IOU_POS_SH17    = 0.3     # SH17 dibuja el casco con otro criterio de caja; se tolera más
IOA_CASCO_EN_CABEZA = 0.3 # una cabeza de SH17 «lleva casco» si un casco cubre >= 30 % de su caja
PERDIDA_MAX     = 0.01    # coste fijado: perder como mucho el 1 % de los cascos reales de validación
RAZON_MAX       = 3       # submuestreo en train: como mucho 3 recortes de casco por cada sin_casco
EPOCAS_CLS      = 2 if PRUEBA_RAPIDA else 30
LOTE_CLS        = 128
SH17 = {'helmet': 10, 'head': 12, 'safety-vest': 16}
CLASES_VERIF = ['casco', 'sin_casco']    # orden alfabético = índice que asigna Ultralytics
TAMANOS_640 = [('<32', 0, 32), ('32-96', 32, 96), ('>=96', 96, 1e9)]   # alto de la cabeza a 640 px
CONDICIONES = ('sin_verificador', 'con_verificador', 'umbral_alto')
MUESTRA = {'train': 400, 'val': 150, 'test': 300, 'sh17_pool': 300, 'sh17_test': 150}
N_PEORES = 16

random.seed(SEMILLA); np.random.seed(SEMILLA)


def log(*a):
    print(f'[{(time.time() - T0) / 60:6.1f} min]', *a, flush=True)


# ── 1 · Localizar entradas ────────────────────────────────────────────────────────────────────────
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


if EN_KAGGLE:
    ENTRADA, SALIDA = Path('/kaggle/input'), Path('/kaggle/working')
else:
    EXP = AQUI.parent
    ENTRADA, SALIDA = EXP, EXP / 'resultados_verificador' / f'semilla_{SEMILLA}'
SALIDA.mkdir(parents=True, exist_ok=True)
FIG = SALIDA / 'figuras'
FIG.mkdir(exist_ok=True)

DIR_SEMILLA = buscar(ENTRADA if EN_KAGGLE else ENTRADA / 'resultados_semillas',
                     lambda d: (d / f'resultados_semilla_{SEMILLA}.json').is_file())
RAIZ = (buscar(ENTRADA, lambda d: (d / 'data.yaml').is_file() and (d / 'train' / 'images').is_dir())
        if EN_KAGGLE else ENTRADA / 'dataset_unificado')
RAIZ_SH17 = buscar(ENTRADA if EN_KAGGLE else ENTRADA.parent / 'dataset',
                   lambda d: (d / 'train_files.txt').is_file() and (d / 'labels').is_dir())
DIR_GRUPOS = buscar(ENTRADA if EN_KAGGLE else AQUI, lambda d: (d / 'grupos_sh17.csv').is_file())
RAIZ_DESAFIO = buscar(ENTRADA, lambda d: (d / 'desafio.csv').is_file()) if EN_KAGGLE else \
    (ENTRADA / 'desafio' if (ENTRADA / 'desafio' / 'desafio.csv').is_file() else None)
log('semilla:', DIR_SEMILLA, '| corpus:', RAIZ, '| SH17:', RAIZ_SH17, '| grupos SH17:', DIR_GRUPOS,
    '| desafío:', RAIZ_DESAFIO)
assert DIR_SEMILLA and RAIZ and RAIZ_SH17 and DIR_GRUPOS, 'Falta un input (semilla, corpus, SH17 o grupos)'

REF = json.loads((DIR_SEMILLA / f'resultados_semilla_{SEMILLA}.json').read_text())
REF26 = REF['modelos']['yolo26n']
TAU = REF26['test_tau_global']['tau']['casco']           # τ de F2 de la semilla (elegido en val)
PESOS_DET = DIR_SEMILLA / 'yolo26n_best.pt'
assert PESOS_DET.is_file(), PESOS_DET


# ── Corpus: las listas que usó la semilla ─────────────────────────────────────────────────────────
def leer_lista(s):
    lineas = [l.strip() for l in (DIR_SEMILLA / 'listas' / f'{s}.txt').read_text().splitlines()]
    # Las listas llevan rutas absolutas de la sesión de la semilla, y la partición por grupos toma imágenes
    # de cualquier carpeta original (una imagen de test puede vivir en train/images). Se conserva desde ahí.
    rel = [re.search(r'(?:train|val|test)/images/[^/]+$', l).group(0) for l in lineas if l]
    return sorted(RAIZ / r for r in rel)


LISTAS = {s: leer_lista(s) for s in ('train', 'val', 'test')}
for a, b in (('train', 'val'), ('train', 'test'), ('val', 'test')):
    assert not set(LISTAS[a]) & set(LISTAS[b]), f'{a} y {b} se solapan'
log('listas del corpus:', {s: len(v) for s, v in LISTAS.items()})


def muestra(lista, clave):
    if not PRUEBA_RAPIDA:
        return lista
    return sorted(random.Random(SEMILLA).sample(lista, min(MUESTRA[clave], len(lista))))


def gt_corpus(rutas):
    with ThreadPoolExecutor(16) as p:
        return dict(zip(rutas, p.map(leer_gt, rutas)))


# ── SH17 y su partición por grupos ────────────────────────────────────────────────────────────────
GRUPOS = {f['imagen']: f for f in csv.DictReader(open(DIR_GRUPOS / 'grupos_sh17.csv'))}
SPLIT_SH17 = {n: f['split'] for n, f in GRUPOS.items()}
SH17_POOL = muestra(sorted(RAIZ_SH17 / 'images' / n for n, s in SPLIT_SH17.items() if s in ('train', 'val')),
                    'sh17_pool')
SH17_TEST = muestra(sorted(RAIZ_SH17 / 'images' / n for n, s in SPLIT_SH17.items() if s == 'test'), 'sh17_test')
assert not {r.name for r in SH17_POOL} & {r.name for r in SH17_TEST}
grupos_cruzados = {GRUPOS[r.name]['grupo'] for r in SH17_POOL} & {GRUPOS[r.name]['grupo'] for r in SH17_TEST}
assert not grupos_cruzados, f'{len(grupos_cruzados)} grupos de SH17 en pool y prueba a la vez'
log('SH17:', {'pool': len(SH17_POOL), 'prueba': len(SH17_TEST)})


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


# ── Recorte: la MISMA función para entrenar y para verificar ──────────────────────────────────────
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


# ── 2 · Minado de candidatos ──────────────────────────────────────────────────────────────────────
DETECTOR = YOLO(str(PESOS_DET))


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


DIR_REC = SALIDA / 'recortes'
if DIR_REC.exists():
    shutil.rmtree(DIR_REC)
FILAS = []          # trazabilidad de cada recorte


def guardar(split, clase, img, caja, meta):
    nombre = f'{len(FILAS):06d}.png'
    d = DIR_REC / split / clase
    d.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(d / nombre), recorte(img, caja))
    FILAS.append({'archivo': f'{split}/{clase}/{nombre}', 'split': split, 'clase': clase, **meta,
                  'x1': round(float(caja[0]), 1), 'y1': round(float(caja[1]), 1),
                  'x2': round(float(caja[2]), 1), 'y2': round(float(caja[3]), 1)})


log('minado · corpus')
for split in ('train', 'val'):
    rutas = muestra(LISTAS[split], split)
    gts = gt_corpus(rutas)
    cand = predecir(rutas)
    for r in rutas:
        p, g = cand[r], gts[r]['cajas']
        gc = g[g[:, 0] == 0, 1:5]
        if len(p) == 0 or len(gc) == 0:
            continue
        iou = iou_matriz(p[:, :4], gc).max(1)
        img = None
        for k in np.flatnonzero(iou >= IOU_POSITIVO):
            img = leer_bgr(r) if img is None else img
            guardar(split, 'casco', img, p[k], {'fuente': 'corpus', 'imagen': r.name, 'tipo': 'minado',
                                                'conf_det': round(float(p[k, 4]), 4)})

log('minado · SH17 (pool)')
cand = predecir(SH17_POOL)
for r in SH17_POOL:
    g = gt_sh17(r)
    if g is None:
        continue
    p, split, img = cand[r], SPLIT_SH17[r.name], None
    meta = {'fuente': 'sh17', 'imagen': r.name}
    for k, clase in enumerate(etiquetar_sh17(p, g)):
        if clase:
            img = leer_bgr(r) if img is None else img
            guardar(split, clase, img, p[k], {**meta, 'tipo': 'minado', 'conf_det': round(float(p[k, 4]), 4)})
    # Recortes de la anotación: casco, y mitad superior de la cabeza descubierta (donde iría el casco)
    for c in g['casco']:
        img = leer_bgr(r) if img is None else img
        guardar(split, 'casco', img, c, {**meta, 'tipo': 'anotacion', 'conf_det': ''})
    for c in g['cabeza'][cabezas_descubiertas(g)]:
        img = leer_bgr(r) if img is None else img
        guardar(split, 'sin_casco', img, np.array([c[0], c[1], c[2], c[1] + 0.5 * (c[3] - c[1])]),
                {**meta, 'tipo': 'anotacion', 'conf_det': ''})

# Submuestreo en train: como mucho RAZON_MAX cascos por cada sin_casco (validación queda natural)
n_neg = sum(f['split'] == 'train' and f['clase'] == 'sin_casco' for f in FILAS)
pos = [i for i, f in enumerate(FILAS) if f['split'] == 'train' and f['clase'] == 'casco']
quitar = set()
if len(pos) > RAZON_MAX * n_neg:
    quitar = set(pos) - set(random.Random(SEMILLA).sample(pos, RAZON_MAX * n_neg))
    for i in quitar:
        (DIR_REC / FILAS[i]['archivo']).unlink()
for i, f in enumerate(FILAS):
    f['usado'] = i not in quitar
with open(SALIDA / 'recortes.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(FILAS[0].keys()))
    w.writeheader(); w.writerows(FILAS)

DATOS = {'por_split_clase_fuente_tipo': {}, 'antes_del_submuestreo': {}}
for f in FILAS:
    k = f"{f['split']}/{f['clase']}/{f['fuente']}/{f['tipo']}"
    DATOS['antes_del_submuestreo'][k] = DATOS['antes_del_submuestreo'].get(k, 0) + 1
    if f['usado']:
        DATOS['por_split_clase_fuente_tipo'][k] = DATOS['por_split_clase_fuente_tipo'].get(k, 0) + 1
for s in ('train', 'val'):
    n = {c: sum(f['usado'] and f['split'] == s and f['clase'] == c for f in FILAS) for c in CLASES_VERIF}
    DATOS[s] = {**n, 'razon_casco_sin_casco': n['casco'] / max(n['sin_casco'], 1)}
    assert n['casco'] and n['sin_casco'], f'Sin recortes de alguna clase en {s}: {n}'
log('recortes:', json.dumps(DATOS, indent=1))

# ── 3 · Entrenar el verificador ───────────────────────────────────────────────────────────────────
log('entrenamiento del verificador')
PROTOCOLO_CLS = dict(data=str(DIR_REC), imgsz=IMGSZ_CLS, epochs=EPOCAS_CLS, batch=LOTE_CLS, seed=SEMILLA,
                     deterministic=True, patience=10, device=DISPOSITIVO, workers=4,
                     project=str(SALIDA / 'runs'), name='verificador', exist_ok=True, plots=True)
VERIF = YOLO('yolo26n-cls.pt')
VERIF.train(**PROTOCOLO_CLS)
PESOS_VERIF = SALIDA / 'runs' / 'verificador' / 'weights' / 'best.pt'
VERIF = YOLO(str(PESOS_VERIF))
assert [VERIF.names[i] for i in range(len(VERIF.names))] == CLASES_VERIF, VERIF.names
shutil.copy(PESOS_VERIF, SALIDA / f'verificador_s{SEMILLA}.pt')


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
    exactitud de la clase mayoritaria («siempre casco»)."""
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


# ── 4 · θ y línea base «umbral alto», ambos en validación ─────────────────────────────────────────
log('umbral θ en validación')
val_f = [f for f in FILAS if f['split'] == 'val' and f['tipo'] == 'minado' and float(f['conf_det']) >= TAU]
pv = p_sin_casco([cv2.imread(str(DIR_REC / f['archivo'])) for f in val_f])
cv_ = np.array([float(f['conf_det']) for f in val_f])
es_sin_v = np.array([f['clase'] == 'sin_casco' for f in val_f])


def elegir_umbral(p, es_sin, perdida_max=PERDIDA_MAX):
    """Menor umbral t (se descarta si p >= t) cuya pérdida de cascos reales es <= perdida_max. Los candidatos
    son los valores observados de p (umbral exacto, sin rejilla) y un valor por encima del máximo (= no
    descartar nada). La MISMA regla para el verificador, la línea base clásica y subir τ."""
    cand = np.unique(np.concatenate([p, [np.nextafter(p.max(), np.inf)]]))
    perd = np.array([(p[~es_sin] >= t).mean() for t in cand])
    return float(cand[np.flatnonzero(perd <= perdida_max)[0]])


def curva(p, es_sin):
    """Pérdida de cascos y descarte de cabezas para cada umbral observado (para las figuras)."""
    cand = np.unique(np.concatenate([p, [np.nextafter(p.max(), np.inf)]]))
    return cand, np.array([(p[~es_sin] >= t).mean() for t in cand]), np.array([(p[es_sin] >= t).mean() for t in cand])


THETA = elegir_umbral(pv, es_sin_v)
REJ_THETA, perd_v, rech_v = curva(pv, es_sin_v)
PERDIDA_THETA = float((pv[~es_sin_v] >= THETA).mean())
# Línea base: subir τ del casco hasta perder en validación lo mismo que pierde el verificador
# (descartar si conf < τ_alto equivale a descartar si −conf >= −τ_alto: misma regla con la puntuación −conf)
_t = elegir_umbral(-cv_, es_sin_v, PERDIDA_THETA + 1e-12)        # descarta conf <= −_t
TAU_ALTO = float(np.nextafter(-_t, np.inf))                      # ⇔ descarta conf < TAU_ALTO (mismo conjunto)
REJ_TAU, perd_t, rech_t = curva(-cv_, es_sin_v)
REJ_TAU = -REJ_TAU
UMBRAL = {'theta': THETA, 'tau_alto': TAU_ALTO,
          'criterio_theta': f'menor θ con pérdida de cascos reales de validación <= {PERDIDA_MAX} '
                            f'(candidatos con conf >= τ = {TAU})',
          'criterio_tau_alto': 'mayor τ del casco cuya pérdida de cascos de validación no supera la del verificador',
          'umbral_exacto': 'umbrales elegidos entre los valores observados en validación, sin rejilla',
          'val_cascos': int((~es_sin_v).sum()), 'val_sin_casco': int(es_sin_v.sum()),
          'verificador_val': metricas_cls(es_sin_v, pv >= THETA),
          'umbral_alto_val': metricas_cls(es_sin_v, cv_ < TAU_ALTO),
          'perdida_por_fuente_val': {fu: float(np.mean([pv[j] >= THETA for j, f in enumerate(val_f)
                                                        if f['fuente'] == fu and not es_sin_v[j]] or [np.nan]))
                                     for fu in ('corpus', 'sh17')}}
log('θ =', THETA, '| τ alto =', TAU_ALTO, json.dumps(UMBRAL['verificador_val']))

# Línea base clásica (lámina de segmentación: «la clase mayoritaria y una técnica clásica»): HOG sobre el
# mismo recorte en gris a 64 px + regresión logística, con los mismos recortes de train y su umbral elegido
# en validación con el MISMO coste (perder <= PERDIDA_MAX de los cascos reales).
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from skimage.feature import hog as _hog


def hog(c):
    g = cv2.resize(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), (64, 64), interpolation=cv2.INTER_AREA)
    return _hog(g, orientations=9, pixels_per_cell=(8, 8), cells_per_block=(2, 2), block_norm='L2-Hys',
                feature_vector=True).astype(np.float32)


log('línea base clásica: HOG + regresión logística')
tr_f = [f for f in FILAS if f['split'] == 'train' and f['usado']]
X_tr = np.stack([hog(cv2.imread(str(DIR_REC / f['archivo']))) for f in tr_f])
CLASICO = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, random_state=SEMILLA))
CLASICO.fit(X_tr, np.array([f['clase'] == 'sin_casco' for f in tr_f]))
del X_tr


def p_clasico(crops):
    return CLASICO.predict_proba(np.stack([hog(c) for c in crops]))[:, 1] if len(crops) else np.zeros(0)


pcl_v = p_clasico([cv2.imread(str(DIR_REC / f['archivo'])) for f in val_f])
THETA_CL = elegir_umbral(pcl_v, es_sin_v)
REJ_CL, perd_cl, rech_cl = curva(pcl_v, es_sin_v)
UMBRAL['theta_clasico'] = THETA_CL
UMBRAL['clasico'] = 'HOG (gris 64 px, celdas 8×8, bloques 2×2, 9 orientaciones, L2-Hys) + estandarización + regresión logística'
UMBRAL['clasico_val'] = metricas_cls(es_sin_v, pcl_v >= THETA_CL)
log('θ clásico =', THETA_CL, json.dumps(UMBRAL['clasico_val']))

# Figura: compromiso pérdida de cascos ↔ cabezas descartadas (validación)
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(perd_v * 100, rech_v * 100, label='verificador (θ)')
ax[0].plot(perd_t * 100, rech_t * 100, label='subir τ del detector')
ax[0].plot(perd_cl * 100, rech_cl * 100, label='HOG + reg. logística')
ax[0].scatter([PERDIDA_THETA * 100], [UMBRAL['verificador_val']['por_clase']['sin_casco']['R'] * 100], c='k', zorder=3)
ax[0].axvline(PERDIDA_MAX * 100, ls='--', c='grey')
ax[0].set_xlim(0, 10); ax[0].set_xlabel('cascos reales descartados (%)')
ax[0].set_ylabel('cabezas sin casco descartadas (%)'); ax[0].legend(); ax[0].set_title('Validación: compromiso')
ax[1].plot(REJ_THETA, perd_v * 100, label='cascos descartados')
ax[1].plot(REJ_THETA, rech_v * 100, label='cabezas descartadas')
ax[1].axvline(THETA, ls='--', c='k'); ax[1].set_xlabel('θ sobre p(sin_casco)'); ax[1].set_ylabel('%')
ax[1].legend(); ax[1].set_title(f'θ = {THETA}')
fig.tight_layout(); fig.savefig(FIG / f'umbral_verificador_s{SEMILLA}.png', dpi=150); plt.close(fig)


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


# ── 5 · E1: prueba por grupos del corpus, con las predicciones del paper ──────────────────────────
log('E1 · prueba por grupos')
claves = muestra(LISTAS['test'], 'test')
GT_T = gt_corpus(claves)
tmp = SALIDA / '_pred_test.json'
with gzip.open(DIR_SEMILLA / 'runs' / 'yolo26n_test' / 'predictions.json.gz') as fh:
    tmp.write_bytes(fh.read())
PRED = leer_predicciones(tmp, LISTAS['test'])          # el JSON trae toda la prueba; luego se filtra
tmp.unlink()
PRED = {k: v for k, v in PRED.items() if k in GT_T}
P_COND = {c: {} for c in CONDICIONES}
for k, p in PRED.items():
    img = leer_bgr(k) if ((p[:, 5] == 0) & (p[:, 4] >= CONF_MIN)).any() else None
    for c in CONDICIONES:
        P_COND[c][k] = aplicar(p, img, c)


def operacion(preds, gts, tau):
    t = tabla_emparejamientos(preds, gts)
    TP, FP, FN = conteos_tau(t, np.array([tau]))
    return resumen_operacion(TP[0], FP[0], FN[0], [tau, tau])


def ap_coco(preds, gts):
    r = preparar_coco(preds, gts)              # maxDets = 100, como map_por_tamano de la semilla
    if r is None:
        return None
    s = resumir_coco(*r)
    return {c: s[c] for c in ('global', 'casco', 'chaleco')}       # all/small/medium/large × AP50, AP50-95


FUENTE = {k: k.name.split('__')[0] for k in claves}
completa = [k for k in claves if FUENTE[k] != 'roboflow']        # CPPE y CHV anotan casco y chaleco siempre
E1 = {'tau': TAU, 'imagenes': len(claves), 'imagenes_anotacion_completa': len(completa)}
for c in CONDICIONES:
    P = P_COND[c]
    E1[c] = {'tau_F2': operacion(P, GT_T, TAU), 'tau_0_25': operacion(P, GT_T, 0.25),
             'ap': ap_coco(P, GT_T) if c != 'umbral_alto' else None,
             'conteo_tau_F2': resumen_conteo(*conteos_por_foto(P, GT_T, [TAU, TAU])),
             'conteo_tau_0_25': resumen_conteo(*conteos_por_foto(P, GT_T, [0.25, 0.25])),
             'anotacion_completa': {'tau_F2': operacion({k: P[k] for k in completa if k in P},
                                                         {k: GT_T[k] for k in completa}, TAU),
                                    'conteo_tau_F2': resumen_conteo(*conteos_por_foto(
                                        {k: P[k] for k in completa if k in P}, {k: GT_T[k] for k in completa},
                                        [TAU, TAU]))}}
if not PRUEBA_RAPIDA:
    # La condición sin verificador debe reproducir EXACTAMENTE la cifra de la semilla (paper).
    ref = REF26['test_tau_global']['por_clase']
    for cl in ('casco', 'chaleco'):
        for m in ('TP', 'FP', 'FN'):
            assert E1['sin_verificador']['tau_F2']['por_clase'][cl][m] == ref[cl][m], (cl, m)
        for clave, refc in (('conteo_tau_F2', 'tau_global'), ('conteo_tau_0_25', 'tau_0_25')):
            a, b = E1['sin_verificador'][clave][cl], REF26['conteo_test'][refc][cl]
            assert a['objetos_predichos'] == b['objetos_predichos'] and abs(a['MAE'] - b['MAE']) < 1e-5, (clave, cl)
        for tam in ('all', 'small', 'medium', 'large'):
            a = E1['sin_verificador']['ap'][cl][tam]['AP50-95']; b = REF26['map_por_tamano'][cl][tam]['AP50-95']
            assert abs(a - b) < 1e-5, ('AP', cl, tam, a, b)
    E1['reproduce_paper'] = 'TP/FP/FN a τ F2, conteo (τ F2 y 0,25) y AP50-95 por tamaño idénticos a la semilla'
log('E1', json.dumps({c: E1[c]['tau_F2']['por_clase']['casco'] for c in CONDICIONES}, default=float))

# ── 6 · E2: prueba de SH17 (grupos no vistos) ─────────────────────────────────────────────────────
log('E2 · prueba de SH17')
cand = predecir(SH17_TEST)
E2_filas, CAND_TEST = [], []        # CAND_TEST: candidatos etiquetados, para la matriz y los peores casos
for r in SH17_TEST:
    g = gt_sh17(r)
    if g is None:
        continue
    p = cand[r]
    img = leer_bgr(r) if len(p) else None
    ps = puntuar(p[:, :4], img) if len(p) else np.zeros(0)
    for k, et in enumerate(etiquetar_sh17(p, g)):
        if et and p[k, 4] >= TAU:
            CAND_TEST.append({'clase': et, 'p': float(ps[k]), 'conf': float(p[k, 4]), 'recorte': recorte(img, p[k])})
    esc = IMGSZ_DET / max(g['W'], g['H'])
    cab = g['cabeza'][cabezas_descubiertas(g)]
    conservar = {'sin_verificador': np.ones(len(p), bool), 'con_verificador': ps < THETA,
                 'umbral_alto': p[:, 4] >= TAU_ALTO if len(p) else np.zeros(0, bool)}
    for cond in CONDICIONES:
        q0 = p[conservar[cond]]
        for tau in (TAU, 0.25):
            q = q0[q0[:, 4] >= tau]
            sobre = centro_dentro(q, cab).any(0) if len(q) and len(cab) else np.zeros(len(cab), bool)
            for j, c in enumerate(cab):
                E2_filas.append({'imagen': r.name, 'cond': cond, 'tau': tau, 'tipo': 'cabeza_descubierta',
                                 'alto640': (c[3] - c[1]) * esc, 'evento': bool(sobre[j])})
            iou = iou_matriz(g['casco'], q[:, :4]).max(1) if len(g['casco']) and len(q) else np.zeros(len(g['casco']))
            for j, c in enumerate(g['casco']):
                E2_filas.append({'imagen': r.name, 'cond': cond, 'tau': tau, 'tipo': 'casco',
                                 'alto640': (c[3] - c[1]) * esc, 'evento': bool(iou[j] >= IOU_POS_SH17)})
with open(SALIDA / f'e2_filas_s{SEMILLA}.csv', 'w', newline='') as fh:     # para el bootstrap por imagen
    w = csv.DictWriter(fh, fieldnames=['imagen', 'cond', 'tau', 'tipo', 'alto640', 'evento'])
    w.writeheader(); w.writerows(E2_filas)


def resumen_e2(filas):
    out = {}
    for cond in CONDICIONES:
        for tau in (TAU, 0.25):
            d = {}
            for tipo, nombre in (('cabeza_descubierta', 'cabezas_tomadas_por_casco'), ('casco', 'exhaustividad_casco')):
                f = [x for x in filas if x['cond'] == cond and x['tau'] == tau and x['tipo'] == tipo]
                d[nombre] = {'n': len(f), 'tasa': float(np.mean([x['evento'] for x in f])) if f else None,
                             'por_tamano_640': {t: {'n': len(s), 'tasa': float(np.mean([x['evento'] for x in s])) if s else None}
                                                for t, lo, hi in TAMANOS_640
                                                for s in [[x for x in f if lo <= x['alto640'] < hi]]}}
            out[f'{cond}/tau_{"F2" if tau == TAU else "0_25"}'] = d
    return out


es_sin_t = np.array([c['clase'] == 'sin_casco' for c in CAND_TEST])
pcl_t = p_clasico([c['recorte'] for c in CAND_TEST])
p_t = np.array([c['p'] for c in CAND_TEST]); conf_t = np.array([c['conf'] for c in CAND_TEST])
E2 = {'imagenes': len(SH17_TEST), 'criterio_cabeza_tomada': 'centro de un casco predicho dentro de la cabeza',
      'criterio_casco_detectado': f'IoU >= {IOU_POS_SH17}', **resumen_e2(E2_filas),
      'clasificacion_candidatos_tau_F2': {'verificador': metricas_cls(es_sin_t, p_t >= THETA),
                                          'umbral_alto': metricas_cls(es_sin_t, conf_t < TAU_ALTO),
                                          'clasico': metricas_cls(es_sin_t, pcl_t >= THETA_CL)}}
log('E2', json.dumps({k: {n: v[n]['tasa'] for n in v} for k, v in E2.items() if '/' in k}))
log('E2 matriz verificador', E2['clasificacion_candidatos_tau_F2']['verificador']['matriz'])


# Peores casos: cascos reales descartados (p más alto) y cabezas aceptadas como casco (p más bajo)
def mosaico(items, titulo, archivo):
    if not items:
        return
    n = len(items); cols = 8; filas_ = (n + cols - 1) // cols
    fig, axs = plt.subplots(filas_, cols, figsize=(cols * 1.6, filas_ * 1.85))
    for a in np.atleast_1d(axs).ravel():
        a.axis('off')
    for a, it in zip(np.atleast_1d(axs).ravel(), items):
        a.imshow(cv2.cvtColor(it['recorte'], cv2.COLOR_BGR2RGB))
        a.set_title(f"p={it['p']:.3f}\nconf={it['conf']:.2f}", fontsize=7)
    fig.suptitle(titulo, fontsize=10); fig.tight_layout(); fig.savefig(FIG / archivo, dpi=130); plt.close(fig)


fr = sorted([c for c in CAND_TEST if c['clase'] == 'casco' and c['p'] >= THETA], key=lambda c: -c['p'])[:N_PEORES]
fa = sorted([c for c in CAND_TEST if c['clase'] == 'sin_casco' and c['p'] < THETA], key=lambda c: c['p'])[:N_PEORES]
mosaico(fr, f'Prueba SH17 · cascos reales descartados (θ = {THETA})', f'peores_falsos_rechazos_s{SEMILLA}.png')
mosaico(fa, f'Prueba SH17 · cabezas sin casco aceptadas como casco (θ = {THETA})', f'peores_falsos_aceptados_s{SEMILLA}.png')

# ── 7 · E3: conjunto de desafío (si está montado) ─────────────────────────────────────────────────
# desafio.csv: archivo, escenario (casco|calvo|cabello|gorra|sombrero), chaleco (si|no), encuadre (cerca|lejos)
# etiquetas YOLO en labels/<archivo>.txt con clases 0 casco, 1 chaleco, 2 cabeza_descubierta.
E3 = None
if RAIZ_DESAFIO is not None:
    log('E3 · desafío')
    filas = list(csv.DictReader(open(RAIZ_DESAFIO / 'desafio.csv')))
    E3_filas = []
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
            if f['chaleco'] == 'no':     # falsa alarma de chaleco en fotos sin chaleco
                E3_filas.append({**f, 'cond': cond, 'tipo': 'foto_sin_chaleco_con_chaleco_predicho',
                                 'evento': bool(len(qv))})
    with open(SALIDA / f'e3_filas_s{SEMILLA}.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(E3_filas[0].keys()))
        w.writeheader(); w.writerows(E3_filas)
    E3 = {}
    for x in E3_filas:
        for enc in (x['encuadre'], 'todos'):
            k = f"{x['cond']}/{x['tipo']}/{x['escenario']}/chaleco_{x['chaleco']}/{enc}"
            E3.setdefault(k, []).append(x['evento'])
    E3 = {k: {'n': len(v), 'tasa': float(np.mean(v))} for k, v in E3.items()}


# ── 8 · Guardar ───────────────────────────────────────────────────────────────────────────────────
def a_json(x):
    if isinstance(x, dict):
        return {str(k): a_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [a_json(v) for v in x]
    if isinstance(x, np.ndarray):
        return a_json(x.tolist())
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else round(float(x), 6)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


RES = {
    'esquema': 'epp-verificador/2', 'semilla': SEMILLA, 'prueba_rapida': PRUEBA_RAPIDA,
    'fecha_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
    'entorno': {'python': platform.python_version(), 'ultralytics': ultralytics.__version__,
                'torch': torch.__version__, 'dispositivo': str(DISPOSITIVO),
                'gpu': torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                'sha1_notebook_05': SHA1_NOTEBOOK_05},
    'detector': {'pesos': PESOS_DET.name, 'tau_F2': TAU, 'conf_min_candidatos': CONF_MIN, 'iou_nms': IOU_NMS},
    'protocolo_verificador': {**{k: v for k, v in PROTOCOLO_CLS.items() if k not in ('data', 'project')},
                              'modelo_base': 'yolo26n-cls.pt (ImageNet)', 'contexto': CONTEXTO,
                              'iou_positivo_corpus': IOU_POSITIVO, 'iou_positivo_sh17': IOU_POS_SH17,
                              'ioa_casco_en_cabeza': IOA_CASCO_EN_CABEZA, 'razon_max_train': RAZON_MAX,
                              'perdida_max_val': PERDIDA_MAX},
    'datos': DATOS, 'umbral': UMBRAL, 'E1_prueba_grupos': E1, 'E2_sh17': E2, 'E3_desafio': E3,
    'minutos': (time.time() - T0) / 60,
}
(SALIDA / f'resultados_verificador_s{SEMILLA}.json').write_text(
    json.dumps(a_json(RES), indent=1, ensure_ascii=False,
               default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)))
np.savez_compressed(SALIDA / f'curvas_val_s{SEMILLA}.npz', theta=REJ_THETA, perdida_theta=perd_v, rechazo_theta=rech_v,
                    tau=REJ_TAU, perdida_tau=perd_t, rechazo_tau=rech_t,
                    theta_clasico=REJ_CL, perdida_clasico=perd_cl, rechazo_clasico=rech_cl)
shutil.rmtree(DIR_REC, ignore_errors=True)          # los recortes se regeneran; el CSV los describe
log('listo:', SALIDA / f'resultados_verificador_s{SEMILLA}.json')
