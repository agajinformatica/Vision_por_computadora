#!/usr/bin/env python3
"""
Genera un kernel de script de Kaggle por semilla a partir de 09_verificador_cabeza.py.

    kernels/semilla_42/     epp-verificador-s42.py      + kernel-metadata.json   (PRUEBA_RAPIDA = False)
    kernels/semilla_7/      ...
    kernels/semilla_123/    ...
    kernels/semilla_2026/   ...
    kernels/prueba/         epp-verificador-prueba.py   + kernel-metadata.json   (PRUEBA_RAPIDA = True)

Solo cambia las dos líneas de parámetros e incrusta funciones_05.py (las funciones de evaluación
copiadas de 05) en el lugar marcado; el resto del script es idéntico en todas las semillas.

Cada kernel recibe como inputs el corpus, SH17 y la SALIDA del kernel de su semilla
(agajarnold/epp-yolo-semilla-<S>): pesos yolo26n_best.pt, listas y predictions.json de la prueba.

Uso:
    python3 extraer_funciones_05.py && python3 generar_kernels.py
    kaggle kernels push -p kernels/prueba          # primero la prueba rápida
    kaggle kernels push -p kernels/semilla_42      # luego cada semilla
"""
import json, re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ORIGEN = AQUI / '09_verificador_cabeza.py'
FUNCIONES = AQUI / 'funciones_05.py'
USUARIO = 'agajarnold'
SEMILLAS = (42, 7, 123, 2026)
SEMILLA_PRUEBA = 42
DATASETS = [f'{USUARIO}/epp-casco-chaleco-yolo26', 'mugheesahmad/sh17-dataset-for-ppe-detection']
DESAFIO = None          # p. ej. f'{USUARIO}/epp-desafio-cabezas' cuando exista el conjunto de desafío
MAQUINA = 'NvidiaTeslaT4'


def construir(semilla, prueba):
    src = ORIGEN.read_text(encoding='utf-8')
    src, a = re.subn(r'^SEMILLA(\s*)=\s*\d+', lambda m: f'SEMILLA{m.group(1)}= {semilla}', src, flags=re.M)
    src, b = re.subn(r'^PRUEBA_RAPIDA(\s*)=\s*(True|False)', lambda m: f'PRUEBA_RAPIDA{m.group(1)}= {prueba}',
                     src, flags=re.M)
    marca = '# <<FUNCIONES_05>>'
    lineas = [l for l in src.splitlines() if l.startswith(marca)]
    assert (a, b, len(lineas)) == (1, 1, 1), f'parámetros o marca no únicos: {a}, {b}, {len(lineas)}'
    src = src.replace(lineas[0], FUNCIONES.read_text(encoding='utf-8'))
    compile(src, 'kernel', 'exec')
    return src


def escribir(carpeta, slug, titulo, src, semilla, gpu=True):
    carpeta.mkdir(parents=True, exist_ok=True)
    for viejo in carpeta.glob('*.py'):
        viejo.unlink()
    archivo = f'{slug}.py'
    (carpeta / archivo).write_text(src, encoding='utf-8')
    meta = {
        'id': f'{USUARIO}/{slug}', 'title': titulo, 'code_file': archivo, 'language': 'python',
        'kernel_type': 'script', 'is_private': True, 'enable_gpu': gpu, 'enable_tpu': False,
        'enable_internet': True, **({'machine_shape': MAQUINA} if gpu else {}),
        'dataset_sources': DATASETS + ([DESAFIO] if DESAFIO else []),
        'competition_sources': [], 'kernel_sources': [f'{USUARIO}/epp-yolo-semilla-{semilla}', f'{USUARIO}/epp-grupos-sh17'],
        'model_sources': [],
    }
    (carpeta / 'kernel-metadata.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n',
                                                  encoding='utf-8')
    print(f'  {carpeta.relative_to(AQUI)}/{archivo}')


def main():
    for s in SEMILLAS:
        escribir(AQUI / 'kernels' / f'semilla_{s}', f'epp-verificador-s{s}', f'EPP verificador s{s}',
                 construir(s, False), s)
        # Mismo script en CPU, como respaldo si la cola de GPU T4 de Kaggle no avanza. Se usa UN juego
        # completo (las cuatro semillas en el mismo hardware), nunca una mezcla.
        escribir(AQUI / 'kernels' / f'cpu_semilla_{s}', f'epp-verificador-cpu-s{s}', f'EPP verificador CPU s{s}',
                 construir(s, False), s, gpu=False)
    escribir(AQUI / 'kernels' / 'prueba', 'epp-verificador-prueba', 'EPP verificador prueba',
             construir(SEMILLA_PRUEBA, True), SEMILLA_PRUEBA, gpu=False)   # CPU: solo valida el código, sin cola de GPU


if __name__ == '__main__':
    main()
