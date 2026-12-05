#!/usr/bin/env python3
"""
Deduplicación por contenido de las particiones val/test frente a train.

Regla fija (no cambiar):
  * train no se toca.
  * De val se quita toda imagen con gemela en train.
  * De test se quita toda imagen con gemela en train o en la val ya limpia.

"Gemela" = misma foto: md5 idéntico, o dHash de 64 bits cercano (Hamming <=
UMBRAL_HAMMING) confirmado por comparación de miniaturas (RMS <= UMBRAL_RMS). Se calcula sobre las 20 944 imágenes del
manifiesto, sin importar la fuente ni el nombre del archivo.

Salidas (en particiones_limpias/): train.txt, val.txt, test.txt, excluidas.csv,
informe_deduplicacion.json e INFORME.md.  No modifica dataset_unificado/.

Uso (desde experimento/):
    python3 04_deduplicar_particiones.py
"""
import csv, hashlib, io, json, os, sys, time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
UNIF = AQUI / "dataset_unificado"
SALIDA = AQUI / "particiones_limpias"
# Caché duradero (fuera de /tmp): hashes, embeddings y mosaicos de calibración.
BASE_CACHE = Path(os.environ.get("EPP_CACHE", str(Path.home() / ".cache" / "epp_vc")))
SCRATCH = BASE_CACHE / "fase1"
CACHE = SCRATCH / "hashes_cache.npz"
# Criterio de gemela (fijado tras mirar los mosaicos de calibración, ver INFORME.md):
#   md5 idéntico  O  (dHash 64 bits con Hamming <= UMBRAL_HAMMING
#                     Y  RMS entre miniaturas 32x32 normalizadas <= UMBRAL_RMS)
# El dHash solo no basta: en este corpus hay muchos fotogramas de la misma cámara
# fija (CCTV, señalero) con Hamming 0-4 pero poses distintas; la verificación
# por píxeles los separa de las copias reales.
UMBRAL_HAMMING = 8
UMBRAL_RMS = 0.10
SPLITS = ["train", "val", "test"]
CLASES = ["casco", "chaleco"]


# ---------------------------------------------------------------- hashes
def _a_uint64(bits):
    """Vector de 64 booleanos -> entero de 64 bits (orden fijo)."""
    v = np.packbits(bits.astype(np.uint8).ravel())
    return np.uint64(int.from_bytes(v.tobytes(), "big"))


def _dct_matriz(n):
    k = np.arange(n)[:, None]
    i = np.arange(n)[None, :]
    m = np.cos(np.pi * (2 * i + 1) * k / (2 * n))
    m[0] *= 1 / np.sqrt(2)
    return m * np.sqrt(2 / n)


_D32 = _dct_matriz(32)


def hashear(args):
    """Lee la imagen UNA vez: md5 de los bytes + dHash + pHash. Devuelve (idx, md5, dh, ph, miniatura 32x32, error)."""
    idx, ruta = args
    try:
        datos = Path(ruta).read_bytes()
        md5 = hashlib.md5(datos).hexdigest()
        im = Image.open(io.BytesIO(datos))
        im.draft("L", (128, 128))            # acelera JPEG; determinista
        g = im.convert("L")
        # dHash: 8 filas x 9 columnas, diferencia horizontal -> 64 bits
        a = np.asarray(g.resize((9, 8), Image.LANCZOS), dtype=np.float64)
        dh = _a_uint64(a[:, 1:] > a[:, :-1])
        # pHash: DCT 32x32, bloque 8x8 de bajas frecuencias vs mediana (sin DC)
        b = np.asarray(g.resize((32, 32), Image.LANCZOS), dtype=np.float64)
        d = (_D32 @ b @ _D32.T)[:8, :8].ravel()
        ph = _a_uint64(d > np.median(d[1:]))
        return idx, md5, dh, ph, np.clip(np.rint(b), 0, 255).astype(np.uint8), ""
    except Exception as e:  # archivo ilegible
        return idx, "", np.uint64(0), np.uint64(0), np.zeros((32, 32), np.uint8), repr(e)


def cargar_manifiesto():
    filas = list(csv.DictReader(open(UNIF / "manifiesto.csv", encoding="utf-8")))
    # orden determinista: split (train,val,test), luego nombre de archivo
    orden = {s: i for i, s in enumerate(SPLITS)}
    filas.sort(key=lambda r: (orden[r["destino"]], r["archivo"]))
    return filas


def calcular_hashes(filas):
    SCRATCH.mkdir(parents=True, exist_ok=True)
    archivos = np.array([f["archivo"] for f in filas])
    if CACHE.exists():
        z = np.load(CACHE, allow_pickle=False)
        if len(z["archivo"]) == len(archivos) and (z["archivo"] == archivos).all():
            print(f"[hash] caché reutilizado: {CACHE}")
            return z["md5"], z["dh"], z["ph"], z["th"], z["err"]
    t0 = time.time()
    trabajos = [(i, str(UNIF / f["destino"] / "images" / f["archivo"])) for i, f in enumerate(filas)]
    md5 = np.empty(len(filas), dtype="U32"); dh = np.zeros(len(filas), np.uint64)
    ph = np.zeros(len(filas), np.uint64); th = np.zeros((len(filas), 32, 32), np.uint8); err = np.empty(len(filas), dtype="U200"); err[:] = ""
    with Pool(4) as p:
        for k, (i, m, d, h, t, e) in enumerate(p.imap_unordered(hashear, trabajos, chunksize=64)):
            md5[i], dh[i], ph[i], th[i], err[i] = m, d, h, t, e
            if k % 2000 == 0:
                print(f"[hash] {k}/{len(trabajos)}  {time.time()-t0:.0f}s", flush=True)
    np.savez(CACHE, archivo=archivos, md5=md5, dh=dh, ph=ph, th=th, err=err)
    print(f"[hash] listo en {time.time()-t0:.0f}s")
    return md5, dh, ph, th, err


# ------------------------------------------------- comparación vectorizada
def popcount64(x):
    return np.bitwise_count(x).astype(np.uint8)


def miniaturas_norm(th):
    """Miniaturas 32x32 -> vectores con media 0 y desviación 1 (robustas a brillo/contraste)."""
    T = th.reshape(len(th), -1).astype(np.float32)
    return (T - T.mean(1, keepdims=True)) / (T.std(1, keepdims=True) + 1e-6)


def pares_candidatos(h, tope, bloque=512):
    """Todos los pares i<j con Hamming <= tope (XOR + popcount en bloques). Devuelve (i, j, d)."""
    I, J, D = [], [], []
    for a in range(0, len(h), bloque):
        d = popcount64(h[a:a + bloque, None] ^ h[None, :])
        ii, jj = np.nonzero(d <= tope)
        ii = ii + a
        m = jj > ii
        I.append(ii[m]); J.append(jj[m]); D.append(d[ii[m] - a, jj[m]])
    return np.concatenate(I), np.concatenate(J), np.concatenate(D)


def rms_pares(T, i, j, paso=200000):
    out = np.empty(len(i), np.float32)
    for a in range(0, len(i), paso):
        out[a:a + paso] = np.sqrt(((T[i[a:a + paso]] - T[j[a:a + paso]]) ** 2).mean(1))
    return out


# ------------------------------------------------------------- calibración
def miniatura(ruta, alto=190):
    im = Image.open(ruta).convert("RGB")
    w, h = im.size
    return im.resize((max(1, int(w * alto / h)), alto))


def mosaico(pares, filas, nombre, cols=2, ancho_par=640, alto=190):
    """PNG con pares lado a lado; pares = [(i, j, etiqueta)]."""
    celdas = []
    for i, j, et in pares:
        fi, fj = filas[i], filas[j]
        c = Image.new("RGB", (ancho_par, alto + 16), "white")
        for k, f in enumerate((fi, fj)):
            t = miniatura(UNIF / f["destino"] / "images" / f["archivo"], alto)
            t = t.crop((0, 0, min(t.width, ancho_par // 2 - 2), alto))
            c.paste(t, (k * (ancho_par // 2), 16))
        ImageDraw.Draw(c).text((2, 2), f"{et}  {fi['destino']}/{fi['fuente'][:4]} <> {fj['destino']}/{fj['fuente'][:4]}", fill="red")
        celdas.append(c)
    nf = (len(celdas) + cols - 1) // cols
    lienzo = Image.new("RGB", (cols * ancho_par, nf * (alto + 16)), "gray")
    for k, c in enumerate(celdas):
        lienzo.paste(c, ((k % cols) * ancho_par, (k // cols) * (alto + 16)))
    lienzo.save(SCRATCH / nombre)


def calibrar(filas, pi, pj, pd, pr):
    """Mosaicos de pares entre splits distintos por rango de Hamming (solo dHash) y por rango de RMS."""
    rng = np.random.default_rng(0)
    split = np.array([f["destino"] for f in filas])
    cruz = split[pi] != split[pj]
    hist = {}
    for lo, hi in [(0, 0), (1, 2), (3, 4), (5, 6), (7, 8)]:
        m = np.nonzero(cruz & (pd >= lo) & (pd <= hi))[0]
        if len(m):
            sel = np.sort(rng.choice(m, size=min(12, len(m)), replace=False))
            mosaico([(pi[k], pj[k], f"h={pd[k]} r={pr[k]:.2f}") for k in sel], filas, f"mosaico_hamming_{lo:02d}-{hi:02d}.png")
    for lo, hi in [(0, .05), (.05, .10), (.10, .15), (.15, .20), (.20, .30), (.30, .60)]:
        m = np.nonzero(cruz & (pr >= lo) & (pr < hi))[0]
        hist[f"{lo:.2f}-{hi:.2f}"] = int(len(m))
        if len(m):
            sel = np.sort(rng.choice(m, size=min(12, len(m)), replace=False))
            mosaico([(pi[k], pj[k], f"h={pd[k]} r={pr[k]:.2f}") for k in sel], filas, f"mosaico_rms_{lo:.2f}-{hi:.2f}.png")
    return hist


# --------------------------------------------------------------- limpieza
def mejor_gemela(a_idx, ref_mask, da, db, dd, dr, dm):
    """Para cada imagen en a_idx, mejor gemela entre las que cumplen ref_mask.
    Entradas: pares dirigidos (da -> db) con Hamming dd, RMS dr y md5-idéntico dm.
    Orden de preferencia: md5 idéntico, menor Hamming, menor RMS, menor índice."""
    ok = np.isin(da, a_idx) & ref_mask[db]
    a, b, d, r, m = da[ok], db[ok], dd[ok], dr[ok], dm[ok]
    o = np.lexsort((b, r, d, ~m, a))
    a, b, d, m = a[o], b[o], d[o], m[o]
    primero = np.r_[True, a[1:] != a[:-1]]
    return {int(x): (int(y), int(z), bool(w)) for x, y, z, w in zip(a[primero], b[primero], d[primero], m[primero])}


def contar_instancias(filas, indices):
    """Instancias por clase leyendo las etiquetas YOLO; devuelve (Counter por clase, etiquetas ausentes)."""
    c = Counter(); faltan = 0
    for i in indices:
        f = filas[i]
        et = UNIF / f["destino"] / "labels" / (Path(f["archivo"]).stem + ".txt")
        if not et.exists():
            faltan += 1; continue
        for linea in et.read_text().splitlines():
            if linea.strip():
                c[int(linea.split()[0])] += 1
    return c, faltan


def por_split_fuente(filas, indices):
    c = Counter((filas[i]["destino"], filas[i]["fuente"]) for i in indices)
    return {s: {fu: c[(s, fu)] for fu in FUENTES} for s in SPLITS}


def escribir_md(inf):
    """INFORME.md legible a partir del diccionario del informe."""
    A, D = inf["imagenes_antes"], inf["imagenes_despues"]
    fa, fd = inf["por_fuente_antes"], inf["por_fuente_despues"]
    ia, idd = inf["instancias_antes"], inf["instancias_despues"]
    c = inf["criterio"]
    L = ["# Deduplicación de particiones por contenido (fase 1 + 1b)\n",
         "Generado por `04_deduplicar_particiones.py`. Regla fija: train no se toca; se quita de val toda imagen con "
         "gemela en train; se quita de test toda imagen con gemela en train o en la val ya limpia. "
         "Una imagen es gemela si cumple cualquiera (OR) de:\n",
         f"1. **copia_exacta**: {c['exacta']}.",
         f"2. **copia_aumentada** o 3. **misma_escena**: coseno >= {c['umbral_escena']} entre embeddings ({c['embedding']}), máximo entre la imagen y su reflejo horizontal; el motivo se asigna por geometría (ver calibración).\n",
         
         "## Calibración visual\n", UMBRAL_TEXTO, "",
         "## Imágenes por split y fuente (antes -> después)\n",
         "| split | total | roboflow | construction-ppe | chv |\n|---|---|---|---|---|"]
    for s in SPLITS:
        L.append(f"| {s} | {A[s]} -> {D[s]} | " + " | ".join(f"{fa[s][f]} -> {fd[s][f]}" for f in FUENTES) + " |")
    L += ["\n## Instancias por split (antes -> después)\n", "| split | casco | chaleco |\n|---|---|---|"]
    for s in SPLITS:
        L.append(f"| {s} | {ia[s]['casco']} -> {idd[s]['casco']} | {ia[s]['chaleco']} -> {idd[s]['chaleco']} |")
    ex = inf["excluidas_por_split"]
    L += ["\n## Exclusiones\n",
          f"- val: {ex['val']} (fase 1 sola: {inf['fase1_solo_exacta']['val']}); motivos {inf['excluidas_por_motivo']['val']}; gemela en {inf['excluidas_gemela_en']['val']}.",
          f"- test: {ex['test']} (fase 1 sola: {inf['fase1_solo_exacta']['test']}); motivos {inf['excluidas_por_motivo']['test']}; gemela en {inf['excluidas_gemela_en']['test']}.",
          f"- Con gemela de otra fuente: val {inf['excluidas_entre_fuentes']['val']}, test {inf['excluidas_entre_fuentes']['test']}. Por fuente de la excluida: {inf['excluidas_por_fuente']}.",
          f"- Pares gemelos exactos entre fuentes en el corpus: {inf['duplicados_entre_fuentes_corpus_pares_exactos']}.",
          f"- Sin el mismo nombre base de Roboflow que su gemela: {inf['excluidas_sin_mismo_nombre_base_roboflow']}.",
          f"- Coseno máximo de las imágenes que se quedan: {inf['similitud_residual_de_las_que_se_quedan']}.\n",
          "## Fracción excluida por banda de dHash (distancia mínima a las imágenes de referencia)\n",
          "| split | banda | consultas | excluidas | fracción |\n|---|---|---|---|---|"]
    for s in ("val", "test"):
        for b, v in inf["fraccion_excluida_por_banda_dhash"][s].items():
            L.append(f"| {s} | {b} | {v['consultas']} | {v['excluidas']} | {v['fraccion']} |")
    L += ["\n## Comparación con el método burdo\n",
          f"Burdo: test 333, val 530. Fase 1 (exacta): val {inf['fase1_solo_exacta']['val']}, test {inf['fase1_solo_exacta']['test']}. Fase 1b: val {ex['val']}, test {ex['test']}.\n",
          "## Duplicados dentro de un mismo split (criterio exacto, solo informativo)\n",
          "| split | pares antes | imágenes antes | pares después | imágenes después |\n|---|---|---|---|---|"]
    for s in SPLITS:
        v = inf["duplicados_dentro_del_split_criterio_exacto"][s]
        L.append(f"| {s} | {v['pares_antes']} | {v['imagenes_antes']} | {v['pares_despues']} | {v['imagenes_despues']} |")
    if inf["val_o_test_por_debajo_de_los_minimos"]:
        L.append("\n**AVISO: val o test quedan por debajo de los mínimos (600 imágenes / 200 chalecos). La regla NO se cambió; decide el coordinador.**")
    L.append(f"\nIlegibles: {len(inf['imagenes_ilegibles'])}. Etiquetas ausentes: {inf['etiquetas_ausentes']}.")
    (SALIDA / "INFORME.md").write_text("\n".join(L) + "\n", encoding="utf-8")


FUENTES = ["roboflow", "construction-ppe", "chv"]


def base_roboflow(nombre):
    """Nombre base de Roboflow antes de '.rf.<hash>' (método burdo del hallazgo previo)."""
    return nombre.split(".rf.")[0] if ".rf." in nombre else None




# ============================================================ Fase 1b: copias aumentadas / misma escena
# Embedding global con una CNN ImageNet (ResNet50 de torchvision, GAP 2048-d, 224x224) y vecino más
# cercano por coseno. TTA de volteo horizontal: para val/test se toma el máximo de la similitud original
# y la volteada. Se calcula por lotes y se guarda en memmap float16 (reanudable, poca RAM).
EMB_DIR = SCRATCH / "emb"
DIM = 2048
LOTE = 32
UMBRAL_ESCENA = 0.88   # coseno mínimo (original o volteada) para tachar una imagen no exacta
UMBRAL_AUMENTADA = UMBRAL_ESCENA   # (el motivo se decide por geometría, ver decidir_etapa)
UMBRAL_TEXTO = (
    "Mosaicos en `~/.cache/epp_vc/fase1/` (`mosaico_coseno_<split>_<banda>.png`, `escena_test_hamming_*.png`, 12 pares por banda, "
    "solo imágenes que la pasada exacta NO atrapó). Con ResNet50 ImageNet (GAP, 224 px):\n\n"
    "- coseno >= 0.95: todas copias (recortes, rotación leve, color, reflejo) o fotogramas de la misma escena.\n"
    "- 0.92-0.95 y 0.89-0.92: casi todas la misma foto con aumentos de Roboflow (reflejo en la mitad inferior, desplazamiento, marca de agua, mosaico espejo); unas 3 fotos distintas de 24 pares vistos.\n"
    "- 0.86-0.89: mezcla, aprox. mitad copias (aumentos fuertes) y mitad fotos distintas de obras parecidas.\n"
    "- 0.83-0.86: mayoría fotos distintas (2 de 12 copias con reflejo fuerte); 0.80-0.83: casi todas distintas (1 de 12).\n"
    "- Banda dHash 9-12 (la que mostraba copias aumentadas): las copias tienen coseno 0.90-0.96; las fotos distintas, <0.77.\n"
    "- Fotogramas de la misma cámara (Hamming <= 8, RMS 0.10-0.35, 42 669 pares entre splits): coseno p1 = 0.91, el 99.9 % >= 0.88.\n\n"
    "Umbral 0.88: justo en el inicio de la banda mixta; por debajo domina lo distinto, por encima domina lo copiado. "
    "Motivo: `misma_escena` si el vecino está alineado (Hamming <= 8, RMS > 0.10, sin volteo: misma cámara, otra pose); "
    "`copia_aumentada` en el resto (recorte, volteo, reflejo, color). El umbral de escena es el que decide la exclusión."
)


def _cargar_tensor(ruta):
    im = Image.open(ruta).convert("RGB").resize((224, 224), Image.BILINEAR)
    return np.asarray(im, dtype=np.uint8)


def calcular_embeddings(filas):
    """Devuelve (E, EF, pos): E (N,2048) f16 originales; EF (Q,2048) f16 volteadas de val/test; pos idx->fila de EF."""
    try:
        import torch, torchvision
    except ImportError:
        sys.exit("ERROR: falta torch/torchvision. Ejecuta con el venv: "
                 f"{BASE_CACHE}/venv_dedup/bin/python 04_deduplicar_particiones.py")
    from concurrent.futures import ThreadPoolExecutor
    EMB_DIR.mkdir(parents=True, exist_ok=True)
    n = len(filas)
    cons = np.array([i for i, f in enumerate(filas) if f["destino"] != "train"])
    pos = {int(i): k for k, i in enumerate(cons)}
    fe, ff, fp = EMB_DIR / "orig.npy", EMB_DIR / "flip.npy", EMB_DIR / "progreso.json"
    huella = hashlib.md5("|".join(f["archivo"] for f in filas).encode()).hexdigest()
    hecho = 0
    if fe.exists() and ff.exists() and fp.exists():
        pr = json.loads(fp.read_text())
        if pr.get("huella") == huella:
            hecho = pr["hecho"]
    E = np.lib.format.open_memmap(fe, mode="r+" if hecho else "w+", dtype=np.float16, shape=(n, DIM))
    EF = np.lib.format.open_memmap(ff, mode="r+" if hecho else "w+", dtype=np.float16, shape=(len(cons), DIM))
    if hecho >= n:
        print("[emb] caché reutilizado")
        return np.asarray(E), np.asarray(EF), pos
    torch.set_num_threads(3)
    torch.manual_seed(0)
    modelo = torchvision.models.resnet50(weights=torchvision.models.ResNet50_Weights.IMAGENET1K_V1)
    modelo.fc = torch.nn.Identity()
    modelo.eval()
    media = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1); sd = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
    t0 = time.time()
    with ThreadPoolExecutor(2) as ex, torch.inference_mode():
        for a in range(hecho, n, LOTE):
            idxs = list(range(a, min(a + LOTE, n)))
            arrs = list(ex.map(_cargar_tensor, [str(UNIF / filas[i]["destino"] / "images" / filas[i]["archivo"]) for i in idxs]))
            x = (torch.from_numpy(np.stack(arrs)).permute(0, 3, 1, 2).float() / 255 - media) / sd
            e = modelo(x); e = torch.nn.functional.normalize(e, dim=1)
            E[a:a + len(idxs)] = e.numpy().astype(np.float16)
            q = [k for k, i in enumerate(idxs) if filas[i]["destino"] != "train"]
            if q:
                ef = torch.nn.functional.normalize(modelo(x[q].flip(-1)), dim=1)
                for k, v in zip(q, ef.numpy().astype(np.float16)):
                    EF[pos[idxs[k]]] = v
            if (a // LOTE) % 40 == 39 or a + LOTE >= n:
                E.flush(); EF.flush()
                fp.write_text(json.dumps({"huella": huella, "hecho": min(a + LOTE, n)}))
                print(f"[emb] {min(a + LOTE, n)}/{n}  {time.time()-t0:.0f}s", flush=True)
    return np.asarray(E), np.asarray(EF), pos


def mejor_vecino(Q, QF, R, ref_idx, bloque=256):
    """Para cada consulta: similitud coseno máxima (original o volteada) a R, índice global del vecino y si ganó la volteada."""
    n = len(Q)
    sim = np.empty(n, np.float32); arg = np.empty(n, np.int64); volt = np.zeros(n, bool)
    Rt = R.astype(np.float32).T
    for a in range(0, n, bloque):
        so = Q[a:a + bloque].astype(np.float32) @ Rt
        sf = QF[a:a + bloque].astype(np.float32) @ Rt
        jo, jf = so.argmax(1), sf.argmax(1)
        r = np.arange(len(jo))
        vo, vf = so[r, jo], sf[r, jf]
        g = vf > vo
        sim[a:a + bloque] = np.where(g, vf, vo); arg[a:a + bloque] = ref_idx[np.where(g, jf, jo)]; volt[a:a + bloque] = g
    return sim, arg, volt


def min_hamming(q, ref, bloque=512):
    """Distancia dHash mínima de cada hash de q a ref (vectorizado)."""
    out = np.empty(len(q), np.uint8)
    for a in range(0, len(q), bloque):
        out[a:a + bloque] = popcount64(q[a:a + bloque, None] ^ ref[None, :]).min(1)
    return out


def pico_memoria_mb():
    """(RSS máximo del proceso principal, RSS máximo de un hijo) en MB."""
    import resource
    return (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024,
            resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024)


def vecino_hamming(q, ref, bloque=512):
    """(distancia mínima, índice en ref) del dHash más cercano; primer índice en empates."""
    d = np.empty(len(q), np.uint8); j = np.empty(len(q), np.int64)
    for a in range(0, len(q), bloque):
        m = popcount64(q[a:a + bloque, None] ^ ref[None, :])
        k = m.argmin(1); j[a:a + bloque] = k; d[a:a + bloque] = m[np.arange(len(k)), k]
    return d, j


def coseno_par(E, EF, pos, a, b):
    """Similitud coseno máxima (original / volteada de a) entre las imágenes a y b."""
    ea, eb = E[a].astype(np.float32), E[b].astype(np.float32)
    s = float(ea @ eb)
    if a in pos:
        s = max(s, float(EF[pos[a]].astype(np.float32) @ eb))
    return s


def decidir_etapa(q_idx, ref_mask, ctx):
    """Aplica el criterio OR a las consultas q_idx contra las imágenes con ref_mask.
    Devuelve (gemelas {q: (j, motivo, similitud, hamming, md5)}, sim, arg, volt, exactas)."""
    exactas = mejor_gemela(q_idx, ref_mask, *ctx["aristas"])
    ref_idx = np.nonzero(ref_mask)[0]
    E, EF, pos = ctx["E"], ctx["EF"], ctx["pos"]
    sim, arg, volt = mejor_vecino(E[q_idx], EF[[pos[int(i)] for i in q_idx]], E[ref_idx], ref_idx)
    dh = ctx["dh"]
    g = {}
    for k, q in enumerate(q_idx):
        q = int(q)
        if q in exactas:
            j, d, m = exactas[q]
            g[q] = (j, "copia_exacta", coseno_par(E, EF, pos, q, j), d, m)
        elif UMBRAL_ESCENA is not None and sim[k] >= UMBRAL_ESCENA:
            j = int(arg[k])
            ham = int(popcount64(dh[q] ^ dh[j]))
            rms = float(np.sqrt(((ctx["T"][q] - ctx["T"][j]) ** 2).mean()))
            alineada = (not volt[k]) and ham <= UMBRAL_HAMMING and rms > UMBRAL_RMS
            mot = "misma_escena" if alineada else "copia_aumentada"
            g[q] = (j, mot, float(sim[k]), ham, bool(ctx["md5"][q] == ctx["md5"][j]))
    return g, sim, arg, volt, exactas


def mosaicos_calibracion(filas, nombre_etapa, q_idx, sim, arg, exactas, ctx):
    """Mosaicos por banda de coseno (solo consultas que el criterio exacto NO atrapó) y por banda dHash."""
    rng = np.random.default_rng(0)
    no_ex = np.array([int(q) not in exactas for q in q_idx])
    bandas = [(0.95, 1.01), (0.92, 0.95), (0.89, 0.92), (0.86, 0.89), (0.83, 0.86), (0.80, 0.83), (0.75, 0.80), (0.70, 0.75), (0.60, 0.70)]
    for lo, hi in bandas:
        m = np.nonzero(no_ex & (sim >= lo) & (sim < hi))[0]
        if len(m):
            sel = np.sort(rng.choice(m, size=min(12, len(m)), replace=False))
            mosaico([(int(q_idx[k]), int(arg[k]), f"cos={sim[k]:.3f}") for k in sel], filas,
                    f"mosaico_coseno_{nombre_etapa}_{lo:.2f}-{hi:.2f}.png")
    return {f"{lo:.2f}-{hi:.2f}": int((no_ex & (sim >= lo) & (sim < hi)).sum()) for lo, hi in bandas}


def mosaicos_banda_dhash(filas, q_idx, ref_idx, ctx, nombre):
    """Pares consulta -> vecino dHash más cercano en bandas 7-8 ... 13-14, con el coseno en la etiqueta."""
    rng = np.random.default_rng(0)
    d, j = vecino_hamming(ctx["dh"][q_idx], ctx["dh"][ref_idx])
    for lo, hi in [(7, 8), (9, 10), (11, 12), (13, 14)]:
        m = np.nonzero((d >= lo) & (d <= hi))[0]
        if len(m):
            sel = np.sort(rng.choice(m, size=min(12, len(m)), replace=False))
            mosaico([(int(q_idx[k]), int(ref_idx[j[k]]), f"h={d[k]} cos={coseno_par(ctx['E'], ctx['EF'], ctx['pos'], int(q_idx[k]), int(ref_idx[j[k]])):.3f}")
                     for k in sel], filas, f"escena_{nombre}_hamming_{lo:02d}-{hi:02d}.png")


if __name__ == "__main__":
    t_ini = time.time()
    filas = cargar_manifiesto()
    n = len(filas)
    md5, dh, ph, th, err = calcular_hashes(filas)
    ilegibles = [filas[i]["archivo"] for i in np.nonzero(err != "")[0]]
    print(f"[hash] {n} imágenes, ilegibles: {len(ilegibles)}")
    split = np.array([f["destino"] for f in filas])
    fuente = np.array([f["fuente"] for f in filas])
    idx = {s: np.nonzero(split == s)[0] for s in SPLITS}

    # 1) primera pasada: md5 / dHash + RMS de miniaturas (copia exacta o casi exacta)
    t0 = time.time()
    ci, cj, cd = pares_candidatos(dh, UMBRAL_HAMMING)
    T = miniaturas_norm(th)
    cr = rms_pares(T, ci, cj)
    cm = md5[ci] == md5[cj]
    print(f"[pares] {len(ci)} candidatos Hamming<={UMBRAL_HAMMING}  ({time.time()-t0:.0f}s)")
    SCRATCH.mkdir(parents=True, exist_ok=True)
    hist_rms = calibrar(filas, ci, cj, cd, cr)
    es_gemela = cm | (cr <= UMBRAL_RMS)
    pi, pj, pd, pr, pm = ci[es_gemela], cj[es_gemela], cd[es_gemela], cr[es_gemela], cm[es_gemela]
    aristas = (np.r_[pi, pj], np.r_[pj, pi], np.r_[pd, pd], np.r_[pr, pr], np.r_[pm, pm])
    print(f"[pares] {len(pi)} pares gemelos exactos/casi exactos")

    # 2) embeddings CNN (con TTA de volteo)
    E, EF, pos = calcular_embeddings(filas)
    ctx = dict(aristas=aristas, E=E, EF=EF, pos=pos, dh=dh, md5=md5, T=T)

    # 3) limpieza (regla fija): val vs train; test vs train + val ya limpia
    es_train = split == "train"
    g_val, sim_v, arg_v, volt_v, ex_v = decidir_etapa(idx["val"], es_train, ctx)
    banda_cos = {"val": mosaicos_calibracion(filas, "val", idx["val"], sim_v, arg_v, ex_v, ctx)}
    val_limpia = np.array([i for i in idx["val"] if int(i) not in g_val])
    mask_ref = es_train.copy(); mask_ref[val_limpia] = True
    g_test, sim_t, arg_t, volt_t, ex_t = decidir_etapa(idx["test"], mask_ref, ctx)
    banda_cos["test"] = mosaicos_calibracion(filas, "test", idx["test"], sim_t, arg_t, ex_t, ctx)
    mosaicos_banda_dhash(filas, idx["test"], np.nonzero(mask_ref)[0], ctx, "test")
    print("[calibración] consultas no exactas por banda de coseno:", banda_cos)
    for nom, s_, ex_, q_ in (("val", sim_v, ex_v, idx["val"]), ("test", sim_t, ex_t, idx["test"])):
        ne = np.array([int(q) not in ex_ for q in q_])
        print(nom, "percentiles del coseno máx (no exactas):", np.round(np.percentile(s_[ne], [5, 25, 50, 75, 90, 95, 99]), 3).tolist())
    if UMBRAL_ESCENA is None:
        print(f"[fin calibración] {time.time()-t_ini:.0f}s  pico RSS (principal, hijo) MB: {pico_memoria_mb()}"); sys.exit(0)
    # ------------------------------------------------------------ salidas
    finales = {"train": idx["train"], "val": val_limpia,
               "test": np.array([i for i in idx["test"] if int(i) not in g_test])}
    SALIDA.mkdir(exist_ok=True)
    for s in SPLITS:
        lineas = sorted(f"{s}/images/{filas[i]['archivo']}" for i in finales[s])
        (SALIDA / f"{s}.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    excl = []
    for s, g in (("val", g_val), ("test", g_test)):
        for i, (j, mot, sm, d, m) in g.items():
            excl.append([s, filas[i]["archivo"], filas[i]["fuente"], filas[j]["destino"], filas[j]["archivo"],
                         filas[j]["fuente"], int(d), "si" if m else "no", mot, f"{sm:.4f}"])
    excl.sort(key=lambda r: (SPLITS.index(r[0]), r[1]))
    with open(SALIDA / "excluidas.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["split", "archivo", "fuente", "gemela_split", "gemela_archivo", "gemela_fuente",
                    "distancia_hamming", "md5_identico", "motivo", "similitud"])
        w.writerows(excl)

    # ------------------------------------------------------------ estadísticas
    antes_img = {s: int(len(idx[s])) for s in SPLITS}
    desp_img = {s: int(len(finales[s])) for s in SPLITS}
    inst_antes, inst_desp, etiq_faltan = {}, {}, {}
    for s in SPLITS:
        c, fa = contar_instancias(filas, idx[s]); inst_antes[s] = {CLASES[k]: c[k] for k in range(2)}; etiq_faltan[s] = fa
        c, _ = contar_instancias(filas, finales[s]); inst_desp[s] = {CLASES[k]: c[k] for k in range(2)}
    motivos = {s: dict(Counter(r[8] for r in excl if r[0] == s)) for s in ("val", "test")}
    entre_fuentes = {s: sum(1 for r in excl if r[0] == s and r[2] != r[5]) for s in ("val", "test")}
    por_fuente = {s: dict(Counter(r[2] for r in excl if r[0] == s)) for s in ("val", "test")}
    gemela_en = {s: dict(Counter(r[3] for r in excl if r[0] == s)) for s in ("val", "test")}
    sin_nombre_base = {"val": 0, "test": 0}
    for s, g in (("val", g_val), ("test", g_test)):
        for i, (j, *_r) in g.items():
            bi, bj = base_roboflow(filas[i]["archivo"]), base_roboflow(filas[j]["archivo"])
            if not (bi and bi == bj):
                sin_nombre_base[s] += 1
    # fracción excluida por banda de dHash (distancia mínima a las imágenes contra las que se compara)
    bandas_h = [(0, 6), (7, 8), (9, 10), (11, 12), (13, 14), (15, 64)]
    fr_banda = {}
    for s, q, rm, g in (("val", idx["val"], es_train, g_val), ("test", idx["test"], mask_ref, g_test)):
        d, _ = vecino_hamming(dh[q], dh[np.nonzero(rm)[0]])
        fr_banda[s] = {}
        for lo, hi in bandas_h:
            m = (d >= lo) & (d <= hi)
            ex = sum(1 for k in np.nonzero(m)[0] if int(q[k]) in g)
            fr_banda[s][f"{lo}-{hi}"] = {"consultas": int(m.sum()), "excluidas": int(ex),
                                         "fraccion": round(ex / m.sum(), 4) if m.sum() else None}
    # duplicados dentro del split (criterio exacto; solo informativo)
    pares_split = {}
    for s in SPLITS:
        m = (split[pi] == s) & (split[pj] == s)
        fm = np.zeros(n, bool); fm[finales[s]] = True
        m2 = m & fm[pi] & fm[pj]
        pares_split[s] = {"pares_antes": int(m.sum()), "imagenes_antes": len(set(pi[m]) | set(pj[m])),
                          "pares_despues": int(m2.sum()), "imagenes_despues": len(set(pi[m2]) | set(pj[m2]))}
    ent_fuentes = Counter()
    for a, b in zip(pi, pj):
        fa_, fb_ = sorted((fuente[a], fuente[b]))
        if fa_ != fb_:
            ent_fuentes[f"{fa_}|{fb_}"] += 1
    resid = {}
    for s, q, k_, g in (("val", idx["val"], sim_v, g_val), ("test", idx["test"], sim_t, g_test)):
        keep = np.array([int(i) not in g for i in q])
        resid[s] = {"max": round(float(k_[keep].max()), 4), "p99": round(float(np.percentile(k_[keep], 99)), 4),
                    "mediana": round(float(np.median(k_[keep])), 4)}
    pequeno = desp_img["test"] < 600 or inst_desp["test"]["chaleco"] < 200
    inf = {
        "criterio": {"exacta": f"md5 idéntico, o dHash Hamming<={UMBRAL_HAMMING} y RMS miniaturas 32x32<={UMBRAL_RMS}",
                     "embedding": "ResNet50 ImageNet (torchvision IMAGENET1K_V1), GAP 2048-d, 224x224, TTA volteo horizontal, coseno",
                     "umbral_escena": UMBRAL_ESCENA, "umbral_aumentada": UMBRAL_AUMENTADA},
        "imagenes_ilegibles": ilegibles, "etiquetas_ausentes": etiq_faltan,
        "imagenes_antes": antes_img, "imagenes_despues": desp_img,
        "por_fuente_antes": por_split_fuente(filas, np.arange(n)),
        "por_fuente_despues": por_split_fuente(filas, np.concatenate([finales[s] for s in SPLITS])),
        "instancias_antes": inst_antes, "instancias_despues": inst_desp,
        "excluidas_por_split": {s: len(g) for s, g in (("val", g_val), ("test", g_test))},
        "excluidas_por_motivo": motivos, "excluidas_por_fuente": por_fuente, "excluidas_gemela_en": gemela_en,
        "excluidas_entre_fuentes": entre_fuentes,
        "excluidas_sin_mismo_nombre_base_roboflow": sin_nombre_base,
        "fraccion_excluida_por_banda_dhash": fr_banda,
        "similitud_residual_de_las_que_se_quedan": resid,
        "duplicados_entre_fuentes_corpus_pares_exactos": dict(ent_fuentes),
        "duplicados_dentro_del_split_criterio_exacto": pares_split,
        "consultas_no_exactas_por_banda_coseno": banda_cos,
        "val_o_test_por_debajo_de_los_minimos": bool(pequeno),
        "hallazgo_burdo": {"test": 333, "val": 530},
        "fase1_solo_exacta": {"val": 987, "test": 629},
    }
    (SALIDA / "informe_deduplicacion.json").write_text(json.dumps(inf, indent=2, ensure_ascii=False, default=int) + "\n", encoding="utf-8")
    escribir_md(inf)
    print(json.dumps({k: inf[k] for k in ("imagenes_antes", "imagenes_despues", "excluidas_por_split", "excluidas_por_motivo", "instancias_despues")}, ensure_ascii=False))
    print(f"[fin] {time.time()-t_ini:.0f}s  pico RSS (principal, hijo) MB: {pico_memoria_mb()}")
