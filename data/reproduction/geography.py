"""Conditional permutation checks of the *locations* assigned to the seven versions.
Do not permute individual words, edicts, or inferred dialect labels."""
from replicate import *
from itertools import permutations,product

BRAHMI='gkdje'
KHAR='sm'
def perms(blocks):
    for group in product(*(permutations(b)for b in blocks)):
        yield dict(zip(''.join(blocks),''.join(''.join(g)for g in group)))
def trials(task,blocks,loc,tests):
    ids=''.join(blocks)
    assert len(set(ids))==len(ids)
    pairs=[(z,a,b) for z in ids for a,b in combinations(ALL.replace(z,''),2) if a in ids and b in ids]
    assert all(all(t in d for t in pairs) for d in tests.values())
    dist={(u,v):distance(loc[u],loc[v])for u in ids for v in ids if u!=v}
    for radius in [0,100]:
        bench=defaultdict(list)
        for index,assignment in enumerate(perms(blocks)):
            # First assignment is always the observed geography.
            if index==0:assert all(k==v for k,v in assignment.items())
            active={k:[] for k in ids}
            for t in pairs:
                u,v,w=map(assignment.get,t)
                delta=dist[u,w]-dist[u,v]
                if abs(delta)>=radius:active[t[0]].append((t,direction(delta)))
            size=sum(map(len,active.values()))
            active={k:g for k,g in active.items()if g}
            if index==0:actual=(size,len(active))
            for k,table in tests.items():
                score=sum(sum(1+table[t]*s for t,s in g)/(2*len(g))for g in active.values())/len(active)
                bench[k].append(score)
        for (sample,mode),v in bench.items():
            nge=sum(x>=v[0]-TOL for x in v)
            yield dict(group=task,min_km=radius,sample=sample,mode=mode,observations=actual[0],queries=actual[1],
                       observed=v[0],null_mean=fmean(v),assignments=len(v),at_least=nge,upper=nge/len(v))
def randomization(rows):
    tests=defaultdict(dict)
    for r in controls(rows):
        assert r['include']
        tests[r['sample'],r['mode']][r['query'],r['first'],r['second']]=direction(r['gap'])
    loc={r['code']:(float(r['latitude']),float(r['longitude']))for r in read('places')}
    for task,blocks in [('all',[ALL]),('script',[BRAHMI,KHAR]),('brahmi',[BRAHMI])]:
        yield from trials(task,blocks,loc,tests)

def per_site(rows):
    t=list(controls(rows))
    for s,m in product(('common','all'),('base','three','four')):
        for z in ALL:
            for label,d in (('any',0),('100km',100),('500km',500)):
                rs=[r for r in t if r['sample']==s and r['mode']==m and r['query']==z and r['include']
                     and abs(r['first_km']-r['second_km'])>=d]
                if rs:yield dict(sample=s,mode=m,query=z,filter=label,n=len(rs),wins=sum(r['correct']==1 for r in rs),
                              ties=sum(r['correct']==.5 for r in rs),losses=sum(r['correct']==0 for r in rs),
                              score=fmean(r['correct']for r in rs))
def orderings(rows):
    # x > y and y > z but z > x? Compare nonidentical and identical supports.
    n=0
    for e in EDS:
        sel=[q for q in rows if q.ready]
        for m in ['base','three','four']:
            for v in combinations(ALL,3):
                x,y,z=v
                for group in ['pair','shared']:
                    out=dict(edition=e,mode=m,xyz=''.join(v),group=group)
                    s=[]
                    for a,b,lab in ((x,y,'xy'),(y,z,'yz'),(z,x,'zx')):
                        rs=panel(sel,v if group=='shared'else a+b)
                        d=mean(rs,lambda q:q.gap(a,b,e,m))
                        s.append(d)
                        out[lab]=d;out['size_'+lab]=len(by(rs,'family'))
                    if group=='shared':assert abs(sum(s))<TOL
                    yield dict(**out,cycle=int(len(set(map(direction,s)))==1 and abs(s[0])>TOL))
def jackknife(rows):
    tests=defaultdict(dict)
    for r in controls(rows):
        assert r['include']
        if r['mode']=='base':tests[r['sample'],r['mode']][r['query'],r['first'],r['second']]=direction(r['gap'])
    loc={r['code']:(float(r['latitude']),float(r['longitude']))for r in read('places')}
    for task,group in [('all',ALL),('brahmi',BRAHMI)]:
        for code in group:
            for r in trials(task,[group.replace(code,'')],loc,tests):
                if r['min_km']==0:yield dict(omitted=code,**r)
def run():
    for source,prefix in [('contexts',''),('paths','paths-')]:
        rows=data(source)
        save(prefix+'orderings',orderings(rows))
        save(prefix+'delete-site',jackknife(rows))
        save(prefix+'sites',per_site(rows))
        save(prefix+'permutation',randomization(rows))
    for r in read('permutation',OUT):
        if r['sample']=='common'and r['mode']=='base':
            print(*(r[k]for k in ('group','min_km','observations','observed','at_least','assignments','upper')))
if __name__=='__main__':run()
