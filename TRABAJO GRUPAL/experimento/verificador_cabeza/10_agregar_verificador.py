#!/usr/bin/env python3
"""
Agrega los resultados del verificador de las cuatro semillas → INFORME_VERIFICADOR.md + agregado.json.

Entrada: ../resultados_verificador/semilla_<S>/resultados_verificador_s<S>.json y e2_filas_s<S>.csv,
descargados con  kaggle kernels output agajarnold/epp-verificador-s<S> -p ../resultados_verificador/semilla_<S>

Tres condiciones, siempre las mismas:
  sin   = detector del paper tal cual (reproduce el paper; assert en cada kernel)
  con   = detector + verificador con θ elegido en validación (coste fijado: perder <= 1 % de cascos de val)
  alto  = línea base barata: subir el τ del casco hasta perder en validación lo mismo que el verificador

Qué reporta (todas las cifras para el paper y las láminas salen de aquí):
  - datos por clase, θ y τ alto; matriz, P/R/F1 por clase, macro-F1, exactitud y la de la clase mayoritaria;
  - E1: media ± sd entre semillas, y la diferencia pareada por semilla (con − sin, con − alto) con su
    mínimo y máximo y en cuántas semillas mantiene el signo; AP por tamaño y MAE del conteo;
  - E2 (SH17): IC 95 % de las diferencias por bootstrap que remuestrea GRUPOS de SH17 (B = 1000), con los mismos
    índices en las cuatro semillas; la cifra es la media de las semillas en cada réplica.
"""
import csv, json, sys
from collections import Counter
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI.parent / 'resultados_verificador'
SEMILLAS = (42, 7, 123, 2026)
B = 1000
CONDS = {'sin': 'sin_verificador', 'con': 'con_verificador', 'alto': 'umbral_alto'}

R = {}
for s in SEMILLAS:
    f = DIR / f'semilla_{s}' / f'resultados_verificador_s{s}.json'
    if f.is_file():
        R[s] = json.loads(f.read_text())
if not R:
    sys.exit(f'No hay resultados en {DIR}')
faltan = [s for s in SEMILLAS if s not in R]
RAPIDA = any(r['prueba_rapida'] for r in R.values())
assert not RAPIDA or len(sys.argv) > 1, 'Hay corridas de PRUEBA_RAPIDA en la carpeta oficial'
S = sorted(R)


def coma(t):
    return t.replace('.', ',')


def ms(v):
    v = np.array([x for x in v if x is not None], float)
    return (v.mean(), v.std(ddof=1) if len(v) > 1 else 0.0) if len(v) else (np.nan, np.nan)


def f3(v):
    m, d = ms(v)
    return coma(f'{m:.3f} ± {d:.3f}')


def fent(v):
    m, d = ms(v)
    return coma(f'{m:.0f} ± {d:.0f}')


def fdif(a, b, ent=False):
    """b − a por semilla: media ± sd [mín; máx] y signo."""
    d = np.array(b, float) - np.array(a, float)
    m, sd = ms(d)
    sg = f'{int((d > 0).sum())}↑ {int((d < 0).sum())}↓ de {len(d)}'
    fmt = '{:+.0f}' if ent else '{:+.3f}'
    return coma(f'{fmt.format(m)} ± {sd:.{0 if ent else 3}f} [{fmt.format(d.min())}; {fmt.format(d.max())}]'), sg


def get(r, *ruta):
    for k in ruta:
        if r is None:
            return None
        r = r[k]
    return r


AGG = {'semillas': S, 'prueba_rapida': RAPIDA,
       'umbral': {s: {'tau_F2': R[s]['detector']['tau_F2'], **{k: R[s]['umbral'][k] for k in
                                                               ('theta', 'tau_alto', 'theta_clasico') if k in R[s]['umbral']}}
                  for s in S},
       'datos': {s: R[s]['datos'] for s in S},
       'imagenes': {'E1': R[S[0]]['E1_prueba_grupos']['imagenes'],
                    'E1_anotacion_completa': R[S[0]]['E1_prueba_grupos']['imagenes_anotacion_completa'],
                    'E2': R[S[0]]['E2_sh17']['imagenes']},
       'entorno': {s: R[s]['entorno'] for s in S}}
# Las cuatro semillas deben correr en el mismo hardware (todas GPU o todas CPU): no se mezclan.
_hw = {R[s]['entorno'].get('gpu') for s in S}
assert RAPIDA or len(_hw) == 1, f'semillas en hardware distinto: {_hw}'
AGG['hardware'] = _hw.pop() or 'CPU'


def exactitud_siempre_casco(m):
    """Exactitud de la clase mayoritaria del entrenamiento («casco», 3 : 1), que es no descartar nada = el
    detector solo. No se usa m['exactitud_mayoritaria'] (fracción de la clase más frecuente de cada conjunto:
    en la prueba de SH17 es «sin casco», otra regla)."""
    return m['por_clase']['casco']['n'] / m['n']


def macro_f1_mayoritaria(m):
    """Macro-F1 de decir siempre «casco»: F1 casco = 2p/(1+p) con p = fracción de cascos; F1 sin_casco = 0."""
    p = m['por_clase']['casco']['n'] / m['n']
    return (2 * p / (1 + p)) / 2
L = ['# Verificador de cabeza · resultados de las semillas ' + ', '.join(map(str, S)), '']
if RAPIDA:
    L += ['> **PRUEBA RÁPIDA** (submuestra, 2 épocas): solo para comprobar el código. No citar.', '']
if faltan:
    L += [f'> **Incompleto:** faltan las semillas {faltan}.', '']
L += ['Generado por `10_agregar_verificador.py`. Media ± sd entre semillas. Condiciones: **sin** = detector '
      'del paper; **con** = detector + verificador (θ en validación); **alto** = subir τ del casco hasta '
      'perder en validación lo mismo que el verificador. «Δ» = diferencia por semilla: media ± sd [mín; máx].', '']

# ── Datos por clase ───────────────────────────────────────────────────────────────────────────────
L += ['## Datos del verificador (recortes por clase)', '',
      '| semilla | train casco | train sin_casco | razón train | val casco | val sin_casco | razón val |',
      '|---|---|---|---|---|---|---|']
for s in S:
    d = R[s]['datos']
    L.append(coma(f"| {s} | {d['train']['casco']} | {d['train']['sin_casco']} | {d['train']['razon_casco_sin_casco']:.1f}:1 "
                  f"| {d['val']['casco']} | {d['val']['sin_casco']} | {d['val']['razon_casco_sin_casco']:.1f}:1 |"))
L += ['', 'Detalle por fuente y tipo (semilla ' + str(S[0]) + '): ' +
      ', '.join(f'{k} = {v}' for k, v in sorted(R[S[0]]['datos']['por_split_clase_fuente_tipo'].items())), '']

# ── Umbrales y clasificación ──────────────────────────────────────────────────────────────────────
L += ['## Umbrales (elegidos en validación)', '',
      '| semilla | τ F2 | θ | pérdida val (verificador) | τ alto | θ clásico | cascos val / sin_casco val |',
      '|---|---|---|---|---|---|---|']
for s in S:
    u = R[s]['umbral']
    L.append(coma(f"| {s} | {R[s]['detector']['tau_F2']:.3f} | {u['theta']:.4f} | "
                  f"{u['verificador_val']['matriz'][0][1] / max(u['val_cascos'], 1):.4f} | {u['tau_alto']:.3f} | "
                  f"{u.get('theta_clasico', float('nan')):.4f} | "
                  f"{u['val_cascos']} / {u['val_sin_casco']} |"))
L.append('')


def tabla_cls(titulo, ruta):
    out = [f'### {titulo}', '',
           '| método | exactitud | exactitud «siempre casco» | macro-F1 | macro-F1 «siempre casco» | P casco | R casco | P sin_casco | R sin_casco | n |',
           '|---|---|---|---|---|---|---|---|---|---|']
    for nombre, k in (('verificador', 'verificador'), ('subir τ (alto)', 'umbral_alto'),
                      ('HOG + reg. logística (clásica)', 'clasico')):
        M = [get(R[s], *ruta[k]) if ruta[k][-1] in get(R[s], *ruta[k][:-1]) else None for s in S]
        if any(m is None for m in M):
            continue
        col = lambda f: f3([f(m) for m in M])
        out.append(f"| {nombre} | {col(lambda m: m['exactitud'])} | {col(exactitud_siempre_casco)} | "
                   f"{col(lambda m: m['macro_F1'])} | {col(macro_f1_mayoritaria)} | {col(lambda m: m['por_clase']['casco']['P'])} | "
                   f"{col(lambda m: m['por_clase']['casco']['R'])} | {col(lambda m: m['por_clase']['sin_casco']['P'])} | "
                   f"{col(lambda m: m['por_clase']['sin_casco']['R'])} | {M[0]['n']} |")
        AGG[f'clasificacion/{titulo}/{nombre}'] = M
    Ms = np.sum([get(R[s], *ruta['verificador'])['matriz'] for s in S], 0)
    out += ['', f'Matriz del verificador, suma de las {len(S)} semillas (filas = real, columnas = predicho):', '',
            '| | pred. casco | pred. sin_casco |', '|---|---|---|',
            f'| real casco | {Ms[0][0]} | {Ms[0][1]} |', f'| real sin_casco | {Ms[1][0]} | {Ms[1][1]} |', '']
    return out


L += ['## Clasificación de candidatos (con τ de F2)', '',
      'Cada candidato «casco» del detector con conf >= τ y etiqueta conocida. «Siempre casco» = la clase '
      'mayoritaria del entrenamiento: es lo que hace el detector sin verificador. Las tres reglas de descarte usan el mismo '
      'coste fijado en validación; la clásica es HOG + regresión logística sobre los mismos recortes.', '']
L += tabla_cls('Validación', {'verificador': ('umbral', 'verificador_val'), 'umbral_alto': ('umbral', 'umbral_alto_val'),
                             'clasico': ('umbral', 'clasico_val')})
L += tabla_cls('Prueba SH17 (grupos no vistos)',
               {'verificador': ('E2_sh17', 'clasificacion_candidatos_tau_F2', 'verificador'),
                'umbral_alto': ('E2_sh17', 'clasificacion_candidatos_tau_F2', 'umbral_alto'),
                'clasico': ('E2_sh17', 'clasificacion_candidatos_tau_F2', 'clasico')})

# ── E1 ────────────────────────────────────────────────────────────────────────────────────────────
E1 = {s: R[s]['E1_prueba_grupos'] for s in S}
L += [f"## E1 · Prueba por grupos del corpus ({E1[S[0]]['imagenes']} imágenes), τ de F2", '',
      'La condición «sin» reproduce exactamente las cifras del paper (TP/FP/FN, conteo y AP por tamaño: '
      'assert en cada kernel). Sin etiqueta de cabeza descubierta en el corpus, E1 mide el **coste** del '
      'verificador (cascos reales perdidos) más que su beneficio.', '',
      '| métrica | sin | con | alto | Δ con − sin | signo | Δ con − alto | signo |', '|---|---|---|---|---|---|---|---|']
METRICAS = [
    ('P casco', ('tau_F2', 'por_clase', 'casco', 'P')), ('R casco', ('tau_F2', 'por_clase', 'casco', 'R')),
    ('F1 casco', ('tau_F2', 'por_clase', 'casco', 'F1')), ('F2 casco', ('tau_F2', 'por_clase', 'casco', 'F2')),
    ('TP casco', ('tau_F2', 'por_clase', 'casco', 'TP')), ('FP casco', ('tau_F2', 'por_clase', 'casco', 'FP')),
    ('FN casco', ('tau_F2', 'por_clase', 'casco', 'FN')),
    ('R chaleco (control)', ('tau_F2', 'por_clase', 'chaleco', 'R')),
    ('macro-F1', ('tau_F2', 'macro', 'F1')),
    ('F2 casco · τ = 0,25', ('tau_0_25', 'por_clase', 'casco', 'F2')),
    ('MAE conteo casco', ('conteo_tau_F2', 'casco', 'MAE')),
    ('sesgo conteo casco', ('conteo_tau_F2', 'casco', 'sesgo')),
    ('MAE conteo casco · τ = 0,25', ('conteo_tau_0_25', 'casco', 'MAE')),
    ('P casco · anotación completa', ('anotacion_completa', 'tau_F2', 'por_clase', 'casco', 'P')),
    ('R casco · anotación completa', ('anotacion_completa', 'tau_F2', 'por_clase', 'casco', 'R')),
    ('MAE conteo casco · anotación completa', ('anotacion_completa', 'conteo_tau_F2', 'casco', 'MAE')),
]
for nombre, ruta in METRICAS:
    v = {c: [get(E1[s][CONDS[c]], *ruta) for s in S] for c in CONDS}
    ent = nombre.startswith(('TP', 'FP', 'FN'))
    fm = fent if ent else f3
    d1, s1 = fdif(v['sin'], v['con'], ent)
    d2, s2 = fdif(v['alto'], v['con'], ent)
    L.append(f"| {nombre} | {fm(v['sin'])} | {fm(v['con'])} | {fm(v['alto'])} | {d1} | {s1} | {d2} | {s2} |")
    AGG[f'E1/{nombre}'] = v
L += ['', '### AP (pycocotools, maxDets 100) por clase y tamaño COCO', '',
      '| clase | tamaño | AP50-95 sin | AP50-95 con | Δ | AP50 sin | AP50 con | Δ |', '|---|---|---|---|---|---|---|---|']
for cl in ('casco', 'chaleco'):
    for tam in ('all', 'small', 'medium', 'large'):
        a = {c: [get(E1[s][CONDS[c]], 'ap', cl, tam, 'AP50-95') for s in S] for c in ('sin', 'con')}
        b = {c: [get(E1[s][CONDS[c]], 'ap', cl, tam, 'AP50') for s in S] for c in ('sin', 'con')}
        L.append(f"| {cl} | {tam} | {f3(a['sin'])} | {f3(a['con'])} | {fdif(a['sin'], a['con'])[0]} | "
                 f"{f3(b['sin'])} | {f3(b['con'])} | {fdif(b['sin'], b['con'])[0]} |")
        AGG[f'E1/AP/{cl}/{tam}'] = {'AP50-95': a, 'AP50': b}
L.append('')

# ── E2 con bootstrap por grupos ───────────────────────────────────────────────────────────────────
L += ['## E2 · Prueba de SH17 (grupos no vistos por ningún modelo), τ de F2', '',
      '«Cabezas tomadas por casco»: cabezas sin casco con el centro de un casco predicho dentro. '
      '«Exhaustividad del casco»: cascos anotados con un casco predicho a IoU >= 0,3. '
      'IC 95 %: bootstrap que remuestrea grupos completos de SH17 (grupos_sh17.csv), B = 1000, mismos índices '
      'en todas las semillas.', '',
      '| métrica | alto de cabeza a 640 px | n | sin | con | alto | Δ con − sin [IC 95 %] | Δ con − alto [IC 95 %] |',
      '|---|---|---|---|---|---|---|---|']
filas = {s: list(csv.DictReader(open(DIR / f'semilla_{s}' / f'e2_filas_s{s}.csv'))) for s in S}
GRUPO = {f['imagen']: f['grupo'] for f in csv.DictReader(open(AQUI / 'grupos_sh17.csv'))}
imgs = sorted({GRUPO[f['imagen']] for s in S for f in filas[s]})          # unidades del bootstrap: grupos
_pos = {g: i for i, g in enumerate(imgs)}
idx_img = {f['imagen']: _pos[GRUPO[f['imagen']]] for s in S for f in filas[s]}
AGG['E2_grupos_bootstrap'] = len(imgs)
rng = np.random.default_rng(0)
peso = np.stack([np.bincount(r, minlength=len(imgs)) for r in rng.integers(0, len(imgs), size=(B, len(imgs)))])
TAMS = [('todas', 0, 1e9), ('<32', 0, 32), ('32-96', 32, 96), ('>=96', 96, 1e9)]
for tipo, nombre in (('cabeza_descubierta', 'cabezas tomadas por casco'), ('casco', 'exhaustividad del casco')):
    for t, lo, hi in TAMS:
        tasas = {c: [] for c in CONDS}
        boot = {c: np.zeros(B) for c in CONDS}
        n = 0
        for s in S:
            tau = R[s]['detector']['tau_F2']
            for c, cond in CONDS.items():
                sel = [f for f in filas[s] if f['cond'] == cond and abs(float(f['tau']) - tau) < 1e-9
                       and f['tipo'] == tipo and lo <= float(f['alto640']) < hi]
                n = len(sel)
                if not sel:
                    continue
                ev = np.zeros(len(imgs)); tot = np.zeros(len(imgs))
                for f in sel:
                    i = idx_img[f['imagen']]; tot[i] += 1; ev[i] += f['evento'] == 'True'
                tasas[c].append(ev.sum() / tot.sum())
                boot[c] += (peso @ ev) / np.maximum(peso @ tot, 1) / len(S)
        if not tasas['sin']:
            continue
        txt = []
        for a, b in (('sin', 'con'), ('alto', 'con')):
            lo95, hi95 = np.percentile(boot[b] - boot[a], [2.5, 97.5])
            dm = np.mean(tasas[b]) - np.mean(tasas[a])
            txt.append(coma(f'{dm:+.3f} [{lo95:+.3f}; {hi95:+.3f}]'))
            AGG[f'E2/{nombre}/{t}/{b}-{a}'] = {'dif_media': dm, 'ic95': [lo95, hi95]}
        L.append(f"| {nombre} | {t} | {n} | {f3(tasas['sin'])} | {f3(tasas['con'])} | {f3(tasas['alto'])} | "
                 f"{txt[0]} | {txt[1]} |")
        AGG[f'E2/{nombre}/{t}'] = {'n': n, **tasas}
L += ['', 'Figuras por semilla en `semilla_<S>/figuras/`: compromiso pérdida ↔ rechazo en validación '
      '(verificador vs subir τ), curva de θ, y mosaicos de peores casos en la prueba de SH17.', '']

# ── E3 ────────────────────────────────────────────────────────────────────────────────────────────
E3F = DIR / 'externo' / 'e3_filas.csv'          # 16_evaluar_externo.py: verificadores YA entrenados, sin reentrenar
if E3F.is_file():
    filas3 = list(csv.DictReader(open(E3F)))
    E3J = json.loads((DIR / 'externo' / 'e3_semillas.json').read_text())
    assert sorted(int(x) for x in E3J['semillas']) == sorted(S), E3J['semillas'].keys()
    for s in S:      # θ, τ y pesos: los mismos de cada semilla (16 los lee de sus salidas)
        assert {f['semilla'] for f in filas3 if int(f['semilla']) == s}, s
    fotos3 = sorted({f['archivo'] for f in filas3})
    _p3 = {a: i for i, a in enumerate(fotos3)}
    AGG['E3_fotos'] = len(fotos3)
    AGG['E3_fuga_corpus'] = E3J.get('fuga_corpus')
    REV = json.loads((DIR / 'externo' / 'fuga_revisada.json').read_text())['revisadas']   # revisión a ojo de cada marca
    assert {f['archivo'] for f in E3J['fuga_corpus']} == set(REV), 'hay marcas de fuga sin revisar'
    assert not any(v['copia'] for v in REV.values()), 'hay copias del corpus en el desafío'
    AGG['E3_fuga_marcas_revisadas'] = len(REV)
    # Descripción del conjunto (desafio.csv, labels/, correcciones_resumen.csv, verificacion_humana/acuerdo.json)
    DES = AQUI.parent / 'desafio'
    filas_des = list(csv.DictReader(open(DES / 'desafio.csv')))
    assert sorted(f['archivo'] for f in filas_des) == fotos3, 'desafio.csv no coincide con las fotos evaluadas'
    cajas = Counter(l.split()[0] for f in filas_des
                    for l in open(DES / 'labels' / (f['archivo'][:-4] + '.txt')) if l.strip())
    corr = [r for r in csv.DictReader(open(DES / 'correcciones_resumen.csv'))]
    lic = Counter(r['licencia'] for r in csv.DictReader(open(DES / 'creditos.csv')) if r['archivo'] in set(fotos3))
    AGG['E3_conjunto'] = {
        'fotos_por_escenario': Counter(f['escenario'] for f in filas_des),
        'fotos_con_chaleco': sum(f['chaleco'] == 'si' for f in filas_des),
        'fotos_por_encuadre': Counter(f['encuadre'] for f in filas_des),
        'cajas': {'casco': cajas['0'], 'chaleco': cajas['1'], 'cabeza_descubierta': cajas['2']},
        'propuestas': sum(int(r['propuestas']) for r in corr), 'borradas': sum(int(r['borradas']) for r in corr),
        'cambiadas': sum(int(r['cambiadas']) for r in corr), 'anadidas': sum(int(r['anadidas']) for r in corr),
        'descartadas': sum(bool(json.loads(j.read_text()).get('descartar')) for j in (DES / 'correcciones').glob('d*.json')),
        'umbral_cerca': float(__import__('re').search(r'^CERCA = ([\d.]+)', (AQUI / '15_cerrar_desafio.py').read_text(), 8)[1]),
        'licencias': lic, 'verificacion_humana': json.loads((DES / 'verificacion_humana' / 'acuerdo.json').read_text())}
    assert sum(AGG['E3_conjunto']['cajas'].values()) == sum(int(r['final']) for r in corr if r['archivo'] in set(fotos3))
    rng3 = np.random.default_rng(0)
    peso3 = np.stack([np.bincount(r, minlength=len(fotos3)) for r in rng3.integers(0, len(fotos3), size=(B, len(fotos3)))])
    L += ['## E3 · Conjunto de desafío (fotos de Wikimedia, anotación cerrada; verificadores sin reentrenar)', '',
          f'{len(fotos3)} fotos. «Cabezas tomadas por casco»: cabezas descubiertas con el centro de un casco predicho '
          '(conf >= τ de F2) dentro. Cascos y chalecos detectados: IoU >= 0,5. IC 95 %: bootstrap por FOTO, B = 1000, '
          'mismos índices en todas las semillas.', '',
          '| métrica | subconjunto | n | sin | con | alto | Δ con − sin [IC 95 %] | Δ con − alto [IC 95 %] |',
          '|---|---|---|---|---|---|---|---|']
    SUB = [('todas', lambda f: True)] + [(e, (lambda e: lambda f: f['escenario'] == e)(e))
                                       for e in ('calvo', 'cabello', 'gorra', 'sombrero', 'casco')] + \
          [(f'encuadre {e}', (lambda e: lambda f: f['encuadre'] == e)(e)) for e in ('cerca', 'lejos')]
    for tipo, nombre in (('cabeza_tomada_por_casco', 'cabezas tomadas por casco'), ('casco_detectado', 'cascos detectados'),
                         ('chaleco_detectado', 'chalecos detectados'),
                         ('foto_sin_chaleco_con_chaleco_predicho', 'fotos sin chaleco con chaleco predicho')):
        for sub, cond_sub in SUB:
            tasas = {c: [] for c in CONDS}; boot = {c: np.zeros(B) for c in CONDS}; n = 0
            for s in S:
                for c, cond in CONDS.items():
                    sel = [f for f in filas3 if int(f['semilla']) == s and f['cond'] == cond and f['tipo'] == tipo
                           and cond_sub(f)]
                    n = len(sel)
                    if not sel:
                        continue
                    ev = np.zeros(len(fotos3)); tot = np.zeros(len(fotos3))
                    for f in sel:
                        i = _p3[f['archivo']]; tot[i] += 1; ev[i] += f['evento'] == 'True'
                    tasas[c].append(ev.sum() / tot.sum())
                    boot[c] += (peso3 @ ev) / np.maximum(peso3 @ tot, 1) / len(S)
            if not tasas['sin'] or len(tasas['sin']) != len(S):
                continue
            txt = []
            for a, b in (('sin', 'con'), ('alto', 'con')):
                lo95, hi95 = np.percentile(boot[b] - boot[a], [2.5, 97.5])
                dm = np.mean(tasas[b]) - np.mean(tasas[a])
                txt.append(coma(f'{dm:+.3f} [{lo95:+.3f}; {hi95:+.3f}]'))
                AGG[f'E3/{nombre}/{sub}/{b}-{a}'] = {'dif_media': dm, 'ic95': [lo95, hi95]}
            L.append(f"| {nombre} | {sub} | {n} | {f3(tasas['sin'])} | {f3(tasas['con'])} | {f3(tasas['alto'])} | "
                     f"{txt[0]} | {txt[1]} |")
            AGG[f'E3/{nombre}/{sub}'] = {'n': n, **tasas}
    L.append('')
else:
    L += ['## E3 · Conjunto de desafío', '', 'Pendiente: falta resultados_verificador/externo/e3_filas.csv.', '']

(DIR / 'INFORME_VERIFICADOR.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
(DIR / 'agregado.json').write_text(json.dumps(AGG, indent=1, ensure_ascii=False, default=float))
print('\n'.join(L))
