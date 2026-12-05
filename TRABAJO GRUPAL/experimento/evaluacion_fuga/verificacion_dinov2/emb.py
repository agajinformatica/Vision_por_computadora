import os,sys,numpy as np,torch
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
torch.set_num_threads(3)
E0="/run/media/ajag/F48E5C6B8E5C287E/MAESTRIA/vision por computadora/TRABAJO GRUPAL/experimento/"
R=E0+'dataset_unificado/'
paths=[]
for s in('train','val','test'):
    paths+= [l.strip() for l in open(E0+f'particiones_grupos/{s}.txt') if l.strip()]
os.makedirs('chunks',exist_ok=True)
m=torch.hub.load('facebookresearch/dinov2','dinov2_vits14').eval()
mean=np.array([0.485,0.456,0.406],np.float32);std=np.array([0.229,0.224,0.225],np.float32)
def load(p):
    im=Image.open(R+p).convert('RGB').resize((224,224),Image.BICUBIC)
    return (np.asarray(im,np.float32)/255-mean)/std
CH=512;ex=ThreadPoolExecutor(2)
for c0 in range(0,len(paths),CH):
    f=f'chunks/{c0:06d}.npy'
    if os.path.exists(f):continue
    ps=paths[c0:c0+CH];out=[]
    for b in range(0,len(ps),32):
        x=np.stack(list(ex.map(load,ps[b:b+32]))).transpose(0,3,1,2)
        x=torch.from_numpy(x)
        with torch.no_grad():
            a=m(x);bf=m(torch.flip(x,[3]))
        out.append(torch.cat([a,bf],1).numpy().astype(np.float16))
    np.save(f,np.concatenate(out));print(c0,flush=True)
