"""Genera el kernel de Kaggle de 16_evaluar_externo.py (GPU T4, la misma de las semillas: en CPU las
confianzas cambian en los últimos decimales y la comprobación de identidad podría fallar en un borde).

Inserta en <<FUNCIONES_09>> el texto LITERAL de las funciones y constantes de 09_verificador_cabeza.py que usa
(extraído con ast, sin reescribir nada) y en <<FUNCIONES_05>> funciones_05.py, como generar_kernels.py.

    python3 generar_externo.py
    kaggle kernels push -p kernels/externo
"""
import ast
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
USUARIO = 'agajarnold'
SEMILLAS = (42, 7, 123, 2026)
DESAFIO = f'{USUARIO}/epp-desafio-cabezas'   # conjunto de desafío cerrado (210 fotos, 9 dic 2026)
FUNCIONES = ['log', 'buscar', 'gt_sh17', 'ioa', 'cabezas_descubiertas', 'centro_dentro', 'etiquetar_sh17',
             'leer_bgr', 'recorte', 'predecir', 'p_sin_casco', 'puntuar', 'metricas_cls', 'aplicar']
CONSTANTES = ['CONF_MIN', 'IOU_NMS', 'IMGSZ_DET', 'IMGSZ_CLS', 'CONTEXTO', 'IOU_POSITIVO', 'IOU_POS_SH17',
              'IOA_CASCO_EN_CABEZA', 'SH17', 'CLASES_VERIF', 'CONDICIONES']


def extraer():
    src = (AQUI / '09_verificador_cabeza.py').read_text(encoding='utf-8')
    arbol = ast.parse(src)
    trozos, vistos = [], set()
    for nodo in arbol.body:
        if isinstance(nodo, ast.FunctionDef) and nodo.name in FUNCIONES:
            nombre = nodo.name
        elif (isinstance(nodo, ast.Assign) and len(nodo.targets) == 1 and isinstance(nodo.targets[0], ast.Name)
              and nodo.targets[0].id in CONSTANTES):
            nombre = nodo.targets[0].id
        else:
            continue
        assert nombre not in vistos, f'{nombre} definido dos veces en 09'
        vistos.add(nombre)
        trozos.append(ast.get_source_segment(src, nodo))
    faltan = set(FUNCIONES + CONSTANTES) - vistos
    assert not faltan, f'no están en 09: {faltan}'
    return '# — copiado literalmente de 09_verificador_cabeza.py por generar_externo.py —\n' + '\n\n'.join(trozos)


def main():
    src = (AQUI / '16_evaluar_externo.py').read_text(encoding='utf-8')
    for marca, texto in (('# <<FUNCIONES_05>>', (AQUI / 'funciones_05.py').read_text(encoding='utf-8')),
                         ('# <<FUNCIONES_09>>', extraer())):
        assert src.count(marca) == 1, marca
        src = src.replace(marca, texto)
    compile(src, 'kernel', 'exec')
    d = AQUI / 'kernels' / 'externo'
    d.mkdir(parents=True, exist_ok=True)
    slug = 'epp-evaluacion-externa'
    (d / f'{slug}.py').write_text(src, encoding='utf-8')
    meta = {
        'id': f'{USUARIO}/{slug}', 'title': 'EPP evaluacion externa', 'code_file': f'{slug}.py',
        'language': 'python', 'kernel_type': 'script', 'is_private': True, 'enable_gpu': True,
        'enable_tpu': False, 'enable_internet': True, 'machine_shape': 'NvidiaTeslaT4',
        'dataset_sources': [f'{USUARIO}/epp-casco-chaleco-yolo26', 'mugheesahmad/sh17-dataset-for-ppe-detection']
                           + ([DESAFIO] if DESAFIO else []),
        'kernel_sources': [f'{USUARIO}/epp-grupos-sh17'] + [f'{USUARIO}/epp-yolo-semilla-{s}' for s in SEMILLAS]
                          + [f'{USUARIO}/epp-verificador-s{s}' for s in SEMILLAS],
        'competition_sources': [], 'model_sources': [],
    }
    (d / 'kernel-metadata.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('kernel:', d / f'{slug}.py', '| desafío:', DESAFIO)


if __name__ == '__main__':
    main()
