"""Reúne en cifras.json los números que usa la presentación final.

Lee los informes que generan 06_agregar_semillas.py (agregado) y 08_sensibilidad_similitud.py
(sensibilidad), más la evaluación de la fuga (07). Así la presentación no lleva cifras copiadas a
mano: al cambiar de 2 a 4 semillas basta con volver a correr este script y generar.js.

Uso (desde TRABAJO GRUPAL/):
    python3 doc-borrador/presentacion_final/cifras.py \
        --agregado experimento/resultados_semillas/agregado \
        --sensibilidad experimento/resultados_semillas/sensibilidad
"""
import argparse
import csv
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EXP = AQUI.parent.parent / "experimento"
MODELOS = ["yolov8n", "yolo11n", "yolo26n"]


def leer_tabla(ruta):
    t = {}
    for r in csv.DictReader(open(ruta, encoding="utf-8")):
        t[(r["modelo"], r["metrica"])] = {k: float(r[k]) for k in ("media", "sd", "min", "max", "n")}
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agregado", default=str(EXP / "resultados_semillas/agregado"))
    ap.add_argument("--sensibilidad", default=str(EXP / "resultados_semillas/sensibilidad"))
    ap.add_argument("--fuga", default=str(EXP / "evaluacion_fuga/resultados_paso1.csv"))
    ap.add_argument("--salida", default=str(AQUI / "cifras.json"))
    a = ap.parse_args()

    agr, sen = Path(a.agregado), Path(a.sensibilidad)
    tab = leer_tabla(agr / "tabla_por_modelo.csv")
    n_sem = int(tab[("yolo26n", "mAP50-95")]["n"])
    semillas = sorted({int(r["semilla"]) for r in csv.DictReader(open(sen / "metricas_por_subconjunto.csv"))})

    def m(mod, met):
        return tab[(mod, met)]["media"]

    def sd(mod, met):
        return tab[(mod, met)]["sd"]

    out = {"n_semillas": n_sem, "semillas": semillas, "modelos": MODELOS}

    # Tabla principal
    out["tabla"] = {
        mod: {met: [m(mod, met), sd(mod, met)] for met in ("mAP50-95", "mAP50", "AP50-95_chaleco", "AP50-95_casco")}
        for mod in MODELOS
    }

    # Diferencias con IC bootstrap (ámbito combinado)
    dif = {}
    for r in csv.DictReader(open(agr / "bootstrap_pareado.csv", encoding="utf-8")):
        if r["ambito"] == "combinado":
            dif[f'{r["metrica"]}|{r["a"]}-{r["b"]}'] = [float(r["dif_puntual"]), float(r["ic95_inf"]), float(r["ic95_sup"])]
    out["bootstrap"] = dif

    # Victorias por semilla (primer puesto en mAP50-95)
    vic = {}
    for r in csv.DictReader(open(agr / "orden_por_semilla_victorias.csv", encoding="utf-8")):
        vic[r.get("metrica", "")] = r
    out["victorias_raw"] = vic

    # Por clase y tamaño
    out["tamano"] = {
        mod: {f"{c}_{t}": m(mod, f"AP50-95_{c}_{t}") for c in ("casco", "chaleco") for t in ("small", "medium", "large")}
        for mod in MODELOS
    }

    # Umbral y conteo
    out["umbral"] = {
        mod: {
            "tau_f2": m(mod, "tau_f2"),
            "R_v_025": m(mod, "R_chaleco_0_25"), "R_v_tau": m(mod, "R_chaleco_tau"),
            "P_v_025": m(mod, "P_chaleco_0_25"), "P_v_tau": m(mod, "P_chaleco_tau"),
            "R_c_025": m(mod, "R_casco_0_25"), "R_c_tau": m(mod, "R_casco_tau"),
            "MAE_c_tau": m(mod, "MAE_conteo_casco"), "MAE_v_tau": m(mod, "MAE_conteo_chaleco"),
            "MAE_c_min": m(mod, "MAE_conteo_casco_tau_min_mae"), "MAE_v_min": m(mod, "MAE_conteo_chaleco_tau_min_mae"),
            "MAE_c_lb": m(mod, "MAE_conteo_casco_linea_base"), "MAE_v_lb": m(mod, "MAE_conteo_chaleco_linea_base"),
        }
        for mod in MODELOS
    }

    # Sensibilidad: mAP50-95 medio por subconjunto
    acc = {}
    tam = {}
    for r in csv.DictReader(open(sen / "metricas_por_subconjunto.csv", encoding="utf-8")):
        acc.setdefault((r["subconjunto"], r["modelo"]), []).append(float(r["mAP50-95"]))
        tam[r["subconjunto"]] = int(r["imagenes"])
    subs = list(dict.fromkeys(k[0] for k in acc))
    out["sensibilidad"] = {
        "subconjuntos": subs,
        "imagenes": tam,
        "mAP50-95": {s: {mod: sum(acc[(s, mod)]) / len(acc[(s, mod)]) for mod in MODELOS} for s in subs},
        "bootstrap_lejano": json.load(open(sen / "resumen_bootstrap.json", encoding="utf-8")),
    }

    # Errores con τ (matriz de confusión) y variante sin NMS, desde el JSON de cada semilla
    # (06 no los agrega). Fila «chaleco» de la matriz: columna «fondo» = no detectados.
    js = {s: json.load(open(EXP / f"resultados_semillas/semilla_{s}/resultados_semilla_{s}.json", encoding="utf-8"))
          for s in semillas}
    y26 = {s: js[s]["modelos"]["yolo26n"] for s in semillas}
    out["errores"] = {
        "matriz_s42": y26[42]["matriz_confusion_test"] if 42 in y26 else None,
        "chaleco_no_detectado": {s: y26[s]["matriz_confusion_test"]["conteos"][1][2] for s in semillas},
        "chaleco_como_casco": {s: y26[s]["matriz_confusion_test"]["conteos"][1][0] for s in semillas},
        "chalecos_test": sum(y26[semillas[0]]["matriz_confusion_test"]["conteos"][1]),
        "sin_nms_mAP50-95": [y26[s]["test_variante_nms_false"]["mAP50-95"] for s in semillas],
    }

    # Fuga (pesos del parcial, test original)
    fuga = {}
    for r in csv.DictReader(open(a.fuga, encoding="utf-8")):
        fuga.setdefault(r["conjunto"], {})[r["modelo"]] = {"mAP50": float(r["mAP50"]), "mAP50-95": float(r["mAP50_95"])}
    out["fuga"] = fuga

    Path(a.salida).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{a.salida}: {n_sem} semillas {semillas}")


if __name__ == "__main__":
    main()
