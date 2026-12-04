import glob,numpy as np,json,torch
E0="/run/media/ajag/F48E5C6B8E5C287E/MAESTRIA/vision por computadora/TRABAJO GRUPAL/experimento/"
paths=[];sp=[]
for i,s in enumerate(('train','val','test')):
    L=[l.strip() for l in open(E0+f'particiones_grupos/{s}.txt') if l.strip()];paths+=L;sp+=[i]*len(L)
sp=np.array(sp)
E=np.concatenate([np.load(f) for f in sorted(glob.glob('chunks/*.npy'))]).astype(np.float32)
assert len(E)==len(paths),len(E)
a=E[:,:384];b=E[:,384:]
n=lambda x:x/np.linalg.norm(x,axis=1,keepdims=True)
a=torch.from_numpy(n(a));b=torch.from_numpy(n(b))
def nn(q,ref):
    best=torch.full((len(q),),-2.);arg=torch.zeros(len(q),dtype=torch.long)
    for i in range(0,len(q),512):
        s=torch.maximum(q[i:i+512]@ref.T,b[q_idx[i:i+512]]@ref.T) if False else None
    return best,arg
def search(qi,ri):
    A=a[qi];B=b[qi];RA=a[ri]
    S=[];I=[]
    for i in range(0,len(qi),256):
        s=torch.maximum(A[i:i+256]@RA.T,B[i:i+256]@RA.T)
        v,j=s.max(1);S.append(v);I.append(torch.from_numpy(ri)[j])
    return torch.cat(S).numpy(),torch.cat(I).numpy()
tr=np.where(sp==0)[0];va=np.where(sp==1)[0];te=np.where(sp==2)[0]
res={}
res['test']=search(te,np.concatenate([tr,va]))
res['val']=search(va,tr)
# referencia: dentro de train (excluyendo uno mismo) muestra
rng=np.random.default_rng(0);smp=rng.choice(tr,3000,replace=False)
A=a[smp];B=b[smp];RA=a[tr];S=[]
for i in range(0,3000,250):
    s=torch.maximum(A[i:i+250]@RA.T,B[i:i+250]@RA.T)
    for k,g in enumerate(smp[i:i+250]): s[k,int(np.searchsorted(tr,g))]=-2
    S.append(s.max(1).values)
tt=torch.cat(S).numpy()
print('train->train(excl self) pctiles 5/25/50/75/95',np.percentile(tt,[5,25,50,75,95]).round(3))
out={}
for k,(s,j) in res.items():
    q=te if k=='test' else va
    print(k,'pctiles 5/25/50/75/90/95/99/max',np.percentile(s,[5,25,50,75,90,95,99,100]).round(3))
    for t in(.95,.9,.85,.8,.75,.7):print('  >=',t,int((s>=t).sum()))
    out[k]=dict(q=q.tolist(),s=s.tolist(),j=j.tolist())
json.dump(dict(paths=paths,sp=sp.tolist(),**out,tt=tt.tolist()),open('res.json','w'))
