"""Direct lookup of spellings without supplying Pāli equivalents.
A word form can match even when it has the wrong grammatical function.
"""
from replicate import *
MAIN=('DN','MN','SN','AN','Vin')
@lru_cache(None)
def as_written(word,mode='base'):
    if mode=='sibilants':
        return tuple('s'if x in ('s','ṣ','ś')else x for x in spelling(word))
    return spelling(word,mode)

def possibility(rows):
    detail=[];counts=[]
    for y in ALL[1:]:
        for whole in (False,True):
            summary=Counter()
            for q in panel(rows,'g'+y,whole):
                if not q.ready:continue
                ref=q.whole if whole else q.rock
                x,z=map(spelling,(ref['g'],ref[y]))
                target={spelling(t if whole else b) for t,b in q.choices.items()}
                c='same' if x==z else 'choice' if x in target and z in target else 'girnar' if x in target else 'other' if z in target else 'none'
                detail.append(dict(rival=y,whole=int(whole),slot=q.slot,family=q.family,left=ref['g'],
                               right=ref[y],allowed=' '.join(sorted(q.choices if whole else q.choices.values())),status=c))
                summary[c]+=1
            counts.append(dict(rival=y,whole=int(whole),n=sum(summary.values()),
                       **{k:summary[k] for k in ('same','none','girnar','other','choice')}))
    save('admissible',counts);save('admissible-positions',detail)

def tests(ed):
    yes=lambda r:r['book'] in MAIN
    yield 'all',yes,1,'base','last'
    yield 'free',yes,1,'base','free'
    yield 'single',yes,1,'base','single'
    yield 'literal',yes,1,'literal','last'
    yield 'sibilants',yes,1,'sibilants','last'
    yield 'two',yes,2,'base','last'
    for b in MAIN:
        yield 'only_'+b,lambda r:r['book']==b,1,'base','last'
        yield 'without_'+b,lambda r:r['book']in MAIN and r['book']!=b,1,'base','last'
    if ed!='rte':
        for cat in ('verse','body'):
            yield cat,lambda r:r['book']in MAIN and r['kind']==cat,1,'base','last'
    yield 'outside',lambda r:r['book'] not in MAIN,1,'base','last'
    yield 'Niddesas',lambda r:r['book'] in ('Mnd','Cnd'),1,'base','last'

def rocks():
    places=defaultdict(dict)
    for r in read('royal'):
        if r['tag'] in ('w','v') and r['clear']=='1' and r['internal']=='0' and r['edict']!='4':
            places[r['slot']][r['site']]=r
    return {s:d for s,d in places.items()if len(d)>1}
def observations():
    loc=rocks();assert len(loc)==479
    source=list(read('unselected'))
    for ed in EDS:
        later=[r for r in source if r['edition']==ed]
        for rule,include,minbooks,mode,select in tests(ed):
            refs=defaultdict(set);forms=defaultdict(Counter)
            for r in later:
                if include(r):
                    word=r['word'];key=as_written(word,mode)
                    refs[key].add(r['book']);forms[key][word]+=int(r['n'])
            def show(v):return ' '.join(f'{w}×{n}' for w,n in sorted(forms[v].items()))
            for y in ALL[1:]:
                for slot,z in loc.items():
                    if 'g' not in z or y not in z:continue
                    a,b=z['g'],z[y]
                    if select!='last'and any(' 'in q['tokens']for q in (a,b)):continue
                    if select=='free'and any(q['joined_left']=='1'for q in (a,b)):continue
                    left,right=[as_written(q['letters'],mode)for q in (a,b)]
                    u=int(len(refs[left])>=minbooks);v=int(len(refs[right])>=minbooks)
                    c='both' if u and v else 'girnar' if u else 'other' if v else 'neither'
                    yield dict(rival=y,edition=ed,rule=rule,slot=slot,edict=a['edict'],family=a['family'],
                          girnar=a['raw'],other=b['raw'],equal=int(left==right),l=u,r=v,result=c,
                          g_books=len(refs[left]),other_books=len(refs[right]),
                          g_hits=show(left),other_hits=show(right),gap=u-v)
def summarize():
    data=defaultdict(list)
    show=[]
    for r in observations():
        if r['rule']in ('all','free','literal','sibilants','outside'):show.append(r)
        data[r['rival'],r['edition'],r['rule']].append(r)
    save('stone-lookups',show)
    for (y,ed,rule),rs in data.items():
        counts=Counter(r['result']for r in rs)
        fam=defaultdict(list)
        for r in rs:fam[r['family']].append(r['gap'])
        v=[fmean(d)for d in fam.values()];n=len(v)
        signs=Counter(direction(x)for x in v)
        vals=[(sum(v)-x)/(n-1)for x in v]
        yield dict(rival=y,edition=ed,rule=rule,n=len(rs),same=sum(r['equal']for r in rs),
             **{k:counts[k]for k in ('girnar','other','both','neither')},families=n,west=signs[1],east_or_north=signs[-1],
             ties=signs[0],advantage=fmean(v),min_without_family=min(vals),max_without_family=max(vals))
if __name__=='__main__':
    possibility(data('paths'))
    save('stone-results',summarize())
    print('Allowed forms and direct archive lookups complete.')
