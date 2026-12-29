#!/usr/bin/env python3
"""From paired observations to estimates in Did Pāli originate in western India?
Python >=3.10, no external libraries. See README.md and checksums.sha256.
"""
from collections import Counter,defaultdict
from itertools import combinations
from functools import lru_cache
from statistics import fmean
from pathlib import Path
from math import radians, sin,cos,asin,sqrt
import csv, re, sys

HERE=Path(__file__).resolve().parent
INPUT=HERE/'inputs'
OUT=HERE/'outputs'
EDS=('vri','bjt','rte','bilara')
ALL='gksmdje'
GROUPS=('gksm',)+tuple('g'+i for i in ALL[1:])
MODES=('base','three','cr','four','edge','literal')
TOL=1e-8

def read(name,folder=INPUT):
    with (folder/(name+'.tsv')).open(encoding='utf-8',newline='') as f:
        yield from csv.DictReader(f,delimiter='\t')
def save(name,rows):
    OUT.mkdir(exist_ok=True)
    it=iter(rows)
    first=next(it)
    def clean(r):
        assert first.keys()==r.keys()
        return {k:(round(x,9) if isinstance(x,float) else x) for k,x in r.items()}
    with (OUT/(name+'.tsv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,first.keys(),delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerow(clean(first))
        for r in it:w.writerow(clean(r))

VOWELS=set('aeiouṛ')
PLACE={c:series[-1] for series in ('kgṅ','cjñ','ṭḍṇ','tdn','pbm')for c in series}
MERGE={'l':'r','ś':'s','ṣ':'s','ṇ':'n'}
@lru_cache(None)
def spelling(s,mode='base'):
    assert mode in MODES
    if mode!='literal':
        s=s.translate(str.maketrans('āīū','aiu'))
        s=''.join(PLACE.get(s[i+1:i+2],c) if c=='ṃ' else c for i,c in enumerate(s))
        s=re.sub(r'([^aeiouṛ])\1+',r'\1',s)
    units=re.findall(r'[kgcjṭḍtdpb]h|.',s)
    if mode in ('cr','four','edge'):
        # Evaluate on the pre-merger sequence. Neither rule deletes an l.
        units=[c for i,c in enumerate(units) if not (c=='r' and i>0
           and units[i-1] not in VOWELS|{'ṃ'}
           and (units[i+1] in VOWELS if i+1<len(units) else mode=='edge'))]
    if mode in ('three','four','edge'):
        units=[MERGE.get(u,u) for u in units]
    return tuple(units)

class Position:
    def __init__(self,row):
        self.slot=row['slot'];self.edict=int(row['edict'])
        self.family=row['family'];self.broad=row['broad'];self.kind=row['kind']
        self.iv=int(row['in_iv']);self.ivb=int(row['broad_iv']);self.embedded=int(row['embedded'])
        self.rock={};self.whole={};self.choices={};self.old=set()
        self.counts=Counter();self.total=0
    def add(self,t):
        self.total+=1
        if all(v in self.choices for v in t):self.counts[t]+=1
    @property
    def ready(self):return bool(self.counts)
    @lru_cache(None)
    def targets(self,ed,whole=False):
        ret=Counter();i=EDS.index(ed)
        for t,n in self.counts.items():
            ret[t[i] if whole else self.choices[t[i]]]+=n
        return ret
    @lru_cache(None)
    def match(self,k,ed,mode,whole=False):
        v=spelling((self.whole if whole else self.rock)[k],mode)
        if ed=='any':
            assert not whole
            return int(any(spelling(w,mode)==v for w in self.old))
        g=self.targets(ed,whole)
        return sum(n for w,n in g.items() if spelling(w,mode)==v)/sum(g.values())
    def gap(self,x,y,ed='vri',mode='base',whole=False):
        return self.match(x,ed,mode,whole)-self.match(y,ed,mode,whole)

def data(source='contexts',condition=None,extra=None):
    p={r['slot']:Position(r)for r in read('positions')}
    for r in read('stones'):
        q=p[r['slot']];k=r['site'];assert k not in q.rock
        q.rock[k]=r['base']
        if r['full']:q.whole[k]=r['full']
    for r in read('targets'):
        q=p[r['slot']]
        assert q.choices.setdefault(r['word'],r['base'])==r['base']
        if int(r['vri']):q.old.add(r['base'])
    for (slot,word),base in (extra or {}).items():
        assert word not in p[slot].choices
        p[slot].choices[word]=base
    nf=nv=0
    for r in read(source):
        if condition is not None and not condition(r):continue
        t=tuple(r[e+'_form']for e in EDS)
        nf+=1;nv+=int(len(set(t))>1)
        for s in r['alignments'].split():p[s].add(t)
    if condition is None and extra is None:
        expected={'contexts':(570,364,6851,151),'paths':(570,470,44441,1129)}
        assert (len(p),sum(q.ready for q in p.values()),nf,nv)==expected[source]
    return list(p.values())

def by(rows,attribute):
    ret=defaultdict(list)
    for q in rows:ret[getattr(q,attribute)].append(q)
    return ret
def mean(rs,f,attribute='family'):
    return fmean(fmean(f(q)for q in v)for v in by(rs,attribute).values())
def direction(d):
    return 1 if d>TOL else -1 if d< -TOL else 0
def absences(rs,x,y,ed,strict):
    # Allowed readings at an unscored context or an entirely unrepresented position.
    def bounds(q):
        a=spelling(q.rock[x]);b=spelling(q.rock[y])
        if strict:
            d=[int(spelling(t)==a)-int(spelling(t)==b)for t in q.choices.values()]
            low,high=min(d),max(d)
        else:low,high=-int(a!=b),int(a!=b)
        if not q.total:return low,high
        scored=0;n=0
        # Only the tested edition needs a known base here. The four-way estimate
        # instead requires every edition to have a known base.
        for word,c in q.all_forms[ed].items():
            if word not in q.choices:continue
            w=spelling(q.choices[word])
            scored+=c*(int(a==w)-int(b==w));n+=c
        return tuple((scored+(q.total-n)*v)/q.total for v in (low,high))
    bd={q:bounds(q)for q in rs}
    return [mean(rs,lambda q:bd[q][i]) for i in (0,1)]
def supplement(rows,source='contexts'):
    p={q.slot:q for q in rows}
    for q in rows:q.all_forms={e:Counter()for e in EDS}
    for r in read(source):
        for s in r['alignments'].split():
            for e in EDS:p[s].all_forms[e][r[e+'_form']]+=1

def panel(rows,group,whole=False):
    return [q for q in rows if all(c in (q.whole if whole else q.rock)for c in group)and not(whole and q.embedded)]
def retention(rows,source='contexts'):
    supplement(rows,source)
    for g in GROUPS:
        rs=panel(rows,g)
        kept=[q for q in rs if q.ready]
        missing=[q for q in rs if not q.ready]
        for y in g[1:]:
            for e in EDS:
                def old(q):return q.gap('g',y,'any')
                l,u=absences(rs,'g',y,e,False)
                a,b=absences(rs,'g',y,e,True)
                yield dict(group=g,rival=y,edition=e,n=len(rs),families=len(by(rs,'family')),
                     kept=len(kept),kept_f=len(by(kept,'family')),lost=len(missing),lost_f=len(by(missing,'family')),
                     initial=mean(rs,old),retained=mean(kept,old),excluded=mean(missing,old),
                     passage=mean(kept,lambda q:q.gap('g',y,e)),open_low=l,open_high=u,limited_low=a,limited_high=b)
def residuals(rows):
    for g in GROUPS:
        sel=[q for q in panel(rows,g) if q.ready]
        for y in g[1:]:
            for e in EDS:
                for q in sel:
                    ds={m:q.gap('g',y,e,m)for m in MODES}
                    yield dict(group=g,rival=y,edition=e,slot=q.slot,family=q.family,
                        girnar=q.rock['g'],other=q.rock[y],
                        targets=' '.join(f'{w}×{n}' for w,n in q.targets(e).items()),**ds)
def contrasts(rows):
    for g in GROUPS:
        sel=[q for q in panel(rows,g) if q.ready]
        for y in g[1:]:
            for e in EDS:
                for label,rs,group in [('main',sel,'family'),('position',sel,'slot'),('broad',sel,'broad'),
                      ('new',[q for q in sel if not q.iv],'family'),
                      ('broad_new',[q for q in sel if not q.ivb],'broad'),
                      ('ordinary',[q for q in sel if q.kind=='w'],'family')]:
                    families=by(rs,group)
                    for m in MODES:
                        def delta(q):return q.gap('g',y,e,m)
                        v={k:fmean(map(delta,t))for k,t in families.items()}
                        counts=Counter(direction(d) for d in v.values())
                        score=fmean(v.values())
                        leave=[mean([q for q in rs if q.edict!=i],delta,group) for i in sorted(by(rs,'edict'))] if label=='main' else []
                        yield dict(group=g,rival=y,edition=e,sample=label,mode=m,n=len(rs),units=len(families),
                              left=mean(rs,lambda q:q.match('g',e,m),group),right=mean(rs,lambda q:q.match(y,e,m),group),
                              gap=score,positive=counts[1],equal=counts[0],negative=counts[-1],
                              min_without_edict=min(leave)if leave else '',max_without_edict=max(leave)if leave else '')
def complete_words(rows):
    for g in GROUPS:
        sel=[q for q in panel(rows,g,True) if q.ready]
        for y in g[1:]:
            for e in EDS:
                def final(q):
                    c=0
                    for k,sg in [('g',1),(y,-1)]:
                        f=spelling(q.whole[k]);b=spelling(q.rock[k])
                        for t,n in q.targets(e,True).items():
                            w=spelling(t)
                            if w[:-1]==f[:-1] and {w[-1],f[-1]}=={'o','e'} and b==spelling(q.choices[t]):c-=sg*n
                    return c/sum(q.targets(e,True).values())
                yield dict(group=g,rival=y,edition=e,n=len(sel),families=len(by(sel,'family')),
                    base=mean(sel,lambda q:q.gap('g',y,e)),whole=mean(sel,lambda q:q.gap('g',y,e,'base',True)),
                    final_oe=mean(sel,final))

def distance(a,b):
    lat,lon=map(radians,a);lat2,lon2=map(radians,b)
    d=sin((lat2-lat)/2)**2+cos(lat)*cos(lat2)*sin((lon2-lon)/2)**2
    return 12742.0176*asin(sqrt(d))
def controls(rows):
    loc={r['code']:(float(r['latitude']),float(r['longitude']))for r in read('places')}
    for sample,rs in [('common',[q for q in rows if q.ready]),('all',rows)]:
        for z in ALL:
            for a,b in combinations(ALL.replace(z,''),2):
                sel=panel(rs,z+a+b)
                da,db=(distance(loc[z],loc[c]) for c in (a,b))
                assert da!=db
                for m in ('base','three','four'):
                    def merit(q):
                        target=spelling(q.rock[z],m)
                        return int(spelling(q.rock[a],m)==target)-int(spelling(q.rock[b],m)==target)
                    gap=mean(sel,merit) if sel else None
                    signs=Counter(direction(merit(q))for q in sel)
                    fam=len(by(sel,'family'))
                    near=a if da<db else b
                    pred=(a if direction(gap)>0 else b if direction(gap)<0 else 'tie') if gap is not None else ''
                    yield dict(sample=sample,mode=m,query=z,first=a,second=b,n=len(sel),families=fam,include=int(fam>=10),
                        first_km=round(da,2),second_km=round(db,2),near=near,prediction=pred,
                        correct=(0.5 if pred=='tie' else int(pred==near)) if pred else '',
                        first_only=signs[1],neither_or_both=signs[0],second_only=signs[-1],
                        gap=gap if sel else '',pali=mean(sel,lambda q:q.gap(a,b,'vri',m))if sel and sample=='common'else '')
def summaries(detail):
    for sample in ['common','all']:
        for mode in ['base','three','four']:
            for panel_name in ['either','G','without_G']:
                rs=[r for r in detail if r['sample']==sample and r['mode']==mode and r['include']
                       and (panel_name=='either' or (r['first']=='g')==(panel_name=='G'))]
                groups=defaultdict(list)
                for r in rs:groups[r['query']].append(r)
                rank=fmean(fmean(t['correct']for t in g)for g in groups.values())
                yield dict(sample=sample,mode=mode,panel=panel_name,queries=len(groups),pairs=len(rs),
                       success=sum(t['correct']==1 for t in rs),tie=sum(t['correct']==0.5 for t in rs),
                       miss=sum(t['correct']==0 for t in rs),equal_queries=rank,pooled=fmean(r['correct']for r in rs))
def run():
    for source,prefix in [('contexts',''),('paths','paths-')]:
        rows=data(source)
        save(prefix+'coverage',retention(rows,source));save(prefix+'scores',contrasts(rows))
        save(prefix+'residuals',residuals(rows));save(prefix+'endings',complete_words(rows))
        tests=list(controls(rows));save(prefix+'controls',tests);save(prefix+'geography',summaries(tests))
    print('VRI. Entries in percentage points. G minus each comparator on the same bases within a row.')
    for r in read('scores',OUT):
        if r['sample']=='main'and r['edition']=='vri'and len(r['group'])==2:
            print(r['group'],r['mode'],r['n'],r['units'],round(float(r['gap'])*100,2),
                  'positive / tie / negative',r['positive'],r['equal'],r['negative'])
    for r in read('geography',OUT):
        if r['panel']=='either':
            print(r['sample'],r['mode'],'hold-out proximity',r['pairs'],round(float(r['equal_queries']),3))
if __name__=='__main__':run()
