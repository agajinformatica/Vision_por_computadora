import json,sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.ticker
d=json.load(open("resultados_semillas/semilla_42/resultados_semilla_42.json"))
fig,axs=plt.subplots(1,3,figsize=(11,3.6))
et=["casco","chaleco","fondo"]
for a,(k,n) in zip(axs,[("yolov8n","YOLOv8n"),("yolo11n","YOLO11n"),("yolo26n","YOLO26n")]):
    mc=d["modelos"][k]["matriz_confusion_test"]; C=np.array(mc["conteos"],float)
    N=C/np.maximum(C.sum(1,keepdims=True),1); N[2,2]=np.nan
    im=a.imshow(np.nan_to_num(N,nan=0),cmap="Blues",vmin=0,vmax=1)
    for i in range(3):
        for j in range(3):
            if i==2 and j==2: continue
            v=N[i,j];c="white" if v>0.55 else "black"
            a.text(j,i,f"{int(C[i,j])}\n({v:.2f})".replace(".",","),ha="center",va="center",fontsize=9,color=c)
    a.set_xticks(range(3),et);a.set_yticks(range(3),et if k=="yolov8n" else []);a.set_xlabel("Predicho")
    if k=="yolov8n": a.set_ylabel("Real")
    a.set_title(f"{n} · τ = {mc['tau']:.3g}".replace(".",","),fontsize=11)
cb=fig.colorbar(im,ax=axs,fraction=0.02,pad=0.02);cb.ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,_:f"{v:.1f}".replace(".",",")))
import matplotlib.ticker
plt.savefig(sys.argv[1],dpi=200,bbox_inches="tight")
for k in ("yolov8n","yolo11n","yolo26n"): print(k,d["modelos"][k]["matriz_confusion_test"]["tau"],d["modelos"][k]["matriz_confusion_test"]["conteos"])
