exec(open('mos.py').read().split('import sys')[0])
rng=np.random.default_rng(1)
for name in('test',):
    r=d[name];q=np.array(r['q']);s=np.array(r['s']);j=np.array(r['j'])
    ok=np.where((s>=0.6)&(s<0.85))[0];print(name,len(ok),'de',len(s))
    sel=rng.choice(ok,48,replace=False)
    for h in(0,1): mosaic([(q[i],j[i],s[i]) for i in sel[h*24:h*24+24]],f'mos_{name}_aleatorio_{h+1}.png')
