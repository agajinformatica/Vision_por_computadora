#!/usr/bin/env python3
"""
Figuras del verificador para el paper, a partir de las salidas de las cuatro semillas.

  fig_compromiso.png  Validación: cascos reales descartados (%) frente a cabezas sin casco descartadas (%),
                      para el verificador (θ), subir τ del detector y HOG + regresión logística. Una línea
                      fina por semilla; el punto marca el umbral elegido con el coste fijado (<= 1 %).
  fig_peores.png      Peores casos en la prueba de SH17 (semilla 42): (a) cascos reales que el verificador
                      descarta; (b) cabezas sin casco que acepta como casco. Si existe la versión limpia de
                      16_evaluar_externo.py (resultados_verificador/externo/), se usa esa; si no, se apilan los
                      mosaicos de la semilla.

Uso:  python3 12_figuras_paper.py [carpeta_resultados] [carpeta_salida]
"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

AQUI = Path(__file__).resolve().parent
DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI.parent / 'resultados_verificador'
SAL = Path(sys.argv[2]) if len(sys.argv) > 2 else DIR / 'figuras_paper'
SAL.mkdir(parents=True, exist_ok=True)
SEMILLAS = [s for s in (42, 7, 123, 2026) if (DIR / f'semilla_{s}' / f'curvas_val_s{s}.npz').is_file()]
assert SEMILLAS, f'No hay curvas en {DIR}'
plt.rcParams.update({'font.family': 'serif', 'font.size': 9})

# ── Compromiso en validación ──────────────────────────────────────────────────────────────────────
METODOS = [('theta', 'verificador (yolo26n-cls)', '#1f5fa8'), ('tau', 'subir τ del detector', '#c0392b'),
           ('clasico', 'HOG + regresión logística', '#7f8c8d')]
fig, ax = plt.subplots(figsize=(6.3, 3.2))
for s in SEMILLAS:
    c = np.load(DIR / f'semilla_{s}' / f'curvas_val_s{s}.npz')
    r = json.loads((DIR / f'semilla_{s}' / f'resultados_verificador_s{s}.json').read_text())['umbral']
    for k, nombre, color in METODOS:
        if f'perdida_{k}' not in c:
            continue
        ax.plot(c[f'perdida_{k}'] * 100, c[f'rechazo_{k}'] * 100, color=color, lw=0.9, alpha=0.8,
                label=nombre if s == SEMILLAS[0] else None)
    v = r['verificador_val']
    ax.scatter([v['matriz'][0][1] / r['val_cascos'] * 100], [v['por_clase']['sin_casco']['R'] * 100],
               color='#1f5fa8', s=14, zorder=3)
ax.axvline(1, ls='--', c='grey', lw=0.8)
ax.text(1.1, 3, 'coste fijado: 1 %', color='grey', fontsize=8)
ax.set_xlim(0, 8); ax.set_ylim(0, 100)
ax.set_xlabel('cascos reales descartados en validación (%)')
ax.set_ylabel('cabezas sin casco descartadas (%)')
ax.legend(loc='lower right', frameon=False)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(SAL / 'fig_compromiso.png', dpi=300)
plt.close(fig)

# ── Peores casos (semilla 42) ─────────────────────────────────────────────────────────────────────
s = 42 if 42 in SEMILLAS else SEMILLAS[0]
partes = [DIR / f'semilla_{s}' / 'figuras' / f'peores_falsos_rechazos_s{s}.png',
          DIR / f'semilla_{s}' / 'figuras' / f'peores_falsos_aceptados_s{s}.png']
partes = [p for p in partes if p.is_file()]
LIMPIA = DIR / 'externo' / 'fig_peores_limpia.png'      # 16_evaluar_externo.py (misma matriz comprobada)
if LIMPIA.is_file():
    import shutil
    externo = json.loads((DIR / 'externo' / 'externo.json').read_text())
    assert externo['figura_semilla'] == s, externo
    shutil.copy(LIMPIA, SAL / 'fig_peores.png')
elif partes:
    imgs = [mpimg.imread(p) for p in partes]
    fig, axs = plt.subplots(len(imgs), 1, figsize=(6.3, 2.6 * len(imgs)))
    for a, im in zip(np.atleast_1d(axs), imgs):
        a.imshow(im); a.axis('off')
    fig.tight_layout()
    fig.savefig(SAL / 'fig_peores.png', dpi=220)
    plt.close(fig)
print('figuras en', SAL, '· semillas', SEMILLAS)
