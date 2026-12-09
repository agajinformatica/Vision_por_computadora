"""E3 · paso 1: descarga candidatas para el conjunto de desafío desde Wikimedia Commons (solo licencias libres).

Por qué Commons: fotos de personas con licencia que permite reutilizarlas y citarlas (CC0, dominio público,
CC BY, CC BY-SA). Cada foto queda con autor, licencia y URL en candidatas.csv; el paper las acredita.
Se baja la miniatura de 960 px de ancho (tamaño estándar de Wikimedia; otros dan error 429) (suficiente: el detector trabaja a 640).

Las candidatas NO son todavía el conjunto: 14_preparar_desafio.py arma los mosaicos de revisión, se eligen a
ojo las que sirven por escenario y luego el equipo corrige las cajas propuestas.

Uso:  python3 13_descargar_desafio.py [--por-consulta 40] [--ronda 2]
Salida: experimento/desafio_bruto/candidatas/<id>.jpg y candidatas.csv
"""
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SAL = AQUI.parent / 'desafio_bruto'
(SAL / 'candidatas').mkdir(parents=True, exist_ok=True)
N = int(sys.argv[sys.argv.index('--por-consulta') + 1]) if '--por-consulta' in sys.argv else 40
UA = {'User-Agent': 'TrabajoAcademico-desafio/1.0 (uso academico; sin datos personales)'}
API = 'https://commons.wikimedia.org/w/api.php'

# escenario sugerido por la consulta (se confirma a ojo en la revisión)
CONSULTAS = {
    'casco':    ['construction worker hard hat', 'worker safety helmet portrait', 'hard hat high-visibility vest',
                 'construction site workers helmets'],
    'calvo':    ['bald man portrait', 'bald head man', 'shaved head man', 'bald worker'],
    'cabello':  ['worker high-visibility vest portrait', 'construction worker without helmet',
                 'man portrait outdoor', 'workers high-visibility clothing'],
    'gorra':    ['man baseball cap portrait', 'worker baseball cap', 'baseball cap high-visibility vest',
                 'man wearing cap outdoor'],
    'sombrero': ['man wearing hat portrait', 'cowboy hat man', 'straw hat farmer', 'fedora hat man',
                 'sun hat worker'],
}
# ronda 2: la primera dio pocos calvos y pocas cabezas con cabello en fotos reales
CONSULTAS_2 = {
    'calvo':   ['bald man smiling', 'bald businessman', 'bald man glasses', 'bald athlete', 'bald man outdoors',
                'bald construction worker', 'bald man speaking', 'shaved head portrait man', 'bald coach',
                'bald politician'],
    'cabello': ['road worker high-visibility vest', 'crossing guard vest', 'volunteer high-visibility vest',
                'steward high-visibility', 'man portrait smiling outdoor', 'worker reflective vest',
                'traffic marshal vest', 'parking attendant vest'],
}
RONDA = int(sys.argv[sys.argv.index('--ronda') + 1]) if '--ronda' in sys.argv else 1
if RONDA == 2:
    CONSULTAS = CONSULTAS_2
LIBRES = re.compile(r'^(CC0|Public domain|PD.*|CC BY(-SA)? [0-9.]+.*)$', re.I)


def api(**p):
    p.update(action='query', format='json')
    with urllib.request.urlopen(urllib.request.Request(API + '?' + urllib.parse.urlencode(p), headers=UA),
                                timeout=60) as r:
        return json.load(r)


def limpiar(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html or '')).strip()


filas, vistos = [], set()
prev = SAL / 'candidatas.csv'
if prev.exists():                                     # reanudar sin volver a bajar
    filas = list(csv.DictReader(open(prev)))
    vistos = {f['titulo'] for f in filas}
for esc, qs in CONSULTAS.items():
    for q in qs:
        d = api(generator='search', gsrnamespace=6, gsrsearch=f'{q} filetype:bitmap', gsrlimit=N,
                prop='imageinfo', iiprop='url|size|mime|extmetadata', iiurlwidth=960,
                iiextmetadatafilter='LicenseShortName|Artist|LicenseUrl|ImageDescription')
        for p in d.get('query', {}).get('pages', {}).values():
            t = p['title']
            if t in vistos or 'imageinfo' not in p:
                continue
            ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
            lic = m.get('LicenseShortName', {}).get('value', '')
            if ii.get('mime') != 'image/jpeg' or not LIBRES.match(lic) or min(ii['width'], ii['height']) < 400:
                continue
            vistos.add(t)
            i = f'c{len(filas):04d}'
            dest = SAL / 'candidatas' / f'{i}.jpg'
            try:
                with urllib.request.urlopen(urllib.request.Request(ii.get('thumburl') or ii['url'], headers=UA),
                                            timeout=60) as r:
                    dest.write_bytes(r.read())
            except Exception as e:                    # noqa: BLE001
                print('falló', t, e); continue
            filas.append({'id': i, 'ronda': RONDA, 'escenario_consulta': esc, 'consulta': q, 'titulo': t,
                          'pagina': ii['descriptionurl'], 'autor': limpiar(m.get('Artist', {}).get('value')),
                          'licencia': lic, 'url_licencia': m.get('LicenseUrl', {}).get('value', ''),
                          'ancho_original': ii['width'], 'alto_original': ii['height']})
            time.sleep(1)
        print(f'{esc:9s} {q!r}: total {len(filas)}', flush=True)
        time.sleep(1)

with open(prev, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
    w.writeheader(); w.writerows(filas)
print('candidatas:', len(filas), '→', prev)
