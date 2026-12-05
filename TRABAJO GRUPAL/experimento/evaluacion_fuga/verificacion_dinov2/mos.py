import json,numpy as np
from PIL import Image,ImageDraw
E0="/run/media/ajag/F48E5C6B8E5C287E/MAESTRIA/vision por computadora/TRABAJO GRUPAL/experimento/"
R=E0+'dataset_unificado/'
d=json.load(open('res.json'));P=d['paths'];SP=['train','val','test']
def mosaic(pairs,out,cols=3,w=200):
    rows=(len(pairs)+cols-1)//cols
    W=cols*(2*w+10);H=rows*(w+16)
    c=Image.new('RGB',(W,H),'white');dr=ImageDraw.Draw(c)
    for k,(q,j,s) in enumerate(pairs):
        x=(k%cols)*(2*w+10);y=(k//cols)*(w+16)
        for o,i in enumerate((q,j)):
            im=Image.open(R+P[i]).convert('RGB').resize((w,w))
            c.paste(im,(x+o*w,y+16))
        dr.text((x+2,y+2),f"#{k} s={s:.3f} {SP[d['sp'][q]]}:{P[q].split('/')[-1][:14]} | {SP[d['sp'][j]]}",fill='black')
    c.save(out)
import sys
for name in('test','val'):
    r=d[name];q=np.array(r['q']);s=np.array(r['s']);j=np.array(r['j'])
    o=np.argsort(-s)
    [mosaic([(q[i],j[i],s[i]) for i in o[h*24:h*24+24]],f'mos_{name}_top48_{h+1}.png') for h in (0,1)]
    # bandas por percentil: 4 bandas, 12 pares c/u
    for b,pc in enumerate((90,70,50,25)):
        pos=int(len(o)*(100-pc)/100)
        sel=o[pos:pos+12]
        mosaic([(q[i],j[i],s[i]) for i in sel],f'mos_{name}_banda{b+1}_p{pc}.png')
        print(name,'banda',b+1,'p',pc,'sim',s[sel].min().round(3),s[sel].max().round(3))
