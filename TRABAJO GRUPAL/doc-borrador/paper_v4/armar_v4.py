"""Arma la v4 del paper: la v3 más el verificador de cabeza (segunda etapa) y la anotación parcial del corpus.

Regla del equipo: toda cifra del paper sale del código. Este script NO lleva números escritos a mano sobre
el verificador: los lee de
  - experimento/resultados_verificador/agregado.json      (10_agregar_verificador.py, cuatro semillas)
  - experimento/verificador_cabeza/anotacion_parcial.json (11_anotacion_parcial.py)
  - experimento/verificador_cabeza/informe_grupos_sh17.json (08_grupos_sh17.py, kernel de Kaggle)
  - experimento/verificador_cabeza/geometria_sh17.json (07_geometria_sh17.py, kernel de Kaggle)
  - experimento/resultados_verificador/figuras_paper/     (12_figuras_paper.py)
y se niega a armar el paper si los resultados son de una PRUEBA_RAPIDA (salvo --borrador).

Cambios sobre la v3 (el resto del texto, tablas y cifras del detector no se tocan):
  · 2.6 (nueva)  Verificación de cabezas descubiertas: método, datos, partición de SH17, umbral y líneas base.
  · 3.7 (nueva)  Resultados del verificador: Tabla 5 (clasificación de candidatos), Tabla 6 (efecto sobre la
                 detección), Figura 4 (compromiso en validación) y Figura 5 (peores casos).
  · Introducción: un aporte más. Resumen: una frase. Discusión: un párrafo. Limitaciones: anotación parcial.
  · Conclusiones y trabajo futuro. Declaración de IA.

Uso:
    python3 armar_v4.py <dir_v3_descomprimido> <dir_salida> [--borrador]
"""
import html
import json
import re
import shutil
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TG = AQUI.parent.parent
EXP = TG / 'experimento'
ORIG, SAL = Path(sys.argv[1]), Path(sys.argv[2])
BORRADOR = '--borrador' in sys.argv
NB = ' '

RES = Path(sys.argv[sys.argv.index('--resultados') + 1]) if '--resultados' in sys.argv else EXP / 'resultados_verificador'
AGG = json.loads((RES / 'agregado.json').read_text())
ANOT = json.loads((EXP / 'verificador_cabeza' / 'anotacion_parcial.json').read_text())
GRUP = json.loads((EXP / 'verificador_cabeza' / 'informe_grupos_sh17.json').read_text())
GEOM = json.loads((EXP / 'verificador_cabeza' / 'geometria_sh17.json').read_text())     # 07_geometria_sh17.py
FIGS = RES / 'figuras_paper'
assert not AGG['prueba_rapida'] or BORRADOR, 'agregado.json viene de una PRUEBA_RAPIDA: no se arma el paper'
S = AGG['semillas']
assert BORRADOR or S == [7, 42, 123, 2026], f'faltan semillas: {S}'

if SAL.exists():
    shutil.rmtree(SAL)
shutil.copytree(ORIG, SAL)
doc = (SAL / 'word/document.xml').read_text(encoding='utf-8')
ini, fin = doc.index('<w:body>') + 8, doc.index('<w:sectPr')
ELS = [m.group(0) for m in re.finditer(r'<(w:p|w:tbl)\b[^>]*?(?:/>|>.*?</\1>)', doc[ini:fin], re.S)]
assert ''.join(ELS) == doc[ini:fin]


def texto(e):
    return html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', e)))


def esc(t):
    return html.escape(t, quote=False)


# ── Formato de números (coma decimal, espacio fino de miles como la v3) ──────────────────────────
def media(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v)


def sd(v):
    m = media(v)
    return (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** 0.5 if len(v) > 1 else 0.0


def menos(t):
    return t.replace('-', '\u2212')          # signo menos tipográfico, como en la v3


def n3(x):
    return menos(f'{x:.3f}'.replace('.', ','))


def n2(x):
    return menos(f'{x:.2f}'.replace('.', ','))


def n1(x):
    return menos(f'{x:.1f}'.replace('.', ','))


def ent(x):
    s = f'{round(x):,}'.replace(',', NB)
    return s


def pct(x):
    return f'{100 * x:.1f}'.replace('.', ',') + NB + '%'


def ms3(v):
    return f'{n3(media(v))} ± {n3(sd(v))}'


def ic(d):
    return f'[{n3(d[0])}; {n3(d[1])}]'


def ic_pp(d):
    """IC de una diferencia de tasas, en puntos porcentuales."""
    return f'[{n1(100 * d[0])}; {n1(100 * d[1])}]'


# ── Cifras del verificador (todas desde agregado.json) ──────────────────────────────────────────
def e1(nombre, cond):
    return AGG[f'E1/{nombre}'][cond]


def e2(nombre, tam, cond):
    return AGG[f'E2/{nombre}/{tam}'][cond]


def e2d(nombre, tam, par):
    return AGG[f'E2/{nombre}/{tam}/{par}']


CL = 'clasificacion/Prueba SH17 (grupos no vistos)/'
CLV = 'clasificacion/Validación/'
METODOS = [('verificador', 'Verificador (yolo26n-cls)'), ('HOG + reg. logística (clásica)', 'HOG + regresión logística'),
           ('subir τ (alto)', 'Subir τ del detector')]


def cls(metodo, f, val=False):
    return [f(m) for m in AGG[(CLV if val else CL) + metodo]]


def macro_may(m):
    p = m['por_clase']['casco']['n'] / m['n']
    return (2 * p / (1 + p)) / 2


U = AGG['umbral']
theta = [U[str(s)]['theta'] if str(s) in U else U[s]['theta'] for s in S]
tau_alto = [U[str(s)]['tau_alto'] for s in S]
theta_cl = [U[str(s)]['theta_clasico'] for s in S]
tau_f2 = [U[str(s)]['tau_F2'] for s in S]
D = {str(s): AGG['datos'][str(s)] for s in S}
tr_c = [D[str(s)]['train']['casco'] for s in S]
tr_s = [D[str(s)]['train']['sin_casco'] for s in S]
va_c = [D[str(s)]['val']['casco'] for s in S]
va_s = [D[str(s)]['val']['sin_casco'] for s in S]
N_E1 = AGG['imagenes']['E1']
N_E2 = AGG['imagenes']['E2']
G_E2 = AGG['E2_grupos_bootstrap']
ver_t = AGG[CL + 'verificador'][0]
n_cand_casco = ver_t['por_clase']['casco']['n']
n_cand_sin = ver_t['por_clase']['sin_casco']['n']

CAB = 'cabezas tomadas por casco'
EXH = 'exhaustividad del casco'
cab_sin, cab_con, cab_alto = (media(e2(CAB, 'todas', c)) for c in ('sin', 'con', 'alto'))
d_con_sin = e2d(CAB, 'todas', 'con-sin')
d_con_alto = e2d(CAB, 'todas', 'con-alto')
gr_sin, gr_con = media(e2(CAB, '>=96', 'sin')), media(e2(CAB, '>=96', 'con'))
pe_sin, pe_con = media(e2(CAB, '<32', 'sin')), media(e2(CAB, '<32', 'con'))
exh_sin, exh_con, exh_alto = (media(e2(EXH, 'todas', c)) for c in ('sin', 'con', 'alto'))
n_cab = AGG[f'E2/{CAB}/todas']['n']
n_casco_e2 = AGG[f'E2/{EXH}/todas']['n']

f2_sin, f2_con, f2_alto = (media(e1('F2 casco', c)) for c in ('sin', 'con', 'alto'))
r_sin, r_con = media(e1('R casco', 'sin')), media(e1('R casco', 'con'))
p_sin, p_con = media(e1('P casco', 'sin')), media(e1('P casco', 'con'))
tp_sin, tp_con = media(e1('TP casco', 'sin')), media(e1('TP casco', 'con'))
fp_sin, fp_con = media(e1('FP casco', 'sin')), media(e1('FP casco', 'con'))
mae_sin, mae_con = media(e1('MAE conteo casco', 'sin')), media(e1('MAE conteo casco', 'con'))
rch_sin, rch_con = media(e1('R chaleco (control)', 'sin')), media(e1('R chaleco (control)', 'con'))
ap_sin = media(AGG['E1/AP/casco/all']['AP50-95']['sin'])
ap_con = media(AGG['E1/AP/casco/all']['AP50-95']['con'])
pc_sin = media(e1('P casco · anotación completa', 'sin'))
pc_con = media(e1('P casco · anotación completa', 'con'))
N_COMPLETA = AGG['imagenes']['E1_anotacion_completa']

T = ANOT['test']
pct_parcial = T['pct_una_sola_clase']
assert BORRADOR or (T['imagenes'] == N_E1 and T['anotacion_completa'] == N_COMPLETA), 'anotación parcial y E1 no cuadran'
GS = GRUP['por_split']
assert GS['test'] == N_E2 or BORRADOR, (GS['test'], N_E2)


# ── Plantillas XML (copiadas de la v3) ──────────────────────────────────────────────────────────
H2 = ELS[57]                       # «3.6 …» (Título 2)
CUERPO = ELS[58]                   # párrafo justificado
LEY_TABLA = ELS[48]                # «Tabla 4. …»
TABLA = ELS[49]                    # tabla de referencia (6 columnas)
FIGURA = ELS[52]                   # párrafo con una imagen
LEY_FIG = ELS[53]                  # «Figura 2. …»
assert texto(H2).startswith('3.6') and texto(LEY_TABLA).startswith('Tabla 4.') and texto(LEY_FIG).startswith('Figura 2.')


def titulo2(t):
    return re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t>)', lambda m: m[1] + esc(t) + m[2], H2, count=1)


def parrafo(t):
    e = re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t>)', lambda m: m[1] + esc(t) + m[2], CUERPO, count=1)
    assert texto(e) == t
    return e


def leyenda(plantilla, rotulo, t):
    runs = re.findall(r'<w:r>.*?</w:r>', plantilla, re.S)
    assert len(runs) == 2
    r1 = re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t>)', lambda m: m[1] + esc(rotulo) + m[2], runs[0])
    r2 = re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t>)', lambda m: m[1] + esc(' ' + t) + m[2], runs[1])
    return plantilla.replace(runs[0], r1).replace(runs[1], r2)


FILAS_T = re.findall(r'<w:tr\b.*?</w:tr>', TABLA, re.S)
CELDA_H = re.findall(r'<w:tc>.*?</w:tc>', FILAS_T[0], re.S)
CELDA_B = re.findall(r'<w:tc>.*?</w:tc>', FILAS_T[1], re.S)


def celda(plantilla, t, ancho, negrita=False):
    c = re.sub(r'<w:tcW w:w="\d+"', f'<w:tcW w:w="{ancho}"', plantilla)
    c = re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t>)', lambda m: m[1] + esc(t) + m[2], c, count=1)
    if negrita and '<w:b/>' not in re.search(r'<w:r>.*?</w:r>', c, re.S).group(0):
        c = c.replace('<w:r><w:rPr>', '<w:r><w:rPr><w:b/>', 1)
    return c


def tabla(cabecera, filas, anchos, negritas=()):
    assert sum(anchos) == 9075 and all(len(f) == len(cabecera) for f in filas)
    t = re.sub(r'<w:tblGrid>.*?</w:tblGrid>',
               '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{a}"/>' for a in anchos) + '</w:tblGrid>', TABLA, flags=re.S)
    trpr = re.search(r'<w:tr>(<w:trPr>.*?</w:trPr>)', FILAS_T[0], re.S).group(1)
    h = '<w:tr>' + trpr + ''.join(celda(CELDA_H[0 if j == 0 else 1], x, anchos[j]) for j, x in enumerate(cabecera)) + '</w:tr>'
    cuerpo = ''.join('<w:tr>' + trpr + ''.join(celda(CELDA_B[0 if j == 0 else 1], x, anchos[j], (i, j) in negritas)
                                               for j, x in enumerate(f)) + '</w:tr>' for i, f in enumerate(filas))
    inicio = t[:t.index(FILAS_T[0])]
    return inicio + h + cuerpo + '</w:tbl>'


# ── Imágenes ────────────────────────────────────────────────────────────────────────────────────
RELS = (SAL / 'word/_rels/document.xml.rels').read_text(encoding='utf-8')
N_DOCPR = [100]


def tam_png(p):
    with open(p, 'rb') as fh:
        cab = fh.read(24)
    return struct.unpack('>II', cab[16:24])


def figura(png, ancho_emu=5757545):
    global RELS
    n = len(list((SAL / 'word/media').glob('*'))) + 1
    nombre = f'image{n}_v4.png'
    shutil.copy(png, SAL / 'word/media' / nombre)
    rid = f'rIdV4{n}'
    RELS = RELS.replace('</Relationships>', f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/'
                        f'officeDocument/2006/relationships/image" Target="media/{nombre}"/></Relationships>')
    w, h = tam_png(png)
    alto = int(ancho_emu * h / w)
    N_DOCPR[0] += 1
    e = FIGURA
    e = re.sub(r'r:embed="[^"]+"', f'r:embed="{rid}"', e)
    e = re.sub(r'<wp:extent cx="\d+" cy="\d+"/>', f'<wp:extent cx="{ancho_emu}" cy="{alto}"/>', e)
    e = re.sub(r'<a:ext cx="\d+" cy="\d+"/>', f'<a:ext cx="{ancho_emu}" cy="{alto}"/>', e)
    e = re.sub(r'<wp:docPr id="\d+" name="[^"]*"/>', f'<wp:docPr id="{N_DOCPR[0]}" name="Picture {N_DOCPR[0]}"/>', e)
    e = re.sub(r'<pic:cNvPr id="\d+" name="[^"]*"/>', f'<pic:cNvPr id="{N_DOCPR[0]}" name="Picture {N_DOCPR[0]}"/>', e)
    e = re.sub(r' w14:paraId="[^"]+"', '', e)
    e = re.sub(r' wp14:anchorId="[^"]+"', '', e)
    return e


_ESP = str.maketrans({'\u00a0': ' ', '\u202f': ' '})


def cifras(t):
    """Números de un texto (sin espacios de miles): sirve para comprobar que la redacción no cambia ninguna cifra."""
    return sorted(set(re.sub(r'\s', '', m) for m in re.findall(r'\d+(?:[ \u00a0\u202f]\d{3})*(?:,\d+)?', t)))


def con_nb(t):
    """Espacio duro entre cifra y %, y en los miles (como la v3)."""
    t = re.sub(r'(?<=\d) (?=%)', NB, t)
    return re.sub(r'(?<=\d) (?=\d{3}(?!\d))', NB, t)


def cambiar(k, viejo, nuevo, cifras_nuevas=(), cifras_quitadas=()):
    """Sustituye un fragmento dentro de UN <w:t> del elemento k. Ignora la diferencia entre espacio normal y duro.
    Comprueba que el fragmento nuevo tiene las mismas cifras que el viejo (salvo cifras_nuevas, declaradas)."""
    vn = viejo.translate(_ESP)
    trozos = [(m.start(1), m.end(1), html.unescape(m.group(1)))
              for m in re.finditer(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', ELS[k])]
    hits = [(a, b, t) for a, b, t in trozos if t.translate(_ESP).count(vn) == 1]
    assert len(hits) == 1 and sum(t.translate(_ESP).count(vn) for _, _, t in trozos) == 1, (k, viejo[:70])
    a, b, t = hits[0]
    i = t.translate(_ESP).index(vn)
    nuevo = con_nb(nuevo)
    extra = set(cifras(nuevo)) - set(cifras(t[i:i + len(vn)])) - set(cifras_nuevas)
    assert not extra, (k, 'cifras no declaradas', extra, nuevo[:70])
    perdidas = set(cifras(t[i:i + len(vn)])) - set(cifras(nuevo)) - set(cifras_quitadas)
    assert not perdidas, (k, 'cifras perdidas', perdidas, nuevo[:70])
    t2 = t[:i] + nuevo + t[i + len(vn):]
    ELS[k] = ELS[k][:a] + esc(t2) + ELS[k][b:]


# ════════════════════════════════════════════════════════════════════════════════════════════════
# TEXTO NUEVO (todas las cifras vienen de las variables de arriba)
# ════════════════════════════════════════════════════════════════════════════════════════════════
sys.path.insert(0, str(AQUI))
from textos_v4 import construir           # noqa: E402  — el texto vive aparte para revisarlo con calma

NUEVO = construir(globals())

# 2.6 tras el último párrafo de 2.5 (índice 36)
assert texto(ELS[36]).startswith('Cada métrica se resume')
ins_26 = [titulo2('2.6 Verificación de cabezas descubiertas')] + [parrafo(p) for p in NUEVO['metodo']]
ins_26 += [titulo2('2.7 Conjunto de desafío')] + [parrafo(p) for p in NUEVO['metodo_e3']]

# 3.7 tras el párrafo de 3.6 (índice 58)
assert texto(ELS[58]).startswith('Para acotar el efecto')
ins_37 = [titulo2('3.7 Cabezas descubiertas tomadas por casco')]
ins_37 += [parrafo(NUEVO['resultados'][0])]
ins_37 += [leyenda(LEY_TABLA, 'Tabla 5.', NUEVO['tabla5_leyenda']),
           tabla(*NUEVO['tabla5'])]
ins_37 += [parrafo(NUEVO['resultados'][1])]
ins_37 += [leyenda(LEY_TABLA, 'Tabla 6.', NUEVO['tabla6_leyenda']),
           tabla(*NUEVO['tabla6'])]
ins_37 += [parrafo(p) for p in NUEVO['resultados'][2:]]
if (FIGS / 'fig_compromiso.png').is_file():
    ins_37 += [figura(FIGS / 'fig_compromiso.png', 4800000), leyenda(LEY_FIG, 'Figura 4.', NUEVO['fig4_leyenda'])]
if (FIGS / 'fig_peores.png').is_file():
    ins_37 += [figura(FIGS / 'fig_peores.png', 5400000), leyenda(LEY_FIG, 'Figura 5.', NUEVO['fig5_leyenda'])]
ins_37 += [titulo2('3.8 Conjunto de desafío'), parrafo(NUEVO['resultados_e3'][0]),
           leyenda(LEY_TABLA, 'Tabla 7.', NUEVO['tabla7_leyenda']), tabla(*NUEVO['tabla7'])]
ins_37 += [parrafo(p) for p in NUEVO['resultados_e3'][1:]]

# Discusión: párrafo nuevo tras el del chaleco (62); limitaciones (63); conclusiones (64); IA (66)
assert texto(ELS[62]).startswith('El chaleco sigue siendo')
ins_disc = [parrafo(NUEVO['discusion'])]
for k, (viejo, nuevo) in NUEVO['reemplazos'].items():      # texto del verificador: cifras calculadas por el código
    for v, n in zip(viejo, nuevo):
        cambiar(k, v, n, cifras_nuevas=cifras(n), cifras_quitadas=cifras(v))

# Revisión de redacción de la v3 (frases más cortas, impersonal, sin guiones sueltos). No toca ninguna cifra:
# cambiar() lo comprueba frase a frase; las pocas excepciones van declaradas en estilo_v4.py.
from estilo_v4 import REVISION           # noqa: E402
for k, viejo, nuevo, *decl in REVISION:
    cambiar(k, viejo, nuevo, **(decl[0] if decl else {}))

ELS = (ELS[:37] + ins_26 + ELS[37:59] + ins_37 + ELS[59:63] + ins_disc + ELS[63:])
doc = doc[:ini] + ''.join(ELS) + doc[fin:]
(SAL / 'word/document.xml').write_text(doc, encoding='utf-8')
(SAL / 'word/_rels/document.xml.rels').write_text(RELS, encoding='utf-8')

# Registro de las cifras usadas, para la verificación cruzada código = paper
(AQUI / 'cifras_v4.json').write_text(json.dumps(NUEVO['cifras'], indent=1, ensure_ascii=False))
print('v4 armada en', SAL, '· resumen:', NUEVO['palabras_resumen'], 'palabras')
