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
