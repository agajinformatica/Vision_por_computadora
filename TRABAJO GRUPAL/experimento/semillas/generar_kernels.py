#!/usr/bin/env python3
"""
Genera una carpeta de kernel de Kaggle por semilla a partir de 05_entrenamiento_semillas.ipynb.

    semillas/semilla_42/      epp-yolo-semilla-42.ipynb      + kernel-metadata.json   (PRUEBA_RAPIDA = False)
    semillas/semilla_7/       ...
    semillas/semilla_123/     ...
    semillas/semilla_2026/    ...
    semillas/semilla_prueba/  epp-yolo-semilla-prueba.ipynb  + kernel-metadata.json   (PRUEBA_RAPIDA = True)

Solo sustituye las dos líneas de parámetros (SEMILLA y PRUEBA_RAPIDA) y vacía las salidas; el resto del
notebook queda idéntico, que es lo que garantiza el mismo protocolo en todas las semillas.

Uso:
    python3 semillas/generar_kernels.py
Este script no sube nada a Kaggle. Para lanzar una semilla, a mano:
    kaggle kernels push -p semillas/semilla_42
"""
import copy, json, re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ORIGEN = AQUI.parent / '05_entrenamiento_semillas.ipynb'
USUARIO = 'agajarnold'
SEMILLAS = (42, 7, 123, 2026)
SEMILLA_PRUEBA = 42
DATASETS = [f'{USUARIO}/epp-casco-chaleco-yolo26', f'{USUARIO}/epp-particiones-limpias']
# GPU fija: mismo hardware que 03. El CLI de Kaggle (2.2.4) lee 'machine_shape' de kernel-metadata.json
# y kagglesdk documenta los valores NvidiaTeslaT4, NvidiaTeslaP100 y Tpu1VmV38.
MAQUINA = 'NvidiaTeslaT4'

PATRON_SEMILLA = re.compile(r'^SEMILLA(\s*)=\s*\d+', re.M)
PATRON_PRUEBA = re.compile(r'^PRUEBA_RAPIDA(\s*)=\s*(True|False)', re.M)


def sustituir(nb, semilla, prueba):
    """Copia del notebook con los parámetros fijados. Exige una única aparición de cada uno."""
    nb = copy.deepcopy(nb)
    n_sem = n_pru = 0
    for celda in nb['cells']:
        if celda['cell_type'] != 'code':
            continue
        src = ''.join(celda['source'])
        src, a = PATRON_SEMILLA.subn(lambda m: f'SEMILLA{m.group(1)}= {semilla}', src)
        src, b = PATRON_PRUEBA.subn(lambda m: f'PRUEBA_RAPIDA{m.group(1)}= {prueba}', src)
        n_sem, n_pru = n_sem + a, n_pru + b
        lineas = src.split('\n')
        celda['source'] = [l + '\n' for l in lineas[:-1]] + [lineas[-1]]
        celda['outputs'], celda['execution_count'] = [], None
    if (n_sem, n_pru) != (1, 1):
        raise SystemExit(f'Se esperaba una línea SEMILLA y una PRUEBA_RAPIDA; hay {n_sem} y {n_pru}')
    return nb


def metadatos(slug, titulo, archivo):
    return {
        'id': f'{USUARIO}/{slug}',
        'title': titulo,
        'code_file': archivo,
        'language': 'python',
        'kernel_type': 'notebook',
        'is_private': True,
        'enable_gpu': True,
        'enable_tpu': False,
        'enable_internet': True,
        'machine_shape': MAQUINA,
        'dataset_sources': DATASETS,
        'competition_sources': [],
        'kernel_sources': [],
        'model_sources': [],
    }


def escribir(carpeta, slug, titulo, nb):
    carpeta.mkdir(parents=True, exist_ok=True)
    archivo = f'{slug}.ipynb'
    for viejo in carpeta.glob('*.ipynb'):          # por si cambió el nombre del notebook
        if viejo.name != archivo:
            viejo.unlink()
    (carpeta / archivo).write_text(json.dumps(nb, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    (carpeta / 'kernel-metadata.json').write_text(
        json.dumps(metadatos(slug, titulo, archivo), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'  {carpeta.relative_to(AQUI.parent)}/{archivo}')


def main():
    nb = json.loads(ORIGEN.read_text(encoding='utf-8'))
    print('Origen:', ORIGEN.name)
    for s in SEMILLAS:
        escribir(AQUI / f'semilla_{s}', f'epp-yolo-semilla-{s}', f'EPP YOLO semilla {s}',
                 sustituir(nb, s, False))
    escribir(AQUI / 'semilla_prueba', 'epp-yolo-semilla-prueba', 'EPP YOLO semilla prueba',
             sustituir(nb, SEMILLA_PRUEBA, True))


if __name__ == '__main__':
    main()
