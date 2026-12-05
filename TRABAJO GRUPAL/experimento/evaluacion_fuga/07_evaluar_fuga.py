# Paso 1: mide cuánto inflaba la fuga el mAP de los modelos del paper (semilla 42, ultralytics 8.4.226, CPU)
import json, sys, time, csv
from pathlib import Path
from ultralytics import YOLO
P = Path(sys.argv[1]); E = Path(sys.argv[2])
filas = []
for conj in ('completo', 'estricto', 'copias'):
    for m in ('yolov8n', 'yolo11n', 'yolo26n'):
        t0 = time.time()
        r = YOLO(str(E / f'{m}_best.pt')).val(data=str(P / f'data_{conj}.yaml'), split='test', imgsz=640, batch=8,
                                            workers=0, device='cpu', conf=0.001, iou=0.7, plots=False, verbose=False,
                                            project=str(P / 'runs'), name=f'{m}_{conj}', exist_ok=True)
        b = r.box
        f = dict(conjunto=conj, modelo=m, instancias=[int(x) for x in r.nt_per_class], mAP50=round(float(b.map50), 4), mAP50_95=round(float(b.map), 4),
                 AP50_casco=round(float(b.ap50[0]), 4), AP50_chaleco=round(float(b.ap50[1]), 4),
                 AP50_95_casco=round(float(b.ap[0]), 4), AP50_95_chaleco=round(float(b.ap[1]), 4),
                 P=round(float(b.mp), 4), R=round(float(b.mr), 4), seg=round(time.time() - t0, 1))
        print(f, flush=True); filas.append(f)
        json.dump(filas, open(P / 'resultados_paso1.json', 'w'), indent=1)
with open(P / 'resultados_paso1.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
