import hashlib,collections
E0="/run/media/ajag/F48E5C6B8E5C287E/MAESTRIA/vision por computadora/TRABAJO GRUPAL/experimento/"
R=E0+'dataset_unificado/'
h=collections.defaultdict(list)
for s in('train','val','test'):
    for l in open(E0+f'particiones_grupos/{s}.txt'):
        p=l.strip()
        if p: h[hashlib.md5(open(R+p,'rb').read()).hexdigest()].append((s,p))
cross=[v for v in h.values() if len({s for s,_ in v})>1]
print('grupos md5 con >1',sum(len(v)>1 for v in h.values()),'cruzan splits',len(cross))
for v in cross[:20]:print(v)
import json;json.dump(cross,open('md5_cross.json','w'))
