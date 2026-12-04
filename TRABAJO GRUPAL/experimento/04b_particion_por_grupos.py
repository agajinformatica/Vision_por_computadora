#!/usr/bin/env python3
"""
Partición por GRUPOS (componentes conexas) sin fuga entre train/val/test.

Grupos: unión transitiva (union-find) sobre las 20 944 imágenes con TODAS las aristas del criterio de 04:
  (a) md5 idéntico;
  (b) dHash 64 bits con Hamming <= 8 y RMS de miniaturas 32x32 <= 0.10;
  (c) coseno >= 0.88 entre embeddings ResNet50 (ImageNet), máximo de orig·orig, flip·orig y orig·flip.
Un grupo = una componente conexa; nunca se parte entre splits.

Asignación (determinista, semilla 42):
  * grupos de más de 300 imágenes -> train obligatoriamente;
  * el resto se reparte con un algoritmo voraz de déficit ponderado y una búsqueda local:
      - vector de rasgos por grupo: imágenes, instancias de casco, de chaleco, imágenes con chaleco e
        imágenes por fuente (roboflow, construction-ppe, chv);
      - objetivo por split = 70/15/15 % del total de cada rasgo;
      - coste J = suma sobre split y rasgo de peso * ((acumulado - objetivo) / objetivo)^2;
      - voraz: grupos por tamaño decreciente (empates barajados con la semilla); cada grupo va al split
        que menos aumenta J (equivale a llenar el mayor déficit ponderado);
      - búsqueda local: movimientos de un grupo y permutas de pares entre splits mientras J baje.
  * Restricciones verificadas al final: val y test entre 14 y 16 % de las imágenes, razón casco:chaleco
    dentro de +-10 % relativo de la global, las tres fuentes presentes, train >= 12 801.

Salida en particiones_grupos/: train.txt, val.txt, test.txt (ruta con la carpeta FÍSICA original),
grupos.csv, informe.json, INFORME.md. Reutiliza los cachés de 04 (variable EPP_CACHE).

Uso (desde experimento/), con el venv de 04:
    systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0 \\
        ~/.cache/epp_vc/venv_dedup/bin/python 04b_particion_por_grupos.py
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "3")          # como máximo 3 hilos de álgebra lineal
import csv, hashlib, importlib, json, sys, time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
d4 = importlib.import_module("04_deduplicar_particiones")   # reutiliza hashes, embeddings y utilidades

AQUI = d4.AQUI
SALIDA = AQUI / "particiones_grupos"
SPLITS = ["train", "val", "test"]
FUENTES = ["roboflow", "construction-ppe", "chv"]
UMBRAL_COS = d4.UMBRAL_ESCENA       # 0.88
SEMILLA = 42
GRUPO_GRANDE = 300
PROP = {"train": 0.70, "val": 0.15, "test": 0.15}
MIN_TRAIN = 12801
FLIP_ALL = d4.EMB_DIR / "flip_all.npy"
FLIP_PROG = d4.EMB_DIR / "progreso_flip_all.json"


# ------------------------------------------------------------ embeddings volteados de TODAS las imágenes
def flip_todos(filas, EF, pos):
    """Embeddings del reflejo horizontal de las N imágenes (memmap f16, reanudable).
    Las filas de val/test se copian del caché de 04; solo se calculan las de train."""
    import torch, torchvision
    from concurrent.futures import ThreadPoolExecutor
    n = len(filas)
    huella = hashlib.md5("|".join(f["archivo"] for f in filas).encode()).hexdigest()
    tr = [i for i, f in enumerate(filas) if f["destino"] == "train"]
    hecho = 0
    if FLIP_ALL.exists() and FLIP_PROG.exists():
        pr = json.loads(FLIP_PROG.read_text())
        if pr.get("huella") == huella:
            hecho = pr["hecho"]
    F = np.lib.format.open_memmap(FLIP_ALL, mode="r+" if hecho else "w+", dtype=np.float16, shape=(n, d4.DIM))
    if not hecho:
        for i, k in pos.items():
            F[i] = EF[k]
        F.flush()
        FLIP_PROG.write_text(json.dumps({"huella": huella, "hecho": 0}))
    if hecho >= len(tr):
        print("[flip] caché reutilizado"); return np.asarray(F)
    torch.set_num_threads(2); torch.manual_seed(0)
    modelo = torchvision.models.resnet50(weights=torchvision.models.ResNet50_Weights.IMAGENET1K_V1)
    modelo.fc = torch.nn.Identity(); modelo.eval()
    media = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1); sd = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
    t0 = time.time()
    with ThreadPoolExecutor(1) as ex, torch.inference_mode():
        for a in range(hecho, len(tr), d4.LOTE):
            idxs = tr[a:a + d4.LOTE]
            arrs = list(ex.map(d4._cargar_tensor, [str(d4.UNIF / filas[i]["destino"] / "images" / filas[i]["archivo"]) for i in idxs]))
            x = (torch.from_numpy(np.stack(arrs)).permute(0, 3, 1, 2).float() / 255 - media) / sd
            e = torch.nn.functional.normalize(modelo(x.flip(-1)), dim=1).numpy().astype(np.float16)
            F[idxs] = e
            if (a // d4.LOTE) % 40 == 39 or a + d4.LOTE >= len(tr):
                F.flush()
                FLIP_PROG.write_text(json.dumps({"huella": huella, "hecho": min(a + d4.LOTE, len(tr))}))
                print(f"[flip] {min(a + d4.LOTE, len(tr))}/{len(tr)}  {time.time()-t0:.0f}s", flush=True)
    return np.asarray(F)


# ------------------------------------------------------------ aristas
def bloques_coseno(E32, F32, umbral, bloque=256):
    """Genera (i, j, sim) para todos los pares i<j con sim >= umbral, sim = max(Ei·Ej, Fi·Ej, Ei·Fj)."""
    n = len(E32)
    Et, Ft = E32.T.copy(), F32.T.copy()
    for a in range(0, n, bloque):
        b = min(a + bloque, n)
        S = np.maximum(E32[a:b] @ Et, F32[a:b] @ Et)
        np.maximum(S, E32[a:b] @ Ft, out=S)
        ii, jj = np.nonzero(S >= umbral)
        m = jj > ii + a
        yield ii[m] + a, jj[m], S[ii[m], jj[m]]


class UnionFind:
    def __init__(self, n):
        self.p = np.arange(n, dtype=np.int64)

    def comprimir(self):
        while True:
            q = self.p[self.p]
            if (q == self.p).all():
                return
            self.p = q

    def unir(self, i, j):
        """Une pares (vectores); filtra primero los ya unidos y recorre solo el resto."""
        self.comprimir()
        m = self.p[i] != self.p[j]
        for a, b in zip(i[m].tolist(), j[m].tolist()):
            ra, rb = a, b
            while self.p[ra] != ra: ra = int(self.p[ra])
            while self.p[rb] != rb: rb = int(self.p[rb])
            if ra != rb:
                if ra < rb: self.p[rb] = ra
                else: self.p[ra] = rb
        self.comprimir()


def aristas_exactas(dh, md5, T):
    """Aristas (a) md5 idéntico y (b) dHash<=8 con RMS<=0.10, como en 04."""
    ci, cj, cd = d4.pares_candidatos(dh, d4.UMBRAL_HAMMING)
    cr = d4.rms_pares(T, ci, cj)
    es_md5 = md5[ci] == md5[cj]
    # md5 idénticos (por si algún par escapara al filtro de Hamming, imposible pero barato de comprobar)
    grupos = defaultdict(list)
    for i, h in enumerate(md5.tolist()):
        grupos[h].append(i)
    mi, mj = [], []
    for v in grupos.values():
        for k in range(1, len(v)):
            mi.append(v[0]); mj.append(v[k])
    ok = es_md5 | (cr <= d4.UMBRAL_RMS)
    return (ci[ok], cj[ok]), (np.array(mi, np.int64), np.array(mj, np.int64)), (ci, cj, cr, es_md5)


# ------------------------------------------------------------ asignación
def asignar(comp, tam, rasgos, rng):
    """Voraz de déficit ponderado + búsqueda local. rasgos: (n_grupos, K). Devuelve array split_idx por grupo."""
    G = rasgos.sum(0)
    objetivo = np.stack([PROP[s] * G for s in SPLITS])                 # (3, K)
    pesos = np.array([10.0, 1.0, 3.0, 1.0, 1.5, 1.5, 1.5])             # img, casco, chaleco, img c/chaleco, 3 fuentes
    acum = np.zeros_like(objetivo)
    asg = np.full(len(tam), -1)
    forzados = np.nonzero(tam > GRUPO_GRANDE)[0]
    asg[forzados] = 0
    for g in forzados:
        acum[0] += rasgos[g]
    libres = np.nonzero(tam <= GRUPO_GRANDE)[0]
    orden = libres[np.lexsort((rng.random(len(libres)), -tam[libres]))]   # tamaño desc, empates barajados

    def coste(ac):
        return float((pesos * ((ac - objetivo) / objetivo) ** 2).sum())

    for g in orden:
        mejor, ms = None, 0
        for s in range(3):
            a2 = acum.copy(); a2[s] += rasgos[g]
            c = coste(a2)
            if mejor is None or c < mejor:
                mejor, ms = c, s
        asg[g] = ms; acum[ms] += rasgos[g]
    J = coste(acum)
    # búsqueda local: movimientos y permutas
    for _ in range(30):
        mejora = False
        for g in rng.permutation(libres):
            s0 = asg[g]
            for s in range(3):
                if s == s0: continue
                a2 = acum.copy(); a2[s0] -= rasgos[g]; a2[s] += rasgos[g]
                c = coste(a2)
                if c < J - 1e-12:
                    acum, J, asg[g] = a2, c, s; s0 = s; mejora = True
        if not mejora:
            break
    for _ in range(60000):
        g1, g2 = rng.choice(libres, 2, replace=False)
        s1, s2 = asg[g1], asg[g2]
        if s1 == s2: continue
        a2 = acum.copy(); d = rasgos[g1] - rasgos[g2]
        a2[s1] -= d; a2[s2] += d
        c = coste(a2)
        if c < J - 1e-12:
            acum, J = a2, c; asg[g1], asg[g2] = s2, s1
    return asg, acum, objetivo, J


def leer_etiquetas(filas):
    """(casco, chaleco) por imagen leyendo las etiquetas YOLO de dataset_unificado."""
    cas = np.zeros(len(filas), np.int32); cha = np.zeros(len(filas), np.int32)
    for i, f in enumerate(filas):
        et = d4.UNIF / f["destino"] / "labels" / (Path(f["archivo"]).stem + ".txt")
        for linea in et.read_text().splitlines():
            if linea.strip():
                c = int(linea.split()[0])
                if c == 0: cas[i] += 1
                elif c == 1: cha[i] += 1
    return cas, cha


def resumen_split(filas, cas, cha, sp_nuevo):
    """Imágenes, instancias por clase e imágenes con cada clase, por split y fuente."""
    fuente = np.array([f["fuente"] for f in filas])
    out = {}
    for s in SPLITS:
        out[s] = {}
        for nombre, m in [("total", np.ones(len(filas), bool))] + [(fu, fuente == fu) for fu in FUENTES]:
            k = (sp_nuevo == s) & m
            out[s][nombre] = {"imagenes": int(k.sum()), "casco": int(cas[k].sum()), "chaleco": int(cha[k].sum()),
                              "imagenes_con_casco": int((cas[k] > 0).sum()), "imagenes_con_chaleco": int((cha[k] > 0).sum())}
    return out


if __name__ == "__main__":
    t_ini = time.time()
    filas = d4.cargar_manifiesto()
    n = len(filas)
    md5, dh, ph, th, err = d4.calcular_hashes(filas)
    E, EF, pos = d4.calcular_embeddings(filas)            # orig de todas + flip de val/test (cachés de 04)
    FA = flip_todos(filas, EF, pos)                         # flip de todas (caché nuevo, reanudable)
    del EF
    split0 = np.array([f["destino"] for f in filas]); fuente = np.array([f["fuente"] for f in filas])
    archivo = np.array([f["archivo"] for f in filas])
    T = d4.miniaturas_norm(th)

    # ---- 1) grafo y componentes
    (ei, ej), (mi, mj), (ci, cj, cr, cmd5) = aristas_exactas(dh, md5, T)
    uf = UnionFind(n)
    uf.unir(mi, mj); uf.unir(ei, ej)
    print(f"[aristas] md5: {len(mi)}  dHash+RMS: {len(ei)}")
    E32, F32 = E.astype(np.float32), FA.astype(np.float32)
    n_cos = 0; t0 = time.time()
    for ii, jj, ss in bloques_coseno(E32, F32, UMBRAL_COS):
        n_cos += len(ii); uf.unir(ii, jj)
    print(f"[aristas] coseno>={UMBRAL_COS}: {n_cos}  ({time.time()-t0:.0f}s)")
    uf.comprimir()
    raiz = uf.p
    # ids de grupo estables: tamaño desc, luego primer archivo
    comps = defaultdict(list)
    for i, r in enumerate(raiz.tolist()):
        comps[r].append(i)
    lista = sorted(comps.values(), key=lambda v: (-len(v), min(archivo[v])))
    gid = np.empty(n, np.int64)
    for k, v in enumerate(lista):
        gid[v] = k
    tam = np.array([len(v) for v in lista])
    print(f"[grupos] {len(lista)} componentes; mayores: {tam[:6].tolist()}; sueltas: {(tam == 1).sum()}")

    # ---- 2) asignación
    cas, cha = leer_etiquetas(filas)
    X = np.zeros((n, 7))
    X[:, 0] = 1; X[:, 1] = cas; X[:, 2] = cha; X[:, 3] = cha > 0
    for k, fu in enumerate(FUENTES):
        X[:, 4 + k] = fuente == fu
    rasgos = np.zeros((len(lista), 7))
    np.add.at(rasgos, gid, X)
    rng = np.random.default_rng(SEMILLA)
    asg, acum, objetivo, J = asignar(None, tam, rasgos, rng)
    sp_nuevo = np.array(SPLITS)[asg[gid]]
    print(f"[asignación] J={J:.5f}  imágenes por split: {[int((sp_nuevo == s).sum()) for s in SPLITS]}")

    # ---- 3) salidas
    SALIDA.mkdir(exist_ok=True)
    for s in SPLITS:
        lineas = sorted(f"{split0[i]}/images/{archivo[i]}" for i in np.nonzero(sp_nuevo == s)[0])
        (SALIDA / f"{s}.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    with open(SALIDA / "grupos.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["archivo", "fuente", "split_original", "split_nuevo", "grupo", "tamano_grupo"])
        for i in np.argsort(archivo, kind="stable"):
            w.writerow([archivo[i], fuente[i], split0[i], sp_nuevo[i], f"g{gid[i]+1:05d}", int(tam[gid[i]])])

    # ---- 4) autoverificación desde cero: aristas entre splits distintos, por criterio
    ver = {}
    cruz = sp_nuevo[ci] != sp_nuevo[cj]
    gm = defaultdict(set)
    for i, h in enumerate(md5.tolist()):
        gm[h].add(sp_nuevo[i])
    ver["md5_identico"] = int(sum(1 for v in gm.values() if len(v) > 1))
    ver["dhash8_y_rms"] = int((cruz & (cmd5 | (cr <= d4.UMBRAL_RMS))).sum())
    cos_cruce = 0; cos_total = 0
    for ii, jj, ss in bloques_coseno(E32, F32, UMBRAL_COS):
        cos_total += len(ii); cos_cruce += int((sp_nuevo[ii] != sp_nuevo[jj]).sum())
    ver["coseno_088"] = cos_cruce
    ver["aristas_coseno_totales"] = cos_total
    ver["aristas_dhash_rms_totales"] = int((cmd5 | (cr <= d4.UMBRAL_RMS)).sum())
    ver["total_aristas_entre_splits"] = ver["md5_identico"] + ver["dhash8_y_rms"] + ver["coseno_088"]
    print("[autoverificación]", ver)

    # ---- 5) informe
    res = resumen_split(filas, cas, cha, sp_nuevo)
    totn = {s: res[s]["total"]["imagenes"] for s in SPLITS}
    rz = {s: (res[s]["total"]["casco"] / res[s]["total"]["chaleco"]) for s in SPLITS}
    rglob = cas.sum() / cha.sum()
    rel = {s: rz[s] / rglob - 1 for s in SPLITS}
    pf = {s: {fu: res[s][fu]["imagenes"] / sum(res[t][fu]["imagenes"] for t in SPLITS) for fu in FUENTES} for s in SPLITS}
    cambiadas = int((sp_nuevo != split0).sum())
    mov = Counter(f"{a}->{b}" for a, b in zip(split0, sp_nuevo) if a != b)
    cubetas = [(1, 1), (2, 2), (3, 5), (6, 10), (11, 50), (51, 300), (301, 10 ** 9)]
    dist = {f"{lo}-{hi if hi < 10**9 else 'max'}": {"grupos": int(((tam >= lo) & (tam <= hi)).sum()),
                                                  "imagenes": int(tam[(tam >= lo) & (tam <= hi)].sum())} for lo, hi in cubetas}
    restr = {
        "val_test_entre_14_y_16_pct": all(0.14 <= totn[s] / n <= 0.16 for s in ("val", "test")),
        "razon_casco_chaleco_global": round(float(rglob), 4),
        "razon_por_split": {s: round(float(rz[s]), 4) for s in SPLITS},
        "desviacion_relativa_razon": {s: round(float(rel[s]), 4) for s in SPLITS},
        "razon_dentro_de_10pct": all(abs(rel[s]) <= 0.10 for s in SPLITS),
        "tres_fuentes_en_val_y_test": all(res[s][fu]["imagenes"] > 0 for s in ("val", "test") for fu in FUENTES),
        "train_mayor_igual_12801": totn["train"] >= MIN_TRAIN,
        "ceros_aristas_entre_splits": ver["total_aristas_entre_splits"] == 0,
    }
    inf = {"criterio_grupos": {"md5": True, "dhash_hamming_max": d4.UMBRAL_HAMMING, "rms_max": d4.UMBRAL_RMS,
                               "coseno_min": UMBRAL_COS, "embedding": "ResNet50 ImageNet, TTA volteo (max de orig·orig, flip·orig, orig·flip)"},
           "semilla": SEMILLA, "grupo_grande_a_train": GRUPO_GRANDE,
           "n_grupos": len(lista), "mayores_grupos": tam[:8].tolist(), "grupos_sueltos": int((tam == 1).sum()),
           "distribucion_tamanos_grupo": dist,
           "por_split_y_fuente": res, "proporcion_de_cada_fuente_por_split": {s: {fu: round(v, 4) for fu, v in pf[s].items()} for s in SPLITS},
           "proporcion_imagenes": {s: round(totn[s] / n, 4) for s in SPLITS},
           "imagenes_que_cambian_de_split": cambiadas, "movimientos": dict(mov),
           "restricciones": restr, "autoverificacion_aristas_entre_splits": ver, "coste_J": round(J, 6),
           "pico_rss_mb": d4.pico_memoria_mb()}
    (SALIDA / "informe.json").write_text(json.dumps(inf, indent=2, ensure_ascii=False, default=int) + "\n", encoding="utf-8")
    L = ["# Partición por grupos (sin fuga)\n",
         "Generado por `04b_particion_por_grupos.py` (semilla 42). Grupo = componente conexa del grafo cuyas aristas son: "
         f"md5 idéntico, dHash <= {d4.UMBRAL_HAMMING} con RMS <= {d4.UMBRAL_RMS}, o coseno >= {UMBRAL_COS} (ResNet50 ImageNet, máximo orig·orig / flip·orig / orig·flip).\n",
         "## Método de asignación\n",
         f"1. Grupos de más de {GRUPO_GRANDE} imágenes van a train (obligatorio).",
         "2. Rasgos por grupo: imágenes, instancias de casco, de chaleco, imágenes con chaleco, imágenes por fuente. Objetivo por split: 70/15/15 % del total de cada rasgo.",
         "3. Coste J = suma de peso x ((acumulado - objetivo)/objetivo)^2 (pesos: imágenes 10, casco 1, chaleco 3, imágenes con chaleco 1, fuentes 1.5).",
         "4. Voraz: grupos por tamaño decreciente (empates barajados con la semilla); cada grupo al split que menos sube J (el de mayor déficit ponderado).",
         "5. Búsqueda local: mover grupos y permutar pares entre splits mientras J baje (determinista con la semilla).\n",
         f"Grupos: {len(lista)}; mayores {tam[:8].tolist()}; sueltos {int((tam == 1).sum())}.\n",
         "## Distribución de tamaños de grupo\n", "| tamaño | grupos | imágenes |\n|---|---|---|"]
    for k, v in dist.items():
        L.append(f"| {k} | {v['grupos']} | {v['imagenes']} |")
    L += ["\n## Por split y fuente (imágenes / casco / chaleco / imgs con casco / imgs con chaleco)\n",
          "| split | fuente | imágenes | casco | chaleco | imgs con casco | imgs con chaleco |\n|---|---|---|---|---|---|---|"]
    for s in SPLITS:
        for nombre in ["total"] + FUENTES:
            r = res[s][nombre]
            L.append(f"| {s} | {nombre} | {r['imagenes']} | {r['casco']} | {r['chaleco']} | {r['imagenes_con_casco']} | {r['imagenes_con_chaleco']} |")
    L += [f"\nProporción de imágenes: {inf['proporcion_imagenes']}. Proporción de cada fuente por split: {inf['proporcion_de_cada_fuente_por_split']}.",
          f"\nImágenes que cambian de split respecto al original: {cambiadas} ({mov}).\n",
          "## Restricciones\n"] + [f"- {k}: {v}" for k, v in restr.items()]
    L += ["\n## Autoverificación (recalculada desde cero con los splits nuevos)\n",
          f"Aristas entre splits distintos: md5 {ver['md5_identico']}, dHash+RMS {ver['dhash8_y_rms']}, coseno {ver['coseno_088']} "
          f"(total {ver['total_aristas_entre_splits']}). Aristas totales del corpus: dHash+RMS {ver['aristas_dhash_rms_totales']}, coseno {ver['aristas_coseno_totales']}."]
    (SALIDA / "INFORME.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(json.dumps({"imagenes": totn, "restricciones": restr}, ensure_ascii=False))
    print(f"[fin] {time.time()-t_ini:.0f}s  pico RSS MB: {d4.pico_memoria_mb()}")
