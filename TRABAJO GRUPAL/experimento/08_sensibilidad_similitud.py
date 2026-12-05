"""Análisis de sensibilidad: ¿se mantiene el orden de los modelos en las imágenes de test que menos se parecen a train?

Por qué: la partición por grupos (04b) separa copias y escenas conectadas, pero la verificación independiente con
DINOv2 encontró que una parte pequeña del test todavía se parece mucho a alguna imagen de train/val (copias muy
aumentadas o la misma sesión de fotos). Si la ventaja de un modelo viniera de «recordar» esas escenas, debería
encogerse o desaparecer en el test lejano. Este análisis es post hoc: no reentrena nada, sólo vuelve a puntuar las
predicciones guardadas de cada semilla sobre subconjuntos del mismo test.

Entrada:
  - resultados_semillas/semilla_<S>/ (salida de `kaggle kernels output`, igual que 06_agregar_semillas.py)
  - evaluacion_fuga/similitud_dinov2_test.csv: para cada imagen de test, la similitud coseno máxima (DINOv2 ViT-S/14,
    con volteo) con cualquier imagen de train+val de la partición por grupos.

Subconjuntos (cortes configurables con --cortes):
  - completo; bandas de similitud [0, c1), [c1, c2), …, [ck, 1]
  - «lejano» = similitud < --corte-lejano (por defecto 0,75: por debajo de la mediana de 0,88 entre parejas train–train
    y por debajo del valor a partir del cual los mosaicos de la verificación mostraban la misma escena)

Salidas (en --salida, por defecto <entrada>/sensibilidad):
  metricas_por_subconjunto.csv  (semilla, modelo, subconjunto, n imágenes, instancias, AP por clase y mAP)
  INFORME_SENSIBILIDAD.md       (media ± sd entre semillas, diferencias pareadas, IC bootstrap en el test lejano)
  sensibilidad_bandas.png

Uso (en la laptop, con memoria limitada):
  systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0 \\
      ~/.cache/epp_vc/venv/bin/python experimento/08_sensibilidad_similitud.py [--bootstrap 1000]
"""
import argparse
import csv
import datetime
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('agregador', AQUI / '06_agregar_semillas.py')
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

MODELOS, NOMBRE, CLASES, PARES, COLOR = A.MODELOS, A.NOMBRE, A.CLASES, A.PARES, A.COLOR
def sg(x, d=3):
    """Número con signo y coma decimal."""
    return f'{x:+.{d}f}'.replace('.', ',')


METRICAS = ['mAP50-95', 'mAP50', 'AP50-95_casco', 'AP50-95_chaleco', 'AP50_casco', 'AP50_chaleco']


def metricas(ap):
    """ap (..., 2, N_IOU) -> dict con las métricas de METRICAS."""
    m = A.metricas_boot(ap)
    m['mAP50'] = np.nanmean(ap[..., :, 0], axis=-1)
    return m


def leer_similitud(ruta):
    with open(ruta, newline='', encoding='utf-8') as f:
        return {r['imagen']: float(r['sim_max_dinov2']) for r in csv.DictReader(f)}


def subconjuntos(sim, cortes, corte_lejano):
    """[(nombre, máscara bool)] en el orden del informe."""
    bordes = [0.0] + list(cortes) + [1.0 + 1e-9]
    out = [('completo', np.ones(len(sim), dtype=bool)),
            (f'lejano (<{corte_lejano:.2f})', sim < corte_lejano),
            (f'cercano (≥{corte_lejano:.2f})', sim >= corte_lejano)]
    for a, b in zip(bordes[:-1], bordes[1:]):
        out.append((f'banda [{a:.2f}, {min(b, 1.0):.2f}{"]" if b > 1 else ")"}', (sim >= a) & (sim < b)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--entrada', default=str(AQUI / 'resultados_semillas'))
    ap.add_argument('--salida', default=None, help='por defecto <entrada>/sensibilidad')
    ap.add_argument('--dataset', default=str(AQUI / 'dataset_unificado'))
    ap.add_argument('--similitud', default=str(AQUI / 'evaluacion_fuga' / 'similitud_dinov2_test.csv'))
    ap.add_argument('--cortes', type=float, nargs='+', default=[0.65, 0.75, 0.85])
    ap.add_argument('--corte-lejano', type=float, default=0.75)
    ap.add_argument('--bootstrap', type=int, default=1000)
    ap.add_argument('--semilla-bootstrap', type=int, default=20260102)
    ap.add_argument('--remuestreo', choices=('grupos', 'imagenes'), default='grupos',
                    help='unidad del bootstrap: grupos completos (por defecto) o imágenes sueltas')
    ap.add_argument('--grupos', default=str(AQUI / 'particiones_grupos' / 'grupos.csv'))
    args = ap.parse_args(argv)
    entrada = Path(args.entrada)
    salida = Path(args.salida) if args.salida else entrada / 'sensibilidad'
    salida.mkdir(parents=True, exist_ok=True)
    t_ini = time.time()
    log = lambda m: print(f'[{time.time() - t_ini:6.0f} s] {m}', flush=True)

    semillas, avisos = A.descubrir(entrada)
    for a in avisos:
        log('aviso: ' + a)
    if not semillas:
        sys.exit(f'No hay resultados_semilla_*.json en {entrada}')
    sem = sorted(semillas, key=lambda x: (A.SEMILLAS_ESPERADAS.index(x) if x in A.SEMILLAS_ESPERADAS else 99, x))

    # Lista de test (la misma en todas las semillas) y similitud de cada imagen
    dataset = Path(args.dataset)
    nombres_ref, rutas_ref = None, None
    for s in sem:
        rutas, origen = A.lista_test(semillas[s], dataset, semillas[s]['datos']['datos']['sha1_listas']['test'])
        if rutas is None:
            sys.exit(f'semilla {s}: {origen}')
        nombres = [r.name for r in rutas]
        if nombres_ref is None:
            nombres_ref, rutas_ref = nombres, rutas
        elif nombres != nombres_ref:
            sys.exit(f'la semilla {s} evaluó otra lista de test')
    nombres = nombres_ref
    S = leer_similitud(args.similitud)
    faltan = [n for n in nombres if n not in S]
    if faltan:
        sys.exit(f'{len(faltan)} imágenes de test sin similitud DINOv2 (¿otra partición?), p. ej. {faltan[0]}')
    sim = np.array([S[n] for n in nombres])
    subs = subconjuntos(sim, args.cortes, args.corte_lejano)
    gts = {r.name: A.leer_gt(r) for r in rutas_ref}
    inst = np.array([[int((gts[n]['cajas'][:, 0] == k).sum()) for k in range(len(CLASES))] for n in nombres])
    log(f'{len(nombres)} imágenes de test; ' + ', '.join(f'{k}: {int(m.sum())}' for k, m in subs))

    # Remuestreos dentro del test lejano (mismos índices para todas las semillas y modelos -> pareado)
    lejano = subs[1][1]
    idx_l = np.flatnonzero(lejano)
    rng = np.random.default_rng(args.semilla_bootstrap)
    if args.remuestreo == 'grupos':
        unidades, sin = A.unidades_de_remuestreo(nombres, A.leer_grupos(args.grupos))
        n_unid = len(set(unidades[idx_l]))
        log(f'bootstrap por grupos: {n_unid} grupos en el test lejano ({sin} imágenes de test sin grupo, cuentan solas)')
    else:
        unidades, n_unid = None, len(idx_l)
    W = A.pesos_bootstrap(args.bootstrap, rng, len(nombres), unidades, idx_l)

    filas, boot = [], {}
    for s in sem:
        for m in MODELOS:
            t0 = time.time()
            p = A.buscar_archivo(semillas[s]['dir'], f'runs/{m}_test/predictions.json.gz') or \
                A.buscar_archivo(semillas[s]['dir'], f'{m}_test/predictions.json.gz')
            if p is None:
                sys.exit(f'falta {m}_test/predictions.json.gz en la semilla {s}')
            preds = A.leer_predicciones_gz(p, nombres)
            coco_gt, coco_dt = A.preparar_coco(nombres, gts, preds)
            cats, _ = A.estructura_ap(coco_gt, coco_dt, len(nombres))
            del preds, coco_gt, coco_dt
            for k, msk in subs:
                mt = metricas(A.ap_tabla(cats, msk.astype(np.int64)))
                filas.append({'semilla': s, 'modelo': m, 'subconjunto': k, 'imagenes': int(msk.sum()),
                              'inst_casco': int(inst[msk, 0].sum()), 'inst_chaleco': int(inst[msk, 1].sum()),
                              **{q: float(mt[q]) for q in METRICAS}})
            apb = np.stack([A.ap_tabla(cats, W[b]) for b in range(args.bootstrap)])
            boot[(s, m)] = {q: v for q, v in metricas(apb).items()}
            log(f'  {NOMBRE[m]} semilla {s}: {time.time() - t0:.0f} s')
    df = pd.DataFrame(filas)
    df.to_csv(salida / 'metricas_por_subconjunto.csv', index=False)

    # ── Tablas
    orden_sub = [k for k, _ in subs]
    L = [f'# Análisis de sensibilidad por similitud con train (DINOv2)\n',
         f'Generado {datetime.datetime.now():%Y-%m-%d %H:%M} · semillas {sem} · {len(nombres)} imágenes de test · '
         f'B = {args.bootstrap}\n',
         'Cada imagen de test se sitúa por su similitud coseno máxima (DINOv2 ViT-S/14, con volteo) con cualquier '
         'imagen de train+val. Referencia: entre parejas train–train la mediana es 0,88 (train contiene copias '
         'aumentadas). Post hoc: mismas predicciones, sin reentrenar.\n',
         '## Tamaño de cada subconjunto\n',
         '| subconjunto | imágenes | cascos | chalecos |', '|---|---:|---:|---:|']
    for k, msk in subs:
        L.append(f'| {k} | {int(msk.sum())} | {int(inst[msk, 0].sum())} | {int(inst[msk, 1].sum())} |')
    for q in ('mAP50-95', 'mAP50', 'AP50-95_chaleco', 'AP50-95_casco'):
        L += [f'\n## {q} (media ± sd entre {len(sem)} semillas)\n',
              '| subconjunto | ' + ' | '.join(NOMBRE[m] for m in MODELOS) + ' | ' +
              ' | '.join(f'{NOMBRE[a]} − {NOMBRE[b]}' for a, b in PARES) + ' |',
              '|---|' + '---:|' * (len(MODELOS) + len(PARES))]
        for k in orden_sub:
            sub = df[df.subconjunto == k]
            pv = sub.pivot(index='semilla', columns='modelo', values=q)
            celdas = [A.pm(pv[m].mean(), pv[m].std(ddof=1) if len(pv) > 1 else 0.0) for m in MODELOS]
            for a, b in PARES:
                d = pv[a] - pv[b]
                gana = int((d > 0).sum())
                celdas.append(f'{sg(d.mean())} ({gana}/{len(d)} semillas > 0)')
            L.append(f'| {k} | ' + ' | '.join(celdas) + ' |')

    # ── Bootstrap pareado en el test lejano
    L += [f'\n## IC 95 % bootstrap de la diferencia en el test lejano ({len(idx_l)} imágenes)\n',
          (f'Se remuestrean los {n_unid} grupos (escena o copias conectadas) del test lejano con reposición'
           if args.remuestreo == 'grupos' else f'Se remuestrean las {n_unid} imágenes del test lejano con reposición') +
          ' (mismos índices para todas las semillas y modelos); en cada remuestreo se promedia la diferencia entre '
          'semillas. Recoge sólo la variabilidad por las imágenes de test, no la de entrenamiento.\n',
          '| métrica | par | diferencia media | IC 95 % | P(dif > 0) |', '|---|---|---:|---|---:|']
    resumen_boot = {}
    for q in ('mAP50-95', 'AP50-95_chaleco', 'AP50-95_casco'):
        for a, b in PARES:
            D = np.mean([boot[(s, a)][q] - boot[(s, b)][q] for s in sem], axis=0)
            pt = df[(df.subconjunto == orden_sub[1])].pivot(index='semilla', columns='modelo', values=q)
            dm = float((pt[a] - pt[b]).mean())
            lo, hi = np.nanpercentile(D, [2.5, 97.5])
            resumen_boot[f'{q}|{a}-{b}'] = {'dif': dm, 'ic95': [float(lo), float(hi)], 'p_pos': float(np.mean(D > 0))}
            L.append(f'| {q} | {NOMBRE[a]} − {NOMBRE[b]} | {sg(dm, 4)} | [{sg(lo, 4)}; {sg(hi, 4)}] | {np.mean(D > 0):.2f} |'.replace("0.", "0,").replace("1.00", "1,00"))

    # ── Lectura automática (prudente)
    L.append('\n## Lectura\n')
    comp = df[df.subconjunto == 'completo'].groupby('modelo')['mAP50-95'].mean()
    lej = df[df.subconjunto == orden_sub[1]].groupby('modelo')['mAP50-95'].mean()
    orden_c = sorted(MODELOS, key=lambda m: -comp[m])
    orden_l = sorted(MODELOS, key=lambda m: -lej[m])
    L.append(f'- Orden por mAP50-95 medio: completo {" > ".join(NOMBRE[m] for m in orden_c)}; '
             f'lejano {" > ".join(NOMBRE[m] for m in orden_l)} '
             f'({"se mantiene" if orden_c == orden_l else "CAMBIA"}).')
    for m in MODELOS:
        L.append(f'- {NOMBRE[m]}: {comp[m]:.3f} en el test completo y {lej[m]:.3f} en el lejano '.replace('.', ',') +
                 f'({sg(lej[m] - comp[m])}).')
    for clave, v in resumen_boot.items():
        q, par = clave.split('|')
        if q != 'mAP50-95':
            continue
        a, b = par.split('-')
        if v['ic95'][0] > 0 or v['ic95'][1] < 0:
            L.append(f'- {NOMBRE[a]} − {NOMBRE[b]} en el test lejano: {sg(v["dif"], 4)}, IC 95 % sin el cero.')
        else:
            L.append(f'- {NOMBRE[a]} − {NOMBRE[b]} en el test lejano: {sg(v["dif"], 4)}, el IC 95 % incluye el cero '
                     '(no se puede afirmar una diferencia).')
    L.append('\nLimitaciones: el corte de similitud es una elección del análisis (se muestran también las bandas); '
             'DINOv2 mide parecido visual global, no identidad de escena; las bandas pequeñas tienen AP ruidoso.')
    (salida / 'INFORME_SENSIBILIDAD.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    (salida / 'resumen_bootstrap.json').write_text(json.dumps(resumen_boot, indent=2, ensure_ascii=False), encoding='utf-8')

    # ── Figura: mAP50-95 por banda
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.grid': True, 'grid.alpha': 0.25, 'axes.axisbelow': True})
    bandas = [k for k in orden_sub if k.startswith('banda')]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, q in zip(axes, ('mAP50-95', 'AP50-95_chaleco')):
        for i, m in enumerate(MODELOS):
            g = df[(df.modelo == m) & df.subconjunto.isin(bandas)].groupby('subconjunto')[q]
            mu = g.mean().reindex(bandas)
            sd = g.std(ddof=1).reindex(bandas).fillna(0.0)
            x = np.arange(len(bandas)) + (i - 1) * 0.08
            ax.errorbar(x, mu, yerr=sd, color=COLOR[m], marker='o', capsize=3, lw=1.6, label=NOMBRE[m])
        n_b = [int(dict(subs)[k].sum()) for k in bandas]
        ax.set_xticks(range(len(bandas)), [f'{k[6:]}\nn={n}' for k, n in zip(bandas, n_b)], fontsize=8)
        ax.set_xlabel('similitud máxima con train+val (DINOv2)')
        ax.set_title(f'{q} por banda (media ± sd entre semillas)', fontsize=10)
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper center', ncol=len(MODELOS), frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(salida / 'sensibilidad_bandas.png', dpi=150)
    plt.close(fig)
    log(f'listo: {salida}')


if __name__ == '__main__':
    main()
