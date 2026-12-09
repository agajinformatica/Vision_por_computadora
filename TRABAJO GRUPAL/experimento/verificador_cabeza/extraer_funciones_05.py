#!/usr/bin/env python3
"""
Copia LITERAL de las funciones de evaluación de 05_entrenamiento_semillas.ipynb a funciones_05.py.

Por qué: el verificador se evalúa con el mismo código que produjo las cifras del paper. Copiar a mano
podría introducir diferencias; este script extrae cada función con `ast` del texto del notebook, sin
modificarla, y anota el SHA-1 del notebook de origen. `09_verificador_cabeza.py` comprueba ese SHA-1.

Uso:  python3 extraer_funciones_05.py
"""
import ast, hashlib, json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
NB = AQUI.parent / '05_entrenamiento_semillas.ipynb'
SALIDA = AQUI / 'funciones_05.py'
FUNCIONES = ['ruta_etiqueta', 'leer_gt', 'iou_matriz', 'emparejar', 'filtrar', 'tabla_emparejamientos',
             'conteos_tau', 'div', 'prf', 'resumen_operacion', 'ap_101', 'leer_predicciones',
             'preparar_coco', 'resumir_coco', 'conteos_por_foto', 'resumen_conteo']

texto = NB.read_bytes()
nb = json.loads(texto)
encontradas = {}
for celda in nb['cells']:
    if celda['cell_type'] != 'code':
        continue
    src = ''.join(celda['source'])
    try:
        arbol = ast.parse(src)
    except SyntaxError:
        continue
    for nodo in arbol.body:
        if isinstance(nodo, ast.FunctionDef) and nodo.name in FUNCIONES:
            assert nodo.name not in encontradas, f'{nodo.name} aparece dos veces en el notebook'
            encontradas[nodo.name] = ast.get_source_segment(src, nodo)
faltan = [f for f in FUNCIONES if f not in encontradas]
assert not faltan, f'No se encontraron en el notebook: {faltan}'

cabecera = f'''# GENERADO por extraer_funciones_05.py — NO EDITAR A MANO.
# Funciones copiadas literalmente de 05_entrenamiento_semillas.ipynb
SHA1_NOTEBOOK_05 = '{hashlib.sha1(texto).hexdigest()}'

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
'''
SALIDA.write_text(cabecera + '\n\n' + '\n\n\n'.join(encontradas[f] for f in FUNCIONES) + '\n', encoding='utf-8')
print(f'{SALIDA.name}: {len(FUNCIONES)} funciones, notebook SHA-1 {hashlib.sha1(texto).hexdigest()[:12]}')
