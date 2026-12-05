#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Agrega las salidas de las 4 semillas de 05_entrenamiento_semillas.ipynb.

Uso (dentro del venv, que ya trae numpy, pandas, matplotlib y pycocotools):

    python 06_agregar_semillas.py                                  # lee resultados_semillas/, escribe resultados_semillas/agregado/
    python 06_agregar_semillas.py --entrada RUTA --salida RUTA --bootstrap 1000 --procesos 2

Entrada: un directorio con una carpeta por semilla (p. ej. resultados_semillas/semilla_42/), tal como las deja
`kaggle kernels output`: dentro, `resultados_semilla_<S>.json`, `metricas_semilla_<S>.csv` y
`runs/<modelo>_test/predictions.json.gz`. Las etiquetas (GT) del test se leen del dataset (--dataset), con las
imágenes que lista `listas/test.txt` de cada semilla.

Salida (en agregado/): INFORME_AGREGADO.md, comprobaciones.csv, metricas_por_semilla.csv, tabla_por_modelo.csv/.md,
orden_por_semilla.csv, diferencias_pareadas.csv, bootstrap_pareado.csv, bootstrap_replicas.npz y figuras/*.png.

Bootstrap pareado: ver la docstring de `bootstrap_pareado` y la sección «Método» del informe.
"""
import argparse
import contextlib
import datetime
import gzip
import hashlib
import io
import json
import multiprocessing as mp
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
MODELOS = ['yolov8n', 'yolo11n', 'yolo26n']
NOMBRE = {'yolov8n': 'YOLOv8n', 'yolo11n': 'YOLO11n', 'yolo26n': 'YOLO26n'}
CLASES = ['casco', 'chaleco']
FUENTES = ('roboflow', 'construction-ppe', 'chv')
TAMANOS = ('small', 'medium', 'large')
SEMILLAS_ESPERADAS = [42, 7, 123, 2026]
# (a, b): diferencia a - b
PARES = [('yolo26n', 'yolo11n'), ('yolo26n', 'yolov8n'), ('yolo11n', 'yolov8n')]
COLOR = {'yolov8n': '#8a8f98', 'yolo11n': '#4a7ba7', 'yolo26n': '#1f4e5f'}
MARCAS = ['o', 's', '^', 'D', 'v', 'P']
ESQUEMA = 'epp-semillas/2'

REC_THR = np.linspace(0.0, 1.0, 101)          # igual que COCOeval.params.recThrs
EPS = np.spacing(1)
N_IOU = 10

# Métricas en las que MENOS es mejor (para redactar la lectura)
MENOR_MEJOR = ('MAE_conteo', 'sesgo_conteo')


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  Utilidades de formato
# ═══════════════════════════════════════════════════════════════════════════════════════════════
def num(x, d=3):
    """Número con coma decimal, o «—» si no hay dato."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return '—'
    return f'{x:.{d}f}'.replace('.', ',')


def pm(media, sd, d=3):
    return '—' if media is None or not np.isfinite(media) else f'{num(media, d)} ± {num(sd, d)}'


def tabla_md(filas, columnas):
    """Tabla Markdown simple. filas: lista de listas de str."""
    out = ['| ' + ' | '.join(columnas) + ' |', '|' + '|'.join(['---'] * len(columnas)) + '|']
    out += ['| ' + ' | '.join(str(c) for c in f) + ' |' for f in filas]
    return '\n'.join(out)


def estadisticos(valores):
    v = np.array([x for x in valores if x is not None and np.isfinite(x)], dtype=float)
    if v.size == 0:
        return dict(n=0, media=np.nan, sd=np.nan, min=np.nan, max=np.nan)
    return dict(n=int(v.size), media=float(v.mean()), sd=float(v.std(ddof=1)) if v.size > 1 else np.nan,
                min=float(v.min()), max=float(v.max()))


def a_float(x):
    return np.nan if x is None else float(x)


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  1 · Lectura de las semillas
# ═══════════════════════════════════════════════════════════════════════════════════════════════
def descubrir(entrada):
    """{semilla: {'dir', 'json', 'datos', 'csv'}} para cada carpeta con un resultados_semilla_<S>.json."""
    entrada = Path(entrada)
    candidatos = [d for d in sorted(entrada.iterdir()) if d.is_dir()] if entrada.is_dir() else []
    if entrada.is_dir() and list(entrada.glob('resultados_semilla_*.json')):
        candidatos = [entrada] + candidatos
    avisos, semillas = [], {}
    for d in candidatos:
        if d.name == 'agregado':
            continue
        js = sorted(d.glob('resultados_semilla_*.json')) or sorted(d.rglob('resultados_semilla_*.json')) \
            or sorted(d.glob('*/resultados_semilla_*.json'))
        if not js:
            continue
        if len(js) > 1:
            avisos.append(f'{d.name}: hay {len(js)} JSON de resultados; se usa {js[0].name}')
        datos = json.loads(js[0].read_text(encoding='utf-8'))
        s = datos.get('semilla')
        if s in semillas:
            avisos.append(f'semilla {s} repetida: {semillas[s]["dir"].name} y {d.name} (se conserva la primera)')
            semillas[s].setdefault('duplicada_en', []).append(str(d))
            continue
        csvs = sorted(js[0].parent.glob('metricas_semilla_*.csv'))
        semillas[s] = {'dir': js[0].parent, 'json': js[0], 'datos': datos,
                       'csv': pd.read_csv(csvs[0]) if csvs else None}
    return semillas, avisos


def aplanar(R):
    """Métricas planas de un modelo (JSON de la semilla). Mismos nombres que metricas_semilla_<S>.csv."""
    f = {}
    t = R['test']
    f['mAP50'], f['mAP50-95'] = a_float(t['mAP50']), a_float(t['mAP50-95'])
    for c in CLASES:
        pc = t['por_clase'].get(c, {})
        f[f'AP50_{c}'], f[f'AP50-95_{c}'] = a_float(pc.get('AP50')), a_float(pc.get('AP50-95'))
    for clave, suf in (('tau_0_25', '0_25'), ('tau_global', 'tau'), ('tau_por_clase', 'tau_clase')):
        o = R[f'test_{clave}']
        f[f'macroF1_{suf}'] = a_float(o['macro']['F1'])
        for c in CLASES:
            for k in ('P', 'R', 'F1'):
                f[f'{k}_{c}_{suf}'] = a_float(o['por_clase'][c][k])
    f['macroF2_tau'] = a_float(R['test_tau_global']['macro']['F2'])
    f['tau_f2'], f['tau_f1'] = a_float(R['umbral']['tau_f2']), a_float(R['umbral']['tau_f1'])
    for c in CLASES:
        f[f'tau_{c}'] = a_float(R['umbral']['tau_f2_por_clase'][c])
    for clave, suf in (('tau_global', ''), ('tau_0_25', '_0_25'), ('tau_por_clase', '_tau_clase'),
                       ('tau_min_mae_val', '_tau_min_mae')):
        for c in CLASES:
            f[f'MAE_conteo_{c}{suf}'] = a_float(R['conteo_test'][clave][c]['MAE'])
    for c in CLASES:
        f[f'sesgo_conteo_{c}'] = a_float(R['conteo_test']['tau_global'][c]['sesgo'])
        lb = R['conteo_test'].get('linea_base_mediana_train', {}).get(c, {})
        f[f'MAE_conteo_{c}_linea_base'] = a_float(lb.get('MAE'))
    mt = R.get('map_por_tamano') or {}
    for grupo in CLASES:
        for a in TAMANOS:
            v = mt.get(grupo, {}).get(a, {})
            f[f'AP50-95_{grupo}_{a}'], f[f'AP50_{grupo}_{a}'] = a_float(v.get('AP50-95')), a_float(v.get('AP50'))
    for fu in FUENTES:
        v = R.get('por_fuente', {}).get(fu)
        for c in CLASES:
            pc = v['por_clase'][c] if v else {}
            f[f'AP50_{c}_{fu}'], f[f'AP50-95_{c}_{fu}'] = a_float(pc.get('AP50')), a_float(pc.get('AP50-95'))
            f[f'F1_{c}_tau_{fu}'] = a_float(pc.get('F1'))
        g = v['global'] if v else {}
        f[f'AP50-95_global_{fu}'], f[f'macroF1_tau_{fu}'] = a_float(g.get('AP50-95')), a_float(g.get('macroF1_tau'))
    return f


def tabla_por_semilla(semillas):
    filas = []
    for s, S in semillas.items():
        for m in MODELOS:
            R = S['datos'].get('modelos', {}).get(m, {})
            if 'test' not in R or 'umbral' not in R:
                continue
            try:
                fila = {'semilla': s, 'modelo': m, **aplanar(R)}
            except (KeyError, TypeError) as e:
                S.setdefault('errores_lectura', []).append(f'{m}: {e!r}')
                continue
            fila['epocas_entrenadas'] = R.get('epocas_entrenadas')
            fila['mejor_epoca'] = R.get('mejor_epoca_mAP50-95_val')
            fila['origen_pesos'] = R.get('origen_pesos')
            filas.append(fila)
    return pd.DataFrame(filas)


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  2 · Comprobaciones de validez
# ═══════════════════════════════════════════════════════════════════════════════════════════════
class Comprobaciones:
    def __init__(self):
        self.filas = []

    def anadir(self, nombre, ok, detalle, severidad='ERROR'):
        """severidad ERROR: invalida el agregado. AVISO: se informa pero no lo invalida."""
        self.filas.append({'comprobacion': nombre, 'resultado': 'OK' if ok else ('FALLA' if severidad == 'ERROR' else 'AVISO'),
                           'severidad': severidad, 'detalle': detalle})

    @property
    def fallos(self):
        return [f for f in self.filas if f['resultado'] == 'FALLA']

    @property
    def avisos(self):
        return [f for f in self.filas if f['resultado'] == 'AVISO']

    def df(self):
        return pd.DataFrame(self.filas)


def _por_semilla(semillas, getter):
    out = {}
    for s, S in semillas.items():
        try:
            out[s] = getter(S['datos'])
        except (KeyError, TypeError):
            out[s] = None
    return out


def _iguales(d):
    """(todos iguales, resumen) de {semilla: valor}."""
    vistos = {}
    for s, v in d.items():
        vistos.setdefault(json.dumps(v, sort_keys=True, default=str), []).append(s)
    if len(vistos) <= 1:
        return True, None
    return False, ' | '.join(f'semillas {ss}: {k[:90]}' for k, ss in vistos.items())


def comprobar_validez(semillas, df, esperadas, avisos_lectura):
    C = Comprobaciones()
    presentes = sorted(semillas)
    faltan = [s for s in esperadas if s not in semillas]
    sobran = [s for s in presentes if s not in esperadas]
    C.anadir('Semillas esperadas presentes', not faltan,
             f'esperadas {esperadas}; presentes {presentes}' + (f'; FALTAN {faltan}' if faltan else '')
             + (f'; no esperadas {sobran}' if sobran else ''))
    C.anadir('Una carpeta por semilla (sin repetidas)', not any('duplicada_en' in S for S in semillas.values()),
             '; '.join(avisos_lectura) or 'sin repetidas')
    C.anadir('Esquema del JSON', all(S['datos'].get('esquema') == ESQUEMA for S in semillas.values()),
             f'esquema esperado {ESQUEMA}; encontrado {_por_semilla(semillas, lambda d: d.get("esquema"))}')
    pr = _por_semilla(semillas, lambda d: d['prueba_rapida'])
    C.anadir('prueba_rapida == False', all(v is False for v in pr.values()), f'prueba_rapida por semilla: {pr}')
    er = _por_semilla(semillas, lambda d: len(d['errores']))
    C.anadir('Sin errores registrados (`errores` vacío)', all(v == 0 for v in er.values()), f'nº de errores por semilla: {er}')
    ev = {s: [m for m in MODELOS if not df.empty and ((df.semilla == s) & (df.modelo == m)).any()] for s in semillas}
    C.anadir('Los 3 modelos evaluados en cada semilla', all(len(v) == 3 for v in ev.values()),
             'modelos evaluados: ' + '; '.join(f'{s}: {len(v)}/3' for s, v in ev.items()))
    for clave, nombre in (('train', 'train'), ('val', 'val'), ('test', 'test')):
        ok, det = _iguales(_por_semilla(semillas, lambda d, c=clave: d['datos']['sha1_listas'][c]))
        h = _por_semilla(semillas, lambda d, c=clave: d['datos']['sha1_listas'][c])
        C.anadir(f'Mismo sha1 de la lista {nombre}.txt', ok, det or f'{next(iter(h.values()))} en todas')
    ok, det = _iguales(_por_semilla(semillas, lambda d: d['entorno']['ultralytics']))
    C.anadir('Misma versión de ultralytics', ok, det or f'{next(iter(semillas.values()))["datos"]["entorno"]["ultralytics"]} en todas')
    ok, det = _iguales(_por_semilla(semillas, lambda d: d['entorno']['gpu']))
    C.anadir('Misma GPU', ok, det or f'{next(iter(semillas.values()))["datos"]["entorno"]["gpu"]} en todas')
    gpus = set(_por_semilla(semillas, lambda d: d['entorno']['gpu']).values())
    C.anadir('La GPU es una Tesla T4 (como 03)', all(g and 'T4' in g for g in gpus), f'GPU: {sorted(map(str, gpus))}', 'AVISO')
    for k in ('torch', 'cuda', 'pycocotools', 'python'):
        ok, det = _iguales(_por_semilla(semillas, lambda d, k=k: d['entorno'][k]))
        C.anadir(f'Misma versión de {k}', ok, det or 'igual en todas', 'AVISO')
    ok, det = _iguales(_por_semilla(semillas, lambda d: {k: v for k, v in d['protocolo'].items() if k != 'seed'}))
    C.anadir('Mismo protocolo de entrenamiento (salvo la semilla)', ok,
             det or json.dumps({k: v for k, v in next(iter(semillas.values()))['datos']['protocolo'].items() if k != 'seed'},
                               ensure_ascii=False))
    mal = [s for s, S in semillas.items() if S['datos'].get('protocolo', {}).get('seed') != s]
    C.anadir('protocolo.seed coincide con la semilla del archivo', not mal, f'discrepan: {mal}' if mal else 'coincide en todas')
    ok, det = _iguales(_por_semilla(semillas, lambda d: d['evaluacion']))
    C.anadir('Misma configuración de evaluación', ok, det or 'igual en todas')
    # Optimizador: registrado en todos los modelos y el mismo entre semillas
    sin_opt, dist = [], []
    for m in MODELOS:
        tipos = {}
        for s, S in semillas.items():
            o = S['datos'].get('modelos', {}).get(m, {}).get('optimizador') or {}
            t = o.get('tipo') or o.get('train_args_optimizer')
            if not t or o.get('lr_inicial') is None and o.get('train_args_lr0') is None:
                sin_opt.append(f'{m}/{s}')
            tipos[s] = (o.get('tipo'), o.get('train_args_optimizer'), o.get('lr_inicial', o.get('train_args_lr0')))
        if len({json.dumps(v) for v in tipos.values()}) > 1:
            dist.append(f'{m}: {tipos}')
    C.anadir('Optimizador registrado en cada modelo y semilla', not sin_opt, f'faltan: {sin_opt}' if sin_opt else 'registrado')
    resumen_opt = {m: next((semillas[s]['datos']['modelos'].get(m, {}).get('optimizador', {}).get('train_args_optimizer') or
                            semillas[s]['datos']['modelos'].get(m, {}).get('optimizador', {}).get('tipo')
                            for s in semillas if m in semillas[s]['datos'].get('modelos', {})), None) for m in MODELOS}
    C.anadir('Mismo optimizador y lr0 por modelo entre semillas', not dist, '; '.join(dist) if dist else f'{resumen_opt}')
    # Coherencia CSV <-> JSON
    difs = []
    for s, S in semillas.items():
        if S['csv'] is None:
            difs.append(f'{s}: sin CSV')
            continue
        for _, fila in S['csv'].iterrows():
            r = df[(df.semilla == s) & (df.modelo == fila['modelo'])]
            if r.empty:
                difs.append(f'{s}/{fila["modelo"]}: en el CSV pero no en el JSON')
                continue
            for col in S['csv'].columns:
                if col in r.columns and col not in ('semilla', 'modelo', 'epocas_entrenadas', 'origen_pesos'):
                    a, b = pd.to_numeric(fila[col], errors='coerce'), r.iloc[0][col]
                    if np.isfinite(a) and np.isfinite(b) and abs(a - b) > 1e-5 + 1e-5 * abs(b):
                        difs.append(f'{s}/{fila["modelo"]}/{col}: CSV {a:.6g} vs JSON {b:.6g}')
    C.anadir('metricas_semilla_<S>.csv coincide con el JSON', not difs, '; '.join(difs[:6]) if difs else 'coincide', 'AVISO')
    # Comprobaciones internas de cada semilla (el notebook las guarda)
    malc = []
    for s, S in semillas.items():
        for m in MODELOS:
            c = S['datos'].get('modelos', {}).get(m, {}).get('comprobaciones')
            if not c:
                continue
            for cl in CLASES:
                a, b = c['AP50_test_propio'].get(cl), c['AP50_test_ultralytics'].get(cl)
                if a is not None and b is not None and abs(a - b) > 2e-3:
                    malc.append(f'{s}/{m}/{cl}: propio {a:.4f} vs Ultralytics {b:.4f}')
            if c['instancias_test_propias'] != c['instancias_test_ultralytics']:
                malc.append(f'{s}/{m}: instancias propias {c["instancias_test_propias"]} vs Ultralytics {c["instancias_test_ultralytics"]}')
    C.anadir('AP50 propio ≈ AP50 de Ultralytics y mismas instancias (comprobaciones del notebook)', not malc,
             '; '.join(malc[:6]) if malc else 'coinciden', 'AVISO')
    # Información de los pesos
    reuso = [f'{s}/{m}' for s, S in semillas.items() for m in MODELOS
             if S['datos'].get('modelos', {}).get(m, {}).get('origen_pesos') not in (None, 'entrenado_en_esta_sesion')]
    C.anadir('Pesos entrenados en la propia sesión', not reuso,
             'reutilizados de otra sesión (válido si el notebook los verificó): ' + ', '.join(reuso) if reuso else 'todos entrenados en la sesión',
             'AVISO')
    return C


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  3 · Tablas por modelo, orden por semilla y diferencias pareadas
# ═══════════════════════════════════════════════════════════════════════════════════════════════
META = ('semilla', 'modelo', 'epocas_entrenadas', 'mejor_epoca', 'origen_pesos')


def metricas_de(df):
    return [c for c in df.columns if c not in META]


def tabla_largo(df):
    filas = []
    for m in MODELOS:
        sub = df[df.modelo == m]
        for k in metricas_de(df):
            filas.append({'modelo': m, 'metrica': k, **estadisticos(sub[k].tolist())})
    return pd.DataFrame(filas)


SECCIONES = [
    ('A · Detección en test (Ultralytics, conf 0,001)', [
        ('mAP50', 'mAP50', 3), ('mAP50-95', 'mAP50-95', 3),
        ('AP50_casco', 'AP50 casco', 3), ('AP50-95_casco', 'AP50-95 casco', 3),
        ('AP50_chaleco', 'AP50 chaleco', 3), ('AP50-95_chaleco', 'AP50-95 chaleco', 3)]),
    ('B · Macro-F1 antes y después del umbral', [
        ('macroF1_0_25', 'macro-F1 con τ = 0,25', 3), ('macroF1_tau', 'macro-F1 con τ F2 global', 3),
        ('macroF1_tau_clase', 'macro-F1 con τ por clase', 3), ('tau_f2', 'τ F2 global (elegido en val)', 3),
        ('tau_casco', 'τ casco (val)', 3), ('tau_chaleco', 'τ chaleco (val)', 3)]),
    ('C · Recall del chaleco (y precisión) según el umbral', [
        ('R_chaleco_0_25', 'R chaleco, τ = 0,25', 3), ('R_chaleco_tau', 'R chaleco, τ F2 global', 3),
        ('R_chaleco_tau_clase', 'R chaleco, τ por clase', 3), ('P_chaleco_0_25', 'P chaleco, τ = 0,25', 3),
        ('P_chaleco_tau', 'P chaleco, τ F2 global', 3), ('P_chaleco_tau_clase', 'P chaleco, τ por clase', 3),
        ('F1_chaleco_0_25', 'F1 chaleco, τ = 0,25', 3), ('F1_chaleco_tau', 'F1 chaleco, τ F2 global', 3),
        ('F1_chaleco_tau_clase', 'F1 chaleco, τ por clase', 3)]),
    ('D · Error de conteo por foto (MAE, objetos)', [
        ('MAE_conteo_casco', 'MAE casco, τ F2 global', 3), ('MAE_conteo_chaleco', 'MAE chaleco, τ F2 global', 3),
        ('MAE_conteo_casco_0_25', 'MAE casco, τ = 0,25', 3), ('MAE_conteo_chaleco_0_25', 'MAE chaleco, τ = 0,25', 3),
        ('MAE_conteo_casco_tau_clase', 'MAE casco, τ por clase', 3), ('MAE_conteo_chaleco_tau_clase', 'MAE chaleco, τ por clase', 3),
        ('MAE_conteo_casco_tau_min_mae', 'MAE casco, τ mín. MAE (val)', 3), ('MAE_conteo_chaleco_tau_min_mae', 'MAE chaleco, τ mín. MAE (val)', 3),
        ('sesgo_conteo_casco', 'sesgo casco, τ F2 global', 3), ('sesgo_conteo_chaleco', 'sesgo chaleco, τ F2 global', 3),
        ('MAE_conteo_casco_linea_base', 'MAE casco, línea base (mediana de train)', 3),
        ('MAE_conteo_chaleco_linea_base', 'MAE chaleco, línea base (mediana de train)', 3)]),
    ('E · AP por tamaño de objeto (pycocotools)', [
        (f'{k}_{c}_{a}', f'{k} {c} {a}', 3) for c in CLASES for a in TAMANOS for k in ('AP50-95', 'AP50')]),
    ('F · Por fuente del test', (
        [(f'{k}_{c}_{fu}' if k != 'F1' else f'F1_{c}_tau_{fu}', f'{k} {c} · {fu}' + (' (τ F2)' if k == 'F1' else ''), 3)
         for fu in FUENTES for c in CLASES for k in ('AP50', 'AP50-95', 'F1')]
        + [(f'AP50-95_global_{fu}', f'AP50-95 global · {fu}', 3) for fu in FUENTES]
        + [(f'macroF1_tau_{fu}', f'macro-F1 (τ F2) · {fu}', 3) for fu in FUENTES])),
]


def tabla_md_por_modelo(largo, n_semillas):
    """Markdown: una sección por grupo, una columna por modelo, «media ± sd [mín–máx]»."""
    idx = {(r.modelo, r.metrica): r for r in largo.itertuples()}
    out = []
    for titulo, items in SECCIONES:
        filas = []
        for clave, etiqueta, d in items:
            celdas = []
            tiene = False
            for m in MODELOS:
                r = idx.get((m, clave))
                if r is None or r.n == 0:
                    celdas.append('—')
                    continue
                tiene = True
                txt = f'{pm(r.media, r.sd, d)} [{num(r.min, d)}–{num(r.max, d)}]'
                celdas.append(txt + (f' (n={r.n})' if r.n < n_semillas else ''))
            if tiene:
                filas.append([etiqueta] + celdas)
        if filas:
            out.append(f'#### {titulo}\n\n' + tabla_md(filas, ['métrica'] + [NOMBRE[m] for m in MODELOS]))
    return '\n\n'.join(out)


def orden_por_semilla(df, metricas=('mAP50-95', 'AP50-95_chaleco')):
    """Devuelve (DataFrame semilla × métrica con el orden, DataFrame de victorias)."""
    filas, vict = [], {k: defaultdict(int) for k in metricas}
    rangos = {k: defaultdict(list) for k in metricas}
    n_ok = {k: 0 for k in metricas}
    for s in sorted(df.semilla.unique(), key=lambda x: (SEMILLAS_ESPERADAS.index(x) if x in SEMILLAS_ESPERADAS else 99, x)):
        fila = {'semilla': s}
        for k in metricas:
            sub = df[df.semilla == s].set_index('modelo')[k].dropna()
            if len(sub) < 2:
                fila[k] = '—'
                continue
            orden = sub.sort_values(ascending=False, kind='stable')
            fila[k] = ' > '.join(f'{NOMBRE[m]} ({num(v)})' for m, v in orden.items())
            fila[k + '_ganador'] = orden.index[0]
            empate = (orden.iloc[0] == orden.iloc[1])
            if empate:
                fila[k] += ' [empate arriba]'
            n_ok[k] += 1
            vict[k][orden.index[0]] += 1
            for r, m in enumerate(orden.index, 1):
                rangos[k][m].append(r)
        filas.append(fila)
    v = pd.DataFrame([{'metrica': k, 'n_semillas': n_ok[k],
                       **{f'victorias_{m}': vict[k].get(m, 0) for m in MODELOS},
                       **{f'rango_medio_{m}': (float(np.mean(rangos[k][m])) if rangos[k][m] else np.nan) for m in MODELOS}}
                      for k in metricas])
    return pd.DataFrame(filas), v


METRICAS_DIF = ['mAP50', 'mAP50-95', 'AP50_casco', 'AP50-95_casco', 'AP50_chaleco', 'AP50-95_chaleco',
                'macroF1_0_25', 'macroF1_tau', 'macroF1_tau_clase',
                'R_chaleco_0_25', 'R_chaleco_tau', 'R_chaleco_tau_clase',
                'MAE_conteo_casco', 'MAE_conteo_chaleco']


def diferencias_pareadas(df):
    filas = []
    for a, b in PARES:
        pa, pb = df[df.modelo == a].set_index('semilla'), df[df.modelo == b].set_index('semilla')
        comunes = [s for s in pa.index if s in pb.index]
        for k in METRICAS_DIF:
            d = {s: pa.loc[s, k] - pb.loc[s, k] for s in comunes if np.isfinite(pa.loc[s, k]) and np.isfinite(pb.loc[s, k])}
            if not d:
                continue
            v = np.array(list(d.values()))
            st = estadisticos(v)
            pos, neg = int((v > 0).sum()), int((v < 0).sum())
            signo = '+' if pos == len(v) else '−' if neg == len(v) else '0' if pos + neg == 0 else 'mixto'
            filas.append({'par': f'{NOMBRE[a]} − {NOMBRE[b]}', 'a': a, 'b': b, 'metrica': k, 'n': st['n'],
                          'media': st['media'], 'sd': st['sd'], 'min': st['min'], 'max': st['max'],
                          'semillas_positivas': pos, 'semillas_negativas': neg, 'signo_constante': signo,
                          'por_semilla': json.dumps({str(s): round(float(x), 6) for s, x in d.items()})})
    return pd.DataFrame(filas)


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  4 · Bootstrap pareado (por grupo de imágenes o por imagen)
# ═══════════════════════════════════════════════════════════════════════════════════════════════
def exif_size(img):
    """Igual que ultralytics.data.utils.exif_size, sin importar ultralytics (ni torch)."""
    s = img.size
    if img.format == 'JPEG':
        try:
            exif = img.getexif()
            if exif and exif.get(274) in {6, 8}:
                s = s[1], s[0]
        except Exception:
            pass
    return s


def leer_gt(img):
    """Idéntico a leer_gt del notebook: {'W','H','cajas'}; cajas (n,5) = [clase, x1, y1, x2, y2] en px originales."""
    from PIL import Image
    with Image.open(img) as imagen:
        W, H = exif_size(imagen)
    s = str(img)
    lbl = Path('/labels/'.join(s.rsplit('/images/', 1))).with_suffix('.txt')
    filas = []
    if lbl.is_file():
        for linea in lbl.read_text().splitlines():
            v = linea.split()
            if not v:
                continue
            c, xy = float(v[0]), np.array(v[1:], dtype=np.float32)
            if len(xy) == 4:
                xc, yc, w, h = xy
            else:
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
    return {'W': int(W), 'H': int(H), 'cajas': cajas}


def buscar_archivo(base, relativo):
    """base/relativo si existe; si no, el primero que case bajo base (rglob no sigue enlaces a carpetas)."""
    directo = Path(base) / relativo
    if directo.is_file():
        return directo
    return next(iter(sorted(Path(base).rglob(relativo))), None)


def lista_test(S, dataset, sha1_esperado):
    """Rutas de las imágenes de test de una semilla (listas/test.txt de su salida), resueltas en `dataset`.
    Devuelve (lista de Path ordenada por nombre, origen) o (None, motivo)."""
    f = buscar_archivo(S['dir'], 'listas/test.txt')
    origen = 'listas/test.txt de la salida'
    if f is None:
        # Sin listas en la salida: se busca la copia local con el mismo sha1 (partición por grupos o la estricta)
        candidatas = [AQUI / d / 'test.txt' for d in ('particiones_grupos', 'particiones_limpias')]
        f = next((c for c in candidatas
                  if c.is_file() and hashlib.sha1(c.read_bytes()).hexdigest() == sha1_esperado), None)
        if f is None:
            return None, ('no hay listas/test.txt en la salida y ni particiones_grupos/test.txt ni '
                          'particiones_limpias/test.txt tienen el sha1 esperado')
        origen = f'{f.parent.name}/test.txt'
    rutas, nombres = [], set()
    for linea in f.read_text(encoding='utf-8').splitlines():
        linea = linea.strip()
        if not linea or linea.startswith('#'):
            continue
        p = Path(linea)
        if p.name in nombres:
            return None, f'nombre repetido en {origen}: {p.name}'
        nombres.add(p.name)
        rutas.append(dataset / p.parent.parent.name / 'images' / p.name)    # <split>/images/<nombre>
    faltan = [r for r in rutas if not r.is_file()]
    if faltan:
        return None, f'{len(faltan)} imágenes de test no existen en {dataset}, p. ej. {faltan[0]}'
    return sorted(rutas, key=lambda r: r.name), origen


def leer_predicciones_gz(path, nombres):
    """predictions.json(.gz) de Ultralytics -> {nombre: (n,6) [x1,y1,x2,y2,conf,clase]} en px originales."""
    abre = gzip.open if str(path).endswith('.gz') else open
    with abre(path, 'rt', encoding='utf-8') as fh:
        datos = json.load(fh)
    filas = defaultdict(list)
    for d in datos:
        x, y, w, h = d['bbox']
        filas[d['file_name']].append([x, y, x + w, y + h, d['score'], d['category_id'] - 1])
    del datos
    desconocidas = set(filas) - set(nombres)
    if desconocidas:
        raise ValueError(f'predicciones de imágenes fuera de la lista de test: {sorted(desconocidas)[:3]}')
    return {k: np.array(v, dtype=float).reshape(-1, 6) for k, v in filas.items()}


def preparar_coco(nombres, gts, preds, max_det=100):
    """Igual que preparar_coco del notebook: top `max_det` cajas por imagen. nombres define el orden de imagen."""
    from pycocotools.coco import COCO
    imagenes, anot, dets = [], [], []
    for k, n in enumerate(nombres, start=1):
        g = gts[n]
        imagenes.append({'id': k, 'width': g['W'], 'height': g['H'], 'file_name': n})
        for c, x1, y1, x2, y2 in g['cajas']:
            w, h = x2 - x1, y2 - y1
            anot.append({'id': len(anot) + 1, 'image_id': k, 'category_id': int(c) + 1,
                         'bbox': [x1, y1, w, h], 'area': w * h, 'iscrowd': 0})
        p = preds.get(n, np.zeros((0, 6)))
        p = p[np.argsort(-p[:, 4], kind='stable')[:max_det]]
        for x1, y1, x2, y2, s, c in p:
            dets.append([k, x1, y1, x2 - x1, y2 - y1, s, int(c) + 1])
    coco_gt = COCO()
    coco_gt.dataset = {'images': imagenes, 'annotations': anot,
                       'categories': [{'id': i + 1, 'name': c} for i, c in enumerate(CLASES)]}
    with contextlib.redirect_stdout(io.StringIO()):
        coco_gt.createIndex()
        coco_dt = coco_gt.loadRes(np.array(dets, dtype=float)) if dets else None
    return coco_gt, coco_dt


class Categoria:
    """Detecciones de una clase en orden global COCO (puntuación descendente, mergesort), con sus aciertos."""
    __slots__ = ('im', 'tp_idx', 'ngt')

    def __init__(self, im, tp_idx, ngt):
        self.im, self.tp_idx, self.ngt = im, tp_idx, ngt


def estructura_ap(coco_gt, coco_dt, n_img):
    """Evalúa una vez con pycocotools (IoU 0,5:0,95, área «all», maxDets 100) y guarda, por clase y en el
    orden global que usa COCOeval.accumulate, qué detecciones son aciertos a cada IoU. Con eso el AP de cualquier
    remuestreo (con pesos enteros por imagen) se calcula sin volver a emparejar."""
    from pycocotools.cocoeval import COCOeval
    E = COCOeval(coco_gt, coco_dt, 'bbox')
    E.params.maxDets = [1, 10, 100]
    E.params.areaRng = [[0.0, 1e10]]
    E.params.areaRngLbl = ['all']
    with contextlib.redirect_stdout(io.StringIO()):
        E.evaluate()
    assert len(E.params.imgIds) == n_img and list(E.params.catIds) == [1, 2]
    cats = []
    for k in range(len(CLASES)):
        sc, im, dm = [], [], []
        for i in range(n_img):
            e = E.evalImgs[k * n_img + i]
            if e is None or len(e['dtScores']) == 0:
                continue
            sc.append(np.asarray(e['dtScores'], dtype=float))
            im.append(np.full(len(e['dtScores']), i, dtype=np.int32))
            dm.append(e['dtMatches'])
        ngt = np.zeros(n_img, dtype=np.int64)
        for a in coco_gt.dataset['annotations']:
            if a['category_id'] == k + 1:
                ngt[a['image_id'] - 1] += 1
        if sc:
            sc, im, dm = np.concatenate(sc), np.concatenate(im), np.concatenate(dm, axis=1)
            o = np.argsort(-sc, kind='mergesort')
            im, tp = im[o], dm[:, o] != 0
        else:
            im, tp = np.zeros(0, dtype=np.int32), np.zeros((N_IOU, 0), dtype=bool)
        cats.append(Categoria(im, [np.flatnonzero(tp[t]) for t in range(N_IOU)], ngt))
    return cats, E


def ap_ponderado(cat, w):
    """AP (101 puntos, como COCOeval.accumulate) por umbral de IoU para una clase, con `w[i]` copias de la imagen i.
    Devuelve (N_IOU,). Equivale a evaluar con pycocotools un conjunto en el que cada imagen aparece w[i] veces.

    Sólo hace falta la posición de los aciertos en la secuencia ordenada: la precisión envolvente sólo cambia
    en ellos, y el primer punto con recall >= r es siempre un acierto."""
    npig = int((w * cat.ngt).sum())
    if npig == 0:
        return np.full(N_IOU, np.nan)
    wd = w[cat.im]
    cum = np.cumsum(wd)
    out = np.zeros(N_IOU)
    for t in range(N_IOU):
        idx = cat.tp_idx[t]
        if idx.size == 0:
            continue
        wt = wd[idx]
        m = wt > 0
        if not m.all():
            idx, wt = idx[m], wt[m]
        K = int(wt.sum())
        if K == 0:
            continue
        ini = cum[idx] - wt
        cw = np.cumsum(wt) - wt
        pos = np.repeat(ini - cw, wt) + np.arange(K)             # posición (desde 0) del k-ésimo acierto
        pr = np.arange(1, K + 1) / (pos + 1 + EPS)
        env = np.maximum.accumulate(pr[::-1])[::-1]
        ki = np.searchsorted(np.arange(1, K + 1) / npig, REC_THR, side='left')
        out[t] = np.where(ki < K, env[np.minimum(ki, K - 1)], 0.0).mean()
    return out


def ap_tabla(cats, w):
    """(2, N_IOU): AP por clase e IoU."""
    return np.stack([ap_ponderado(c, w) for c in cats])


def metricas_boot(ap):
    """ap (..., 2, N_IOU) -> dict de métricas escalares (..., ) en tanto por uno."""
    return {'mAP50-95': np.nanmean(ap, axis=(-1, -2)),
            'AP50_casco': ap[..., 0, 0], 'AP50_chaleco': ap[..., 1, 0],
            'AP50-95_casco': np.nanmean(ap[..., 0, :], axis=-1), 'AP50-95_chaleco': np.nanmean(ap[..., 1, :], axis=-1)}


# Contexto compartido con los procesos hijos (se rellena antes de crear el Pool; fork lo hereda)
_CTX = {}


def _tarea_bootstrap(clave):
    s, m = clave
    t0 = time.time()
    nombres, gts, W = _CTX['nombres'], _CTX['gts'], _CTX['W']
    preds = leer_predicciones_gz(_CTX['rutas'][clave], nombres)
    coco_gt, coco_dt = preparar_coco(nombres, gts, preds)
    n = len(nombres)
    if coco_dt is None:
        return clave, None, None, {'error': 'sin predicciones'}
    cats, E = estructura_ap(coco_gt, coco_dt, n)
    del preds
    completo = ap_tabla(cats, np.ones(n, dtype=np.int64))
    # Verificación contra pycocotools con todas las imágenes
    with contextlib.redirect_stdout(io.StringIO()):
        E.accumulate()
    prec = E.eval['precision'][:, :, :, 0, -1]                    # [IoU, recall, clase]
    ref = np.array([[prec[t, :, k][prec[t, :, k] > -1].mean() if (prec[t, :, k] > -1).any() else np.nan
                     for t in range(N_IOU)] for k in range(len(CLASES))])
    verif = {'dif_max_completo_vs_pycocotools': float(np.nanmax(np.abs(completo - ref)))}
    if _CTX.get('verificar_duplicadas') and clave == _CTX['clave_verif']:
        verif['dif_max_remuestreo_duplicado_vs_pycocotools'] = _verificar_duplicadas(nombres, gts, clave, cats)
    ap = np.empty((W.shape[0], len(CLASES), N_IOU), dtype=np.float32)
    for b in range(W.shape[0]):
        ap[b] = ap_tabla(cats, W[b])
    verif['segundos'] = time.time() - t0
    verif['n_detecciones'] = int(sum(len(c.im) for c in cats))
    return clave, completo, ap, verif


def _verificar_duplicadas(nombres, gts, clave, cats):
    """Compara el AP ponderado de un remuestreo con pycocotools sobre un conjunto con las imágenes realmente
    duplicadas (ids nuevos). Las diferencias sólo pueden venir del orden entre detecciones con la misma puntuación."""
    from pycocotools.cocoeval import COCOeval
    rng = np.random.default_rng(7)
    n = len(nombres)
    idx = np.sort(rng.integers(0, n, size=n))
    w = np.bincount(idx, minlength=n)
    p = leer_predicciones_gz(_CTX['rutas'][clave], nombres)
    imagenes, anot, dets = [], [], []
    for q, i in enumerate(idx, start=1):
        g = gts[nombres[i]]
        imagenes.append({'id': q, 'width': g['W'], 'height': g['H'], 'file_name': nombres[i]})
        for c, x1, y1, x2, y2 in g['cajas']:
            anot.append({'id': len(anot) + 1, 'image_id': q, 'category_id': int(c) + 1,
                         'bbox': [x1, y1, x2 - x1, y2 - y1], 'area': (x2 - x1) * (y2 - y1), 'iscrowd': 0})
        pi = p.get(nombres[i], np.zeros((0, 6)))
        pi = pi[np.argsort(-pi[:, 4], kind='stable')[:100]]
        for x1, y1, x2, y2, s, c in pi:
            dets.append([q, x1, y1, x2 - x1, y2 - y1, s, int(c) + 1])
    from pycocotools.coco import COCO
    cg = COCO()
    cg.dataset = {'images': imagenes, 'annotations': anot, 'categories': [{'id': i + 1, 'name': c} for i, c in enumerate(CLASES)]}
    with contextlib.redirect_stdout(io.StringIO()):
        cg.createIndex()
        cd = cg.loadRes(np.array(dets, dtype=float))
        E = COCOeval(cg, cd, 'bbox')
        E.params.maxDets = [1, 10, 100]
        E.params.areaRng = [[0.0, 1e10]]
        E.params.areaRngLbl = ['all']
        E.evaluate(); E.accumulate()
    prec = E.eval['precision'][:, :, :, 0, -1]
    ref = np.array([[prec[t, :, k][prec[t, :, k] > -1].mean() for t in range(N_IOU)] for k in range(len(CLASES))])
    return float(np.nanmax(np.abs(ap_tabla(cats, w) - ref)))


def leer_grupos(ruta):
    """{archivo: grupo} de particiones_grupos/grupos.csv (o {} si no existe)."""
    ruta = Path(ruta)
    if not ruta.is_file():
        return {}
    g = pd.read_csv(ruta, usecols=['archivo', 'grupo'], dtype=str)
    return dict(zip(g.archivo, g.grupo))


def unidades_de_remuestreo(nombres, grupos):
    """Etiqueta de la unidad que se remuestrea para cada imagen: su grupo (escena/copias conectadas) si se conoce;
    si no, la propia imagen. Devuelve (etiquetas, nº de imágenes sin grupo)."""
    et = [grupos.get(n) for n in nombres]
    sin = sum(e is None for e in et)
    return np.array([e if e is not None else f'__img__{n}' for e, n in zip(et, nombres)]), sin


def pesos_bootstrap(B, rng, n, unidades=None, indices=None):
    """(B, n) pesos enteros por imagen para B remuestreos con reposición.

    Sólo entran las imágenes de `indices` (por defecto todas). Si `unidades` (etiqueta por imagen) se da, se sortean
    unidades completas —todas las imágenes de un grupo entran o salen juntas—, que es lo correcto cuando las imágenes
    de un mismo grupo no son independientes (misma escena, copias aumentadas). Si no, se sortean imágenes."""
    indices = np.arange(n) if indices is None else np.asarray(indices)
    W = np.zeros((B, n), dtype=np.int64)
    if unidades is None:
        for b in range(B):
            W[b] = np.bincount(indices[rng.integers(0, len(indices), size=len(indices))], minlength=n)
        return W
    _, inv = np.unique(np.asarray(unidades)[indices], return_inverse=True)
    G = inv.max() + 1
    for b in range(B):
        c = np.bincount(rng.integers(0, G, size=G), minlength=G)
        W[b, indices] = c[inv]
    return W


def bootstrap_pareado(semillas, df, args, C, log):
    """Bootstrap pareado por grupo de imágenes (por defecto) o por imagen.

    Para b = 1…B se sortean n imágenes de test con reposición (los MISMOS índices para todas las semillas y todos
    los modelos: el test es el mismo conjunto y así la comparación es pareada). Para cada (semilla, modelo) se
    recalcula el AP con las predicciones guardadas. Por semilla se obtiene la diferencia entre dos modelos en cada
    remuestreo; el IC 95 % es el percentil 2,5–97,5 de esas B diferencias.
    Combinación entre semillas (principal): en cada remuestreo b se promedian las diferencias de las semillas,
    D_b = media_s( M_a,s,b − M_b,s,b ), y el IC es el percentil 2,5–97,5 de D_b. Como los índices son los mismos
    para todas las semillas, D_b es la diferencia de las métricas medias entre semillas bajo un mismo conjunto
    remuestreado. Sólo recoge la variabilidad por las imágenes de test.
    Variante secundaria (imágenes + semillas): además, en cada remuestreo se sortean S semillas con reposición.
    """
    resultado = {'ok': False, 'motivo': None}
    sem = sorted(semillas, key=lambda x: (SEMILLAS_ESPERADAS.index(x) if x in SEMILLAS_ESPERADAS else 99, x))
    sem = [s for s in sem if all(((df.semilla == s) & (df.modelo == m)).any() for m in MODELOS)]
    if not sem:
        resultado['motivo'] = 'ninguna semilla tiene los 3 modelos evaluados'
        C.anadir('Bootstrap: semillas con los 3 modelos', False, resultado['motivo'])
        return resultado
    # Imágenes de test: las mismas en todas las semillas
    dataset = Path(args.dataset)
    listas, nombres_por_s = {}, {}
    for s in sem:
        rutas, origen = lista_test(semillas[s], dataset, semillas[s]['datos']['datos']['sha1_listas']['test'])
        if rutas is None:
            resultado['motivo'] = f'semilla {s}: {origen}'
            C.anadir('Bootstrap: imágenes de test localizadas', False, resultado['motivo'])
            return resultado
        listas[s], nombres_por_s[s] = rutas, [r.name for r in rutas]
    iguales = all(nombres_por_s[s] == nombres_por_s[sem[0]] for s in sem)
    C.anadir('Bootstrap: misma lista de imágenes de test en todas las semillas', iguales,
             f'{len(nombres_por_s[sem[0]])} imágenes' if iguales else
             {s: len(v) for s, v in nombres_por_s.items()})
    if not iguales:
        resultado['motivo'] = 'las semillas evaluaron imágenes distintas'
        return resultado
    nombres = nombres_por_s[sem[0]]
    n_json = {semillas[s]['datos']['datos']['por_split']['test']['imagenes'] for s in sem}
    C.anadir('Bootstrap: nº de imágenes de test = el del JSON', n_json == {len(nombres)}, f'lista {len(nombres)}, JSON {sorted(n_json)}')
    # GT
    t0 = time.time()
    gts = {r.name: leer_gt(r) for r in listas[sem[0]]}
    inst = {c: int(sum((g['cajas'][:, 0] == i).sum() for g in gts.values())) for i, c in enumerate(CLASES)}
    esperado = {c: semillas[sem[0]]['datos']['datos']['por_split']['test']['instancias'][c]['total'] for c in CLASES}
    C.anadir('Bootstrap: instancias de test leídas = las del JSON', inst == esperado,
             f'leídas {inst}; JSON {esperado}')
    if inst != esperado:
        resultado['motivo'] = 'el dataset local no coincide con el usado en Kaggle'
        return resultado
    log(f'GT del test: {len(gts)} imágenes, {inst} ({time.time() - t0:.1f} s)')
    # Predicciones
    rutas = {}
    for s in sem:
        for m in MODELOS:
            p = buscar_archivo(semillas[s]['dir'], f'runs/{m}_test/predictions.json.gz') or \
                buscar_archivo(semillas[s]['dir'], f'{m}_test/predictions.json.gz') or \
                buscar_archivo(semillas[s]['dir'], f'{m}_test/predictions.json')
            if p is None:
                resultado['motivo'] = f'falta {m}_test/predictions.json.gz en la semilla {s}'
                C.anadir('Bootstrap: predicciones de test presentes', False, resultado['motivo'])
                return resultado
            rutas[(s, m)] = p
    C.anadir('Bootstrap: predicciones de test presentes', True, f'{len(rutas)} archivos')
    B = args.bootstrap
    rng = np.random.default_rng(args.semilla_bootstrap)
    if args.remuestreo == 'grupos':
        unidades, sin = unidades_de_remuestreo(nombres, leer_grupos(args.grupos))
        n_unid = len(set(unidades))
        C.anadir('Bootstrap: imágenes de test con grupo conocido', sin == 0,
                 f'{len(nombres) - sin} de {len(nombres)} ({n_unid} unidades remuestreables)', 'AVISO')
        log(f'Bootstrap por grupos: {n_unid} unidades para {len(nombres)} imágenes ({sin} sin grupo, cuentan solas)')
    else:
        unidades, n_unid = None, len(nombres)
    W = pesos_bootstrap(B, rng, len(nombres), unidades)
    resultado.update(remuestreo=args.remuestreo, n_unidades=n_unid)
    _CTX.update(nombres=nombres, gts=gts, W=W, rutas=rutas, verificar_duplicadas=not args.sin_verificar,
                clave_verif=(sem[0], MODELOS[0]))
    tareas = [(s, m) for s in sem for m in MODELOS]
    t0 = time.time()
    res = {}
    if args.procesos > 1:
        with mp.get_context('fork').Pool(args.procesos) as pool:
            for clave, completo, ap, verif in pool.imap_unordered(_tarea_bootstrap, tareas):
                res[clave] = (completo, ap, verif)
                log(f'  bootstrap {clave[1]} semilla {clave[0]}: {verif.get("segundos", 0):.0f} s ({len(res)}/{len(tareas)})')
    else:
        for t in tareas:
            clave, completo, ap, verif = _tarea_bootstrap(t)
            res[clave] = (completo, ap, verif)
            log(f'  bootstrap {clave[1]} semilla {clave[0]}: {verif.get("segundos", 0):.0f} s ({len(res)}/{len(tareas)})')
    resultado['segundos'] = time.time() - t0
    malos = [k for k, v in res.items() if v[1] is None]
    if malos:
        resultado['motivo'] = f'sin predicciones en {malos}'
        C.anadir('Bootstrap: predicciones no vacías', False, resultado['motivo'])
        return resultado
    dif = max(v[2]['dif_max_completo_vs_pycocotools'] for v in res.values())
    C.anadir('Bootstrap: AP propio con todas las imágenes = pycocotools', dif < 1e-9, f'diferencia máxima {dif:.2e}', 'ERROR')
    dup = [v[2].get('dif_max_remuestreo_duplicado_vs_pycocotools') for v in res.values()
           if v[2].get('dif_max_remuestreo_duplicado_vs_pycocotools') is not None]
    if dup:
        C.anadir('Bootstrap: AP ponderado de un remuestreo = pycocotools con imágenes duplicadas', dup[0] < 2e-3,
                 f'diferencia máxima {dup[0]:.2e} (sólo por el orden de empates de puntuación)', 'AVISO')
    # Coincidencia con el AP del JSON (map_por_tamano['global']['all'])
    desv = []
    for (s, m), (completo, _, _) in res.items():
        j = semillas[s]['datos']['modelos'][m].get('map_por_tamano') or {}
        for i, c in enumerate(CLASES):
            ref = j.get(c, {}).get('all', {}).get('AP50-95')
            if ref is not None and abs(np.nanmean(completo[i]) - ref) > 2e-4:
                desv.append(f'{s}/{m}/{c}: recalculado {np.nanmean(completo[i]):.5f} vs JSON {ref:.5f}')
    C.anadir('AP COCO recalculado = map_por_tamano del JSON', not desv, '; '.join(desv[:6]) if desv else 'coincide (±2e-4)', 'AVISO')

    # Diferencias por semilla y combinadas
    metricas = ['mAP50-95', 'AP50_chaleco', 'AP50-95_chaleco', 'AP50_casco', 'AP50-95_casco']
    M = {k: {m: np.stack([metricas_boot(res[(s, m)][1].astype(float))[k] for s in sem]) for m in MODELOS} for k in metricas}   # (S,B)
    M0 = {k: {m: np.array([metricas_boot(res[(s, m)][0])[k] for s in sem]) for m in MODELOS} for k in metricas}              # (S,)
    rs = np.random.default_rng(args.semilla_bootstrap + 1)
    sorteo = rs.integers(0, len(sem), size=(B, len(sem)))
    filas = []
    for a, b_ in PARES:
        for k in metricas:
            D = M[k][a] - M[k][b_]                    # (S,B)
            D0 = M0[k][a] - M0[k][b_]                 # (S,)
            comb = D.mean(0)
            comb_s = D[sorteo, np.arange(B)[:, None]].mean(1)
            for nombre, d, p0 in [('combinado', comb, D0.mean()), ('imagenes+semillas', comb_s, D0.mean())] + \
                                 [(f'semilla_{s}', D[i], D0[i]) for i, s in enumerate(sem)]:
                lo, hi = np.percentile(d, [2.5, 97.5])
                filas.append({'par': f'{NOMBRE[a]} − {NOMBRE[b_]}', 'a': a, 'b': b_, 'metrica': k, 'ambito': nombre,
                              'dif_puntual': float(p0), 'ic95_inf': float(lo), 'ic95_sup': float(hi),
                              'media_bootstrap': float(d.mean()), 'p_dif_mayor_0': float((d > 0).mean()),
                              'B': B, 'semillas': len(sem)})
    resultado.update(ok=True, filas=pd.DataFrame(filas), semillas=sem, B=B, n_imagenes=len(nombres), res=res,
                     ap_completo={f'{s}|{m}': res[(s, m)][0] for s in sem for m in MODELOS},
                     diffs={k: {f'{a}-{b_}': (M[k][a] - M[k][b_]) for a, b_ in PARES} for k in metricas},
                     detecciones={f'{s}|{m}': res[(s, m)][2]['n_detecciones'] for s in sem for m in MODELOS})
    return resultado


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  5 · Figuras
# ═══════════════════════════════════════════════════════════════════════════════════════════════
def figuras(df, salida):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.grid': True, 'grid.alpha': 0.25, 'axes.axisbelow': True})
    sem = sorted(df.semilla.unique(), key=lambda x: (SEMILLAS_ESPERADAS.index(x) if x in SEMILLAS_ESPERADAS else 99, x))
    marca = {s: MARCAS[i % len(MARCAS)] for i, s in enumerate(sem)}
    rutas = []
    etiquetas = [NOMBRE[m] for m in MODELOS]

    # 1 · puntos por semilla con media ± sd
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, (k, tit) in zip(axes, [('mAP50-95', 'mAP50-95 en test'), ('AP50-95_chaleco', 'AP50-95 del chaleco en test')]):
        for i, m in enumerate(MODELOS):
            sub = df[df.modelo == m].set_index('semilla')[k].dropna()
            for j, (s, v) in enumerate(sub.items()):
                x = i + (j - (len(sub) - 1) / 2) * 0.09
                ax.scatter(x, v, marker=marca[s], s=42, color=COLOR[m], alpha=0.85, edgecolor='white', linewidth=0.6,
                           label=f'semilla {s}' if i == 0 else None, zorder=3)
            if len(sub):
                mu, sd = sub.mean(), (sub.std(ddof=1) if len(sub) > 1 else 0.0)
                ax.hlines(mu, i - 0.28, i + 0.28, color='#222222', lw=2, zorder=4)
                ax.errorbar(i, mu, yerr=sd, color='#222222', capsize=5, lw=1.4, zorder=4)
        ax.set_xticks(range(3), etiquetas)
        ax.set_ylabel(tit)
        ax.set_title(tit, fontsize=10.5)
    handles, labs = axes[0].get_legend_handles_labels()
    for h in handles:
        h.set_color('#555555')
    axes[0].legend(handles, labs, fontsize=8, frameon=False, loc='best', title='cada punto = una semilla', title_fontsize=8)
    fig.suptitle('Resultado por semilla; línea negra = media, barras = ± 1 desviación estándar (n − 1)', fontsize=9.5, y=0.99)
    fig.tight_layout()
    rutas.append(salida / 'fig1_puntos_por_semilla.png')
    fig.savefig(rutas[-1], dpi=150)
    plt.close(fig)

    # 2 · antes y después del umbral
    pasos = [('0_25', 'τ = 0,25\n(por defecto)'), ('tau', 'τ F2 global\n(elegido en val)'), ('tau_clase', 'τ por clase\n(elegido en val)')]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, (pref, tit) in zip(axes, [('macroF1', 'macro-F1 en test'), ('R_chaleco', 'Recall del chaleco en test')]):
        for i, m in enumerate(MODELOS):
            sub = df[df.modelo == m]
            cols = [f'{pref}_{p}' for p, _ in pasos]
            x = np.arange(3) + (i - 1) * 0.07
            for _, fila in sub.iterrows():
                ax.plot(x, fila[cols].values.astype(float), color=COLOR[m], alpha=0.25, lw=1)
            mu = sub[cols].astype(float).mean().values
            sd = sub[cols].astype(float).std(ddof=1).values if len(sub) > 1 else np.zeros(3)
            ax.errorbar(x, mu, yerr=sd, color=COLOR[m], marker='o', lw=2, capsize=4, label=NOMBRE[m], zorder=3)
        ax.set_xticks(range(3), [t for _, t in pasos])
        ax.set_ylabel(tit)
        ax.set_title(tit, fontsize=10.5)
    axes[0].legend(frameon=False, fontsize=9)
    fig.suptitle('Antes y después del umbral; trazo grueso = media ± desviación estándar, finos = semillas', fontsize=9.5, y=0.99)
    fig.tight_layout()
    rutas.append(salida / 'fig2_antes_despues_umbral.png')
    fig.savefig(rutas[-1], dpi=150)
    plt.close(fig)

    # 3 · MAE de conteo por modelo
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, c in zip(axes, CLASES):
        k = f'MAE_conteo_{c}'
        for i, m in enumerate(MODELOS):
            sub = df[df.modelo == m].set_index('semilla')[k].dropna()
            if not len(sub):
                continue
            mu, sd = sub.mean(), (sub.std(ddof=1) if len(sub) > 1 else 0.0)
            ax.bar(i, mu, width=0.55, color=COLOR[m], alpha=0.75, zorder=2)
            ax.errorbar(i, mu, yerr=sd, color='#222222', capsize=5, lw=1.4, zorder=4)
            for j, (s, v) in enumerate(sub.items()):
                ax.scatter(i + (j - (len(sub) - 1) / 2) * 0.09, v, marker=marca[s], s=28, color='white',
                           edgecolor='#222222', linewidth=0.9, zorder=5)
        lb = df[f'MAE_conteo_{c}_linea_base'].dropna()
        if len(lb):
            ax.axhline(lb.mean(), color='#a05a2c', ls='--', lw=1.2)
            ax.text(2.45, lb.mean(), 'línea base:\nmediana de train', color='#a05a2c', fontsize=8, va='bottom', ha='right')
        ax.set_xticks(range(3), etiquetas)
        ax.set_ylabel('MAE del conteo por foto (objetos)')
        ax.set_title(f'{c.capitalize()} (τ F2 global)', fontsize=10.5)
        ax.set_ylim(bottom=0)
    fig.suptitle('Error absoluto medio del conteo por foto; menos es mejor. Barra = media ± desviación estándar, puntos = semillas',
                 fontsize=9.5, y=0.99)
    fig.tight_layout()
    rutas.append(salida / 'fig3_mae_conteo.png')
    fig.savefig(rutas[-1], dpi=150)
    plt.close(fig)
    return rutas


def figura_bootstrap(boot, salida):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.grid': True, 'grid.alpha': 0.25, 'axes.axisbelow': True})
    f = boot['filas']
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, (k, tit) in zip(axes, [('mAP50-95', 'Diferencia de mAP50-95'), ('AP50_chaleco', 'Diferencia de AP50 del chaleco')]):
        for i, (a, b) in enumerate(PARES):
            r = f[(f.a == a) & (f.b == b) & (f.metrica == k)]
            for j, amb in enumerate([x for x in r.ambito if x.startswith('semilla_')]):
                q = r[r.ambito == amb].iloc[0]
                y = i + 0.28 - j * 0.09
                ax.plot([q.ic95_inf, q.ic95_sup], [y, y], color='#9aa5b1', lw=1.4)
                ax.scatter(q.dif_puntual, y, color='#9aa5b1', s=14, zorder=3)
            q = r[r.ambito == 'combinado'].iloc[0]
            ax.plot([q.ic95_inf, q.ic95_sup], [i - 0.15, i - 0.15], color='#1f4e5f', lw=3)
            ax.scatter(q.dif_puntual, i - 0.15, color='#1f4e5f', s=36, zorder=4)
        ax.axvline(0, color='#222222', lw=1)
        ax.set_yticks(range(len(PARES)), [f'{NOMBRE[a]} − {NOMBRE[b]}' for a, b in PARES])
        ax.set_xlabel(tit + ' (IC 95 % bootstrap)')
        ax.invert_yaxis()
    fig.suptitle('Bootstrap pareado; trazo grueso = combinado entre semillas, gris = cada semilla', fontsize=9.5, y=0.99)
    fig.tight_layout()
    ruta = salida / 'fig4_bootstrap_diferencias.png'
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  6 · Lectura (frases neutras)
# ═══════════════════════════════════════════════════════════════════════════════════════════════
ETIQ = {'mAP50-95': 'mAP50-95', 'mAP50': 'mAP50', 'AP50-95_chaleco': 'AP50-95 del chaleco', 'AP50_chaleco': 'AP50 del chaleco',
        'AP50-95_casco': 'AP50-95 del casco', 'AP50_casco': 'AP50 del casco', 'macroF1_tau': 'macro-F1 con τ F2',
        'macroF1_0_25': 'macro-F1 con τ = 0,25', 'macroF1_tau_clase': 'macro-F1 con τ por clase',
        'R_chaleco_tau': 'recall del chaleco con τ F2', 'R_chaleco_0_25': 'recall del chaleco con τ = 0,25',
        'R_chaleco_tau_clase': 'recall del chaleco con τ por clase',
        'MAE_conteo_casco': 'MAE de conteo del casco', 'MAE_conteo_chaleco': 'MAE de conteo del chaleco'}


def lectura(dif, orden_v, boot, validez_ok):
    """Devuelve (lista de frases «se sostiene», lista de frases «no se sostiene / incierto», notas)."""
    se_sostiene, incierto = [], []
    cl = {}
    if boot and boot.get('ok'):
        for r in boot['filas'].itertuples():
            cl[(r.a, r.b, r.metrica, r.ambito)] = r
    claves = ['mAP50-95', 'AP50-95_chaleco', 'AP50_chaleco', 'macroF1_tau', 'R_chaleco_tau', 'MAE_conteo_chaleco', 'MAE_conteo_casco']
    for a, b in PARES:
        for k in claves:
            r = dif[(dif.a == a) & (dif.b == b) & (dif.metrica == k)]
            if r.empty:
                continue
            r = r.iloc[0]
            menor = k.startswith(MENOR_MEJOR)
            if r.signo_constante == '0':
                incierto.append(f'En {ETIQ.get(k, k)}, {NOMBRE[a]} y {NOMBRE[b]} tienen el mismo valor en todas las semillas.')
                continue
            mejor_a = (r.media < 0) if menor else (r.media > 0)
            if r.signo_constante == 'mixto':
                verbo = None
            else:
                verbo = ('tiene menor' if menor else 'supera a {b} en') if mejor_a else ('tiene mayor' if menor else 'queda por debajo de {b} en')
            n = int(r.n)
            conteo = r.semillas_positivas if r.media > 0 else r.semillas_negativas
            conteo = max(r.semillas_positivas, r.semillas_negativas) if r.signo_constante == 'mixto' else int(conteo)
            dif_txt = f'diferencia media {num(r.media, 3)} ± {num(r.sd, 3)}'
            bb = cl.get((a, b, k, 'combinado'))
            ic_txt, ic_excluye, coincide = '', None, True
            if bb is not None:
                ic_txt = (f'; IC 95 % bootstrap [{num(bb.ic95_inf, 3)}, {num(bb.ic95_sup, 3)}] '
                          f'(diferencia COCO {num(bb.dif_puntual, 3)})')
                ic_excluye = bb.ic95_inf > 0 or bb.ic95_sup < 0
                coincide = np.sign(bb.dif_puntual) == np.sign(r.media)
            if verbo is None:
                a_favor = int(r.semillas_negativas if menor else r.semillas_positivas)
                incierto.append(f'En {ETIQ.get(k, k)}, {NOMBRE[a]} y {NOMBRE[b]} no mantienen el orden entre semillas: '
                                f'la diferencia favorece a {NOMBRE[a]} en {a_favor} de {n} ({dif_txt}{ic_txt}).')
                continue
            if menor:
                sujeto = f'{NOMBRE[a]} {verbo} {ETIQ.get(k, k)} que {NOMBRE[b]}'
            else:
                sujeto = f'{NOMBRE[a]} {verbo.format(b=NOMBRE[b])} {ETIQ.get(k, k)}'
            frase = f'{sujeto} en {conteo}/{n} semillas ({dif_txt}{ic_txt}).'
            ruido = abs(r.media) <= r.sd if np.isfinite(r.sd) else False
            firme = (not ruido) if ic_excluye is None else (bool(ic_excluye) and not ruido and coincide)
            if firme:
                se_sostiene.append(frase)
            else:
                motivo = []
                if ic_excluye is False:
                    motivo.append('el IC incluye 0')
                if not coincide:
                    motivo.append('la diferencia de Ultralytics y la de COCO tienen distinto signo')
                if ruido:
                    motivo.append('la diferencia media no supera la desviación estándar entre semillas')
                incierto.append(frase[:-1] + f' — no concluyente: {" y ".join(motivo)}.')
    notas = []
    if orden_v is not None and len(orden_v):
        for r in orden_v.itertuples():
            gan = {m: getattr(r, f'victorias_{m}') for m in MODELOS}
            mejor = max(gan, key=gan.get)
            notas.append(f'En {ETIQ.get(r.metrica, r.metrica)}, el primer puesto por semilla se reparte así: ' +
                         ', '.join(f'{NOMBRE[m]} {v}/{r.n_semillas}' for m, v in gan.items()) + '.')
    return se_sostiene, incierto, notas


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  7 · Informe
# ═══════════════════════════════════════════════════════════════════════════════════════════════
def escribir_informe(ruta, ctx):
    C, semillas, df, largo, ordenes, vict, dif, boot = (ctx[k] for k in ('C', 'semillas', 'df', 'largo', 'ordenes', 'vict', 'dif', 'boot'))
    L = []
    L.append('# Informe agregado: YOLOv8n, YOLO11n y YOLO26n en casco y chaleco, varias semillas\n')
    L.append(f'Generado el {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")} con `06_agregar_semillas.py`. '
             f'Semillas leídas: {", ".join(str(s) for s in ctx["orden_sem"])}. Todas las métricas son sobre el test limpio y en tanto por uno.\n')
    if C.fallos:
        L.append('> ## ADVERTENCIA: LAS COMPROBACIONES DE VALIDEZ HAN FALLADO\n>')
        L.append('> Las cifras de este informe **no deben citarse como resultado del experimento** hasta corregir lo siguiente:\n>')
        for f in C.fallos:
            L.append(f'> - **{f["comprobacion"]}**: {f["detalle"]}')
        L.append('')
    else:
        L.append('> Todas las comprobaciones de validez pasaron' + (f' (con {len(C.avisos)} aviso(s), ver abajo).' if C.avisos else '.') + '\n')
    L.append('## 1 · Comprobaciones de validez\n')
    L.append(tabla_md([[f['comprobacion'], {'OK': 'OK', 'FALLA': '**FALLA**', 'AVISO': 'aviso'}[f['resultado']],
                        str(f['detalle']).replace('|', '\\|')] for f in C.filas], ['comprobación', 'resultado', 'detalle']))
    L.append('\n`FALLA` invalida el agregado; `aviso` se informa pero no lo invalida.\n')
    info = df.groupby('modelo').agg(epocas=('epocas_entrenadas', lambda x: ', '.join(str(int(v)) if pd.notna(v) else '?' for v in x))).reindex(MODELOS)
    L.append('Épocas entrenadas por semilla (en el orden de las semillas): ' +
             '; '.join(f'{NOMBRE[m]}: {info.loc[m, "epocas"]}' for m in MODELOS if pd.notna(info.loc[m, 'epocas'])) + '.\n')
    n = len(ctx['orden_sem'])
    L.append(f'## 2 · Media ± desviación estándar por modelo ({n} semillas)\n')
    L.append('Cada celda: media ± desviación estándar (n − 1) [mínimo–máximo]. `n=` aparece si algún modelo tiene menos semillas. '
             'Valores completos en `tabla_por_modelo.csv`, por semilla en `metricas_por_semilla.csv`.\n')
    L.append(tabla_md_por_modelo(largo, n))
    L.append('\n![Resultado por semilla](figuras/fig1_puntos_por_semilla.png)\n')
    L.append('![Antes y después del umbral](figuras/fig2_antes_despues_umbral.png)\n')
    L.append('![MAE de conteo](figuras/fig3_mae_conteo.png)\n')
    L.append('## 3 · Orden de los modelos por semilla\n')
    cols = [c for c in ordenes.columns if not c.endswith('_ganador')]
    L.append(tabla_md([[str(r[c]) for c in cols] for _, r in ordenes.iterrows()],
                      ['semilla', 'orden en mAP50-95 (Ultralytics)', 'orden en AP50-95 del chaleco']))
    L.append('\nVictorias (primer puesto) y rango medio (1 = mejor):\n')
    L.append(tabla_md([[ETIQ.get(r.metrica, r.metrica), r.n_semillas] + [f'{getattr(r, "victorias_" + m)}/{r.n_semillas}' for m in MODELOS] +
                       [num(getattr(r, 'rango_medio_' + m), 2) for m in MODELOS] for r in vict.itertuples()],
                      ['métrica', 'semillas'] + [f'victorias {NOMBRE[m]}' for m in MODELOS] + [f'rango medio {NOMBRE[m]}' for m in MODELOS]))
    L.append('\n## 4 · Diferencias pareadas por semilla\n')
    L.append('Diferencia = primer modelo − segundo, calculada semilla a semilla (mismo valor de semilla en ambos modelos). '
             'En las filas de MAE, **menos es mejor**: una diferencia negativa favorece al primer modelo.\n')
    for a, b in PARES:
        sub = dif[(dif.a == a) & (dif.b == b)]
        L.append(f'#### {NOMBRE[a]} − {NOMBRE[b]}\n')
        L.append(tabla_md([[ETIQ.get(r.metrica, r.metrica), r.n, num(r.media, 4), num(r.sd, 4), num(r.min, 4), num(r.max, 4),
                            {'+': 'sí (todas +)', '−': 'sí (todas −)', '0': 'sin diferencia', 'mixto': f'no ({r.semillas_positivas}+/{r.semillas_negativas}−)'}[r.signo_constante]]
                           for r in sub.itertuples()],
                          ['métrica', 'n', 'media', 'sd', 'mín', 'máx', 'signo constante']))
        L.append('')
    L.append('## 5 · Bootstrap pareado (por grupo de imágenes)\n')
    if boot and boot.get('ok'):
        f = boot['filas']
        if boot.get('remuestreo') == 'grupos':
            L.append(f'**Unidad de remuestreo: el grupo.** Las {boot["n_imagenes"]} imágenes de test forman {boot["n_unidades"]} grupos '
                     '(copias aumentadas y fotos de la misma escena, de `particiones_grupos/grupos.csv`); no son independientes, así que '
                     'se sortean grupos completos. Remuestrear imágenes sueltas daría intervalos demasiado estrechos.\n')
        else:
            L.append('**Unidad de remuestreo: la imagen** (`--remuestreo imagenes`). Ojo: si las imágenes de un mismo grupo no son '
                     'independientes, los intervalos salen demasiado estrechos.\n')
        L.append(f'B = {boot["B"]} remuestreos con reposición, semilla del generador fija '
                 f'({ctx["args"].semilla_bootstrap}); mismos índices en todas las semillas y modelos. AP recalculado con COCO '
                 f'(pycocotools, IoU 0,5:0,95, hasta 100 cajas por imagen) sobre las predicciones guardadas; tiempo de cálculo '
                 f'{boot["segundos"]:.0f} s con {ctx["args"].procesos} proceso(s).\n')
        L.append('**Método de combinación entre semillas.** En cada remuestreo b se promedian las diferencias de las S semillas, '
                 '`D_b = media_s(M_a,s,b − M_b,s,b)`, y el IC 95 % es el percentil 2,5–97,5 de las B diferencias `D_b` (ámbito «combinado»). '
                 'Los índices de imagen son los mismos para todas las semillas porque el test es el mismo conjunto: así, la '
                 'variabilidad por imágenes no se promedia como si fuera independiente entre semillas. Este IC refleja **sólo** la '
                 'incertidumbre por las imágenes del test; la variabilidad de entrenamiento entre semillas está en la sección 4. '
                 'El ámbito «imagenes+semillas» (secundario) sortea además S semillas con reposición en cada remuestreo; con 4 '
                 'semillas es una aproximación gruesa. Los ámbitos `semilla_<S>` son el IC de cada semilla por separado.\n')
        L.append('El mAP50-95 de esta sección es el de COCO sobre las predicciones guardadas; puede diferir en milésimas del de Ultralytics de la sección 2 (distinto emparejamiento).\n')
        for k in ['mAP50-95', 'AP50_chaleco', 'AP50-95_chaleco']:
            L.append(f'#### {ETIQ.get(k, k)}\n')
            filas = []
            for a, b in PARES:
                for amb in ['combinado', 'imagenes+semillas'] + [f'semilla_{s}' for s in boot['semillas']]:
                    r = f[(f.a == a) & (f.b == b) & (f.metrica == k) & (f.ambito == amb)].iloc[0]
                    filas.append([f'{NOMBRE[a]} − {NOMBRE[b]}', amb, num(r.dif_puntual, 4), f'[{num(r.ic95_inf, 4)}, {num(r.ic95_sup, 4)}]',
                                  'excluye 0' if (r.ic95_inf > 0 or r.ic95_sup < 0) else 'incluye 0', num(r.p_dif_mayor_0, 3)])
            L.append(tabla_md(filas, ['par', 'ámbito', 'diferencia (completa)', 'IC 95 %', '0', 'P(dif > 0)']))
            L.append('')
        L.append('![Bootstrap](figuras/fig4_bootstrap_diferencias.png)\n')
    else:
        L.append(f'**No se pudo calcular el bootstrap**: {boot.get("motivo") if boot else "desactivado (--sin-bootstrap)"}.\n')
    L.append('## 6 · Lectura\n')
    if C.fallos:
        L.append('**Las comprobaciones de validez fallaron; esta lectura es provisional y no debe citarse.**\n')
    se_sost, inc, notas = lectura(dif, vict, boot, not C.fallos)
    L.append('**Lo que se sostiene** (signo constante entre semillas y diferencia media mayor que la desviación entre semillas; en las métricas con bootstrap, además, un IC 95 % que no incluye 0):\n')
    L.extend([f'- {x}' for x in se_sost] or ['- Ninguna comparación cumple las tres condiciones a la vez.'])
    L.append('\n**Lo que no se sostiene o queda incierto:**\n')
    L.extend([f'- {x}' for x in inc] or ['- Nada que añadir.'])
    L.append('\n**Reparto del primer puesto por semilla:**\n')
    L.extend([f'- {x}' for x in notas])
    L.append('\n**Cautelas.** Con ' + str(n) + ' semillas, la desviación estándar entre semillas es una estimación gruesa (n − 1 = ' + str(max(n - 1, 0)) +
             ' grados de libertad) y el mínimo-máximo muestra todo el rango observado. Los IC bootstrap sólo recogen el muestreo del '
             'test, no la variabilidad del entrenamiento. Se remuestrean grupos de imágenes (misma escena o copias) cuando se usa '
             '`--remuestreo grupos`; aun así, fotos distintas de una misma sesión pueden caer en grupos distintos (ver '
             '`08_sensibilidad_similitud.py`). '
             'La clase chaleco es minoritaria (pocas instancias en test), de modo que sus métricas son más inestables. '
             'Las comparaciones se hacen sobre muchas métricas y no se corrigen por comparaciones múltiples: una diferencia aislada '
             'debe leerse con prudencia.\n')
    L.append('## 7 · Archivos\n')
    L.append('`comprobaciones.csv`, `metricas_por_semilla.csv`, `tabla_por_modelo.csv`, `tabla_por_modelo.md`, `orden_por_semilla.csv`, '
             '`diferencias_pareadas.csv`, `bootstrap_pareado.csv`, `bootstrap_replicas.npz` (diferencias por remuestreo y semilla), `figuras/`.\n')
    ruta.write_text('\n'.join(L), encoding='utf-8')


# ═══════════════════════════════════════════════════════════════════════════════════════════════
#  Programa principal
# ═══════════════════════════════════════════════════════════════════════════════════════════════
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--entrada', default=str(AQUI / 'resultados_semillas'), help='carpeta con una subcarpeta por semilla')
    ap.add_argument('--salida', default=None, help='por defecto <entrada>/agregado')
    ap.add_argument('--dataset', default=str(AQUI / 'dataset_unificado'), help='dataset con <split>/images y <split>/labels')
    ap.add_argument('--semillas', type=int, nargs='+', default=SEMILLAS_ESPERADAS, help='semillas esperadas')
    ap.add_argument('--bootstrap', type=int, default=1000, help='B: remuestreos del bootstrap (por defecto 1000)')
    ap.add_argument('--semilla-bootstrap', type=int, default=20260101, help='semilla del generador del bootstrap')
    ap.add_argument('--procesos', type=int, default=2, help='procesos para el bootstrap (como mucho 2 en esta máquina)')
    ap.add_argument('--remuestreo', choices=('grupos', 'imagenes'), default='grupos',
                    help='unidad del bootstrap: grupos completos (por defecto) o imágenes sueltas')
    ap.add_argument('--grupos', default=str(AQUI / 'particiones_grupos' / 'grupos.csv'),
                    help='CSV con archivo,grupo (salida de 04b_particion_por_grupos.py)')
    ap.add_argument('--sin-bootstrap', action='store_true')
    ap.add_argument('--sin-verificar', action='store_true', help='omite la comprobación con imágenes duplicadas (pycocotools)')
    args = ap.parse_args(argv)
    t_ini = time.time()
    log = lambda *a: print(*a, flush=True)

    entrada = Path(args.entrada)
    salida = Path(args.salida) if args.salida else entrada / 'agregado'
    (salida / 'figuras').mkdir(parents=True, exist_ok=True)
    semillas, avisos_lectura = descubrir(entrada)
    if not semillas:
        sys.exit(f'No hay ningún resultados_semilla_<S>.json bajo {entrada}')
    orden_sem = sorted(semillas, key=lambda x: (args.semillas.index(x) if x in args.semillas else 99, x))
    log(f'Semillas encontradas: {orden_sem}')
    df = tabla_por_semilla(semillas)
    if df.empty:
        log('Ninguna semilla tiene modelos evaluados.')
    C = comprobar_validez(semillas, df, args.semillas, avisos_lectura)

    boot = None
    if not args.sin_bootstrap and not df.empty:
        log(f'Bootstrap: B = {args.bootstrap}, {args.procesos} proceso(s)…')
        boot = bootstrap_pareado(semillas, df, args, C, log)
        log(f'Bootstrap: {"listo en %.0f s" % boot["segundos"] if boot["ok"] else "NO calculado: " + str(boot["motivo"])}')
    elif not args.sin_bootstrap:
        boot = {'ok': False, 'motivo': 'no hay modelos evaluados'}

    if C.fallos:
        barra = '#' * 100
        print(f'\n{barra}\n!!!  ATENCIÓN: FALLAN {len(C.fallos)} COMPROBACIÓN(ES) DE VALIDEZ: ESTE AGREGADO NO ES UTILIZABLE  !!!\n{barra}', file=sys.stderr)
        for f in C.fallos:
            print(f'  FALLA · {f["comprobacion"]}: {f["detalle"]}', file=sys.stderr)
        print(barra + '\n', file=sys.stderr)
    for f in C.avisos:
        log(f'  aviso · {f["comprobacion"]}: {str(f["detalle"])[:200]}')

    # Salidas tabulares
    C.df().to_csv(salida / 'comprobaciones.csv', index=False)
    if not df.empty:
        df.to_csv(salida / 'metricas_por_semilla.csv', index=False)
        largo = tabla_largo(df)
        largo.to_csv(salida / 'tabla_por_modelo.csv', index=False)
        (salida / 'tabla_por_modelo.md').write_text(tabla_md_por_modelo(largo, len(semillas)) + '\n', encoding='utf-8')
        ordenes, vict = orden_por_semilla(df)
        ordenes.to_csv(salida / 'orden_por_semilla.csv', index=False)
        vict.to_csv(salida / 'orden_por_semilla_victorias.csv', index=False)
        dif = diferencias_pareadas(df)
        dif.to_csv(salida / 'diferencias_pareadas.csv', index=False)
        figuras(df, salida / 'figuras')
        if boot and boot.get('ok'):
            boot['filas'].to_csv(salida / 'bootstrap_pareado.csv', index=False)
            np.savez_compressed(salida / 'bootstrap_replicas.npz', semillas=np.array(boot['semillas']),
                                **{f'{k}__{par}': v for k, d in boot['diffs'].items() for par, v in d.items()})
            figura_bootstrap(boot, salida / 'figuras')
        escribir_informe(salida / 'INFORME_AGREGADO.md', dict(C=C, semillas=semillas, df=df, largo=largo, ordenes=ordenes, vict=vict,
                                                              dif=dif, boot=boot, orden_sem=orden_sem, args=args))
    else:
        (salida / 'INFORME_AGREGADO.md').write_text(
            '# Informe agregado\n\n> ## ADVERTENCIA: no hay modelos evaluados\n\n' +
            tabla_md([[f['comprobacion'], f['resultado'], str(f['detalle'])] for f in C.filas], ['comprobación', 'resultado', 'detalle']) + '\n',
            encoding='utf-8')
    log(f'Escrito en {salida} ({time.time() - t_ini:.0f} s). Comprobaciones: {len(C.fallos)} fallo(s), {len(C.avisos)} aviso(s).')
    return 1 if C.fallos else 0


if __name__ == '__main__':
    sys.exit(main())
