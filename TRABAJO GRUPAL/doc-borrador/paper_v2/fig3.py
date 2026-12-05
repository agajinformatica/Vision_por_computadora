import sys
from pathlib import Path
from ultralytics import YOLO
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as pa
from PIL import Image
R=Path("dataset_unificado"); m=YOLO("despliegue/pesos/best.pt")
COL={0:"#E69F00",1:"#009E9A"}; NOM={0:"casco",1:"chaleco"}
filas=[(sys.argv[1],"Acierto: casco y chaleco\nde todos los trabajadores"),(sys.argv[2],"Fallo: chaleco anotado\nno detectado")]
fig,ax=plt.subplots(2,2,figsize=(10,7.2))
let="abcd";k=0
for i,(rel,et) in enumerate(filas):
    img=Image.open(R/rel).convert("RGB");W,H=img.size
    lab=Path(str(R/rel.replace("images","labels")).rsplit(".",1)[0]+".txt")
    gt=[]
    for l in open(lab):
        c,x,y,w,h=map(float,l.split());gt.append((int(c),(x-w/2)*W,(y-h/2)*H,w*W,h*H,None))
    r=m.predict(img,conf=0.13,verbose=False)[0]
    pr=[(int(c),b[0],b[1],b[2]-b[0],b[3]-b[1],float(p)) for c,b,p in zip(r.boxes.cls.tolist(),r.boxes.xyxy.tolist(),r.boxes.conf.tolist())]
    for j,(cajas,tit) in enumerate([(gt,"Anotación de referencia"),(pr,"Predicción de YOLO26n (τ = 0,13)")]):
        a=ax[i][j];a.imshow(img);a.set_xticks([]);a.set_yticks([])
        a.set_title(f"({let[k]}) {tit}",fontsize=11);k+=1
        for c,x,y,w,h,p in cajas:
            a.add_patch(pa.Rectangle((x,y),w,h,fill=False,lw=2.2,ec=COL[c]))
            t=NOM[c]+("" if p is None else f" {p:.2f}".replace(".",","))
            a.text(x,y-2,t,color="white",fontsize=8.5,va="bottom",bbox=dict(fc=COL[c],ec="none",pad=1.2))
        if j==0: a.set_ylabel(et,fontsize=10)
plt.tight_layout();plt.savefig(sys.argv[3],dpi=200,bbox_inches="tight");print(rel)
