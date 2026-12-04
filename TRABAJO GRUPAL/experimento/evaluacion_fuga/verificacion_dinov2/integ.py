import csv,os,json,collections
R='dataset_unificado/'
man=[r['archivo'] for r in csv.DictReader(open(R+'manifiesto.csv'))]
print('manifiesto',len(man),len(set(man)))
sp={}
for s in('train','val','test'):
    sp[s]=[l.strip() for l in open(f'particiones_grupos/{s}.txt') if l.strip()]
    print(s,len(sp[s]),len(set(sp[s])))
allp=sum(sp.values(),[])
print('union',len(set(allp)),'total',len(allp))
names=[p.split('/images/')[1] for p in allp]
print('nombres unicos',len(set(names)), 'cubre manifiesto', set(names)==set(man))
for a,b in(('train','val'),('train','test'),('val','test')):
    print(a,b,len(set(sp[a])&set(sp[b])))
miss=[p for p in allp if not os.path.exists(R+p)]
print('faltan img',len(miss))
inf=json.load(open('particiones_grupos/informe.json'))['por_split_y_fuente']
for s in sp:
    c=collections.Counter();ic=collections.Counter();bad=0;nolab=0
    for p in sp[s]:
        lp=R+p.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
        if not os.path.exists(lp): nolab+=1;continue
        cl=set()
        for l in open(lp):
            t=l.split()
            if t: c[t[0]]+=1;cl.add(t[0])
        for k in cl: ic[k]+=1
    print(s,dict(c),dict(ic),'sin etiqueta',nolab,'informe',inf[s]['total'])
