#!/usr/bin/env python3
"""
Partición por grupos de SH17, con el MISMO criterio que la partición del corpus (04 / 04b).

Por qué: SH17 viene de Pexels, donde un mismo fotógrafo sube series de una misma sesión con números de
foto consecutivos (p. ej. pexels-photo-7888728 y 7888763). Si una foto de la sesión cae en el train del
verificador y otra en su prueba, la prueba mide memoria de la escena, no generalización. Es la pregunta 2
de la lámina de segmentación del docente («¿cómo partiste los datos?»).

Dos imágenes van al mismo grupo si:  (a) md5 idéntico, (b) dHash <= 8 y RMS <= 0,10 entre miniaturas
32×32 normalizadas, o (c) coseno >= 0,88 entre embeddings ResNet50 ImageNet, máximo de orig·orig,
flip·orig y orig·flip. Los grupos son las componentes conexas.

Reparto (determinista, no depende de la semilla):
  - prueba (E2): grupos cuyas imágenes están TODAS en el val oficial de SH17 (val_files.txt);
  - el resto es el «pool» de entrenamiento del verificador, partido en train/val por grupo
    (md5 del id del grupo, 15 % a val).
  Un grupo mixto (con imágenes del train y del val oficiales) va entero al pool: sus imágenes del val
  oficial salen de la prueba y se cuentan en el informe.
  Un grupo del pool con más de TAM_MAX_VAL imágenes va siempre a train. Es una componente encadenada
  (A~B, B~C, … aunque A y Z no se parezcan) y, si cayera en val, una sola familia de escenas decidiría θ.
  La primera corrida (8 dic 2026) dio un grupo de 1 160 imágenes, que por sorteo caía en val y era el 52 %
  de val; el siguiente grupo más grande tiene 53. La regla se fijó antes de ver resultados del verificador.

Salida: grupos_sh17.csv (imagen, grupo, split_oficial, split) e informe_grupos_sh17.json.
Corre como kernel de Kaggle con GPU (input: mugheesahmad/sh17-dataset-for-ppe-detection).
"""
import hashlib, io, json, sys, time, csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

UMBRAL_HAMMING, UMBRAL_RMS, UMBRAL_COS = 8, 0.10, 0.88
PROP_VAL = 15
TAM_MAX_VAL = 100      # grupos del pool más grandes que esto van a train (ver docstring)
T0 = time.time()
EN_KAGGLE = Path('/kaggle/input').exists()


def log(*a):
    print(f'[{(time.time() - T0) / 60:6.1f} min]', *a, flush=True)


def buscar(base, cond, max_prof=7):
    cola = [(Path(base), 0)]
    while cola:
        d, p = cola.pop(0)
        try:
            if cond(d):
                return d
            if p < max_prof:
                cola += [(s, p + 1) for s in sorted(d.iterdir()) if s.is_dir() and s.name not in ('images', 'labels')]
        except OSError:
            pass
    return None


ENTRADA = Path('/kaggle/input') if EN_KAGGLE else Path(sys.argv[1])
SALIDA = Path('/kaggle/working') if EN_KAGGLE else Path(sys.argv[2])
RAIZ = buscar(ENTRADA, lambda d: (d / 'train_files.txt').is_file() and (d / 'images').is_dir())
assert RAIZ, 'No se encontró SH17'
oficial = {}
for nombre, sp in (('train_files.txt', 'train'), ('val_files.txt', 'val')):
    for l in (RAIZ / nombre).read_text().split():
        oficial[Path(l).name] = sp
IMGS = sorted(n for n in oficial if (RAIZ / 'images' / n).is_file())
N = len(IMGS)
log('SH17:', RAIZ, N, 'imágenes de', len(oficial), 'listadas')


# ── hashes (como 04) ──────────────────────────────────────────────────────────────────────────────
def _a_uint64(bits):
    v = np.packbits(bits.astype(np.uint8).ravel())
    return np.uint64(int.from_bytes(v.tobytes(), 'big'))


def hashear(n):
    datos = (RAIZ / 'images' / n).read_bytes()
    im = Image.open(io.BytesIO(datos)); im.draft('L', (128, 128))
    g = im.convert('L')
    a = np.asarray(g.resize((9, 8), Image.LANCZOS), dtype=np.float64)
    b = np.asarray(g.resize((32, 32), Image.LANCZOS), dtype=np.float64)
    return hashlib.md5(datos).hexdigest(), _a_uint64(a[:, 1:] > a[:, :-1]), np.clip(np.rint(b), 0, 255).astype(np.uint8)


with ThreadPoolExecutor(8) as ex:
    H = list(ex.map(hashear, IMGS))
md5 = np.array([h[0] for h in H]); dh = np.array([h[1] for h in H], dtype=np.uint64)
T = np.stack([h[2] for h in H]).reshape(N, -1).astype(np.float32)
T = (T - T.mean(1, keepdims=True)) / (T.std(1, keepdims=True) + 1e-6)
log('hashes listos')

# ── embeddings ResNet50 con volteo (como 04/04b) ──────────────────────────────────────────────────
import torch, torchvision
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
torch.manual_seed(0)
modelo = torchvision.models.resnet50(weights=torchvision.models.ResNet50_Weights.IMAGENET1K_V1)
modelo.fc = torch.nn.Identity(); modelo.eval().to(dev)
media = torch.tensor([0.485, 0.456, 0.406], device=dev).view(1, 3, 1, 1)
sd = torch.tensor([0.229, 0.224, 0.225], device=dev).view(1, 3, 1, 1)


def cargar(n):
    im = Image.open(RAIZ / 'images' / n); im.draft('RGB', (448, 448))
    return np.asarray(im.convert('RGB').resize((224, 224), Image.BILINEAR), dtype=np.uint8)


E = np.zeros((N, 2048), np.float32); F = np.zeros((N, 2048), np.float32)
with ThreadPoolExecutor(8) as ex, torch.inference_mode():
    for a in range(0, N, 64):
        x = torch.from_numpy(np.stack(list(ex.map(cargar, IMGS[a:a + 64])))).to(dev).permute(0, 3, 1, 2).float()
        x = (x / 255 - media) / sd
        E[a:a + 64] = torch.nn.functional.normalize(modelo(x), dim=1).cpu().numpy()
        F[a:a + 64] = torch.nn.functional.normalize(modelo(x.flip(-1)), dim=1).cpu().numpy()
log('embeddings listos')

# ── aristas y componentes ─────────────────────────────────────────────────────────────────────────
padre = np.arange(N)


def raiz(i):
    while padre[i] != i:
        padre[i] = padre[padre[i]]; i = padre[i]
    return i


def unir(i, j):
    a, b = raiz(i), raiz(j)
    if a != b:
        padre[max(a, b)] = min(a, b)


aristas = {'md5': 0, 'dhash_rms': 0, 'coseno': 0}
pc = np.bitwise_count(dh[:, None] ^ dh[None, :])
ii, jj = np.nonzero(np.triu(pc <= UMBRAL_HAMMING, 1))
for i, j in zip(ii, jj):
    if md5[i] == md5[j]:
        aristas['md5'] += 1; unir(i, j)
    elif np.sqrt(((T[i] - T[j]) ** 2).mean()) <= UMBRAL_RMS:
        aristas['dhash_rms'] += 1; unir(i, j)
for a in range(0, N, 512):
    S = np.maximum(E[a:a + 512] @ E.T, F[a:a + 512] @ E.T)
    np.maximum(S, E[a:a + 512] @ F.T, out=S)
    ii, jj = np.nonzero(S >= UMBRAL_COS)
    for i, j in zip(ii + a, jj):
        if j > i:
            aristas['coseno'] += 1; unir(i, j)
grupo = np.array([raiz(i) for i in range(N)])
log('aristas:', aristas)

# ── reparto ───────────────────────────────────────────────────────────────────────────────────────
miembros = {}
for i, g in enumerate(grupo):
    miembros.setdefault(int(g), []).append(i)
split = [''] * N
movidas = 0
for g, idx in miembros.items():
    if all(oficial[IMGS[i]] == 'val' for i in idx):
        s = 'test'
    else:
        movidas += sum(oficial[IMGS[i]] == 'val' for i in idx)
        s = 'val' if (len(idx) <= TAM_MAX_VAL and
                      int(hashlib.md5(f'g{IMGS[g]}'.encode()).hexdigest(), 16) % 100 < PROP_VAL) else 'train'
    for i in idx:
        split[i] = s

with open(SALIDA / 'grupos_sh17.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['imagen', 'grupo', 'split_oficial', 'split'])
    for i, n in enumerate(IMGS):
        w.writerow([n, IMGS[grupo[i]], oficial[n], split[i]])
tam = np.bincount(np.unique(grupo, return_counts=True)[1])
inf = {'imagenes': N, 'grupos': len(miembros), 'aristas': aristas,
       'criterio': {'dhash_max': UMBRAL_HAMMING, 'rms_max': UMBRAL_RMS, 'coseno_min': UMBRAL_COS,
                    'embedding': 'ResNet50 ImageNet, max(orig·orig, flip·orig, orig·flip)'},
       'por_split': {s: split.count(s) for s in ('train', 'val', 'test')},
       'tam_max_val': TAM_MAX_VAL,
       'grupos_grandes_a_train': sorted(len(v) for v in miembros.values()
                                        if len(v) > TAM_MAX_VAL and split[v[0]] != 'test'),
       'val_oficial_sacadas_de_prueba_por_grupo_mixto': int(movidas),
       'grupos_por_tamano': {int(k): int(v) for k, v in enumerate(tam) if v},
       'mayor_grupo': int(max(len(v) for v in miembros.values()))}
(SALIDA / 'informe_grupos_sh17.json').write_text(json.dumps(inf, indent=1))
log(json.dumps(inf, indent=1))
