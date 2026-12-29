"""Show what a difference in rates represents. No corpus installation needed."""
from replicate import *
from geography import trials,BRAHMI,KHAR
from types import SimpleNamespace

def outcomes(rows):
    """Compare members of the same family on exactly the same support."""
    details=[];summary=[];pieces=[];leaves=[]
    for z in ALL[1:]:
        for scope in ('stems','paired'):
            sel=[q for q in panel(rows,'g'+z,scope=='paired') if q.ready]
            for e in EDS:
                info=dict(rival=z,edition=e,scope=scope)
                family={}
                for name,rs in by(sel,'family').items():
                    results={}
                    for phase,whole in [('stem',False),('word',True)]:
                        if whole and scope!='paired':continue
                        both=[]
                        for k in ('g',z):
                            both.append(fmean(q.match(k,e,'base',whole) for q in rs))
                        l,r=both;u=direction(l-r)
                        fate='Girnar' if u>0 else ('other' if u<0 else
                              'both' if min(l,r)>1-TOL else 'neither' if max(l,r)<TOL else 'even')
                        results[phase]=(fate,l,r)
                    flags=[]
                    for q in rs:
                        ok=False
                        if scope=='paired':
                            for k in ('g',z):
                                v=spelling(q.whole[k])
                                for w in q.targets(e,True):
                                    t=spelling(w)
                                    ok |= bool(t[:-1]==v[:-1] and {v[-1],t[-1]}=={'o','e'} and
                                                   spelling(q.rock[k])==spelling(q.choices[w]))
                        flags.append(ok)
                        pieces.append(dict(**info,family=name,slot=q.slot,
                            girnar=q.whole['g']if scope=='paired'else q.rock['g'],
                            other=q.whole[z]if scope=='paired'else q.rock[z],
                            pali=' '.join(f'{w}×{n}'for w,n in q.targets(e,scope=='paired').items()),
                            vowel_only=int(ok),stem_delta=q.gap('g',z,e),
                            word_delta=q.gap('g',z,e,'base',True)if scope=='paired' else ''))
                    family[name]=(results,any(flags))
                    for phase,(fate,l,r) in results.items():
                        details.append(dict(**info,family=name,slots=' '.join(q.slot for q in rs),affected=int(any(flags)),
                                   phase=phase,outcome=fate,girnar=l,other=r,difference=l-r))
                for phase in ('stem','word')if scope=='paired' else ('stem',):
                    sample=[res[phase]for res,i in family.values()]
                    c=Counter(fate for fate,l,r in sample)
                    l=fmean(x[1]for x in sample);r=fmean(x[2]for x in sample)
                    summary.append(dict(**info,phase=phase,n=len(sel),families=len(sample),girnar=c['Girnar'],other=c['other'],
                        ties=c['both']+c['neither']+c['even'],both=c['both'],neither=c['neither'],even=c['even'],
                        girnar_rate=l,other_rate=r,gap=l-r))
                    if scope=='paired':
                        for mode in ('all','collapse','omit'):
                            sel2=defaultdict(list)
                            for name,(res,flag) in family.items():
                                if mode=='omit' and flag:continue
                                _,l,r=res[phase]
                                sel2['vowel' if mode=='collapse' and flag else name].append(l-r)
                            tallies=[fmean(v)for v in sel2.values()]
                            counts=Counter(map(direction,tallies))
                            leaves.append(dict(**info,phase=phase,policy=mode,
                              affected=sum(i for res,i in family.values()),units=len(sel2),gap=fmean(tallies),
                              girnar=counts[1],other=counts[-1],ties=counts[0]))
    save('family-comparisons',details);save('family-totals',summary)
    save('family-forms',pieces);save('final-letter',leaves)

def inscription_control():
    # The unmodified complete lexical forms do not require a Pāli counterpart.
    slots=defaultdict(dict);families={};kind={};edict={}
    for r in read('royal'):
        s=r['slot']
        families[s]=r['family'];kind[s]=r['tag'];edict[s]=int(r['edict'])
        if r['clear']=='1' and not int(r['internal']):
            slots[s][r['site']]=r['letters']
    loc={r['code']:(float(r['latitude']),float(r['longitude']))for r in read('places')}
    results=[];refs=[];random=defaultdict(dict)
    for tag,exclude,kindlist in [('lexical',True,'wv'),('including_IV',False,'wv'),
                                 ('with_officials',False,'wva'),('grammatical',False,'gp')]:
        items=[SimpleNamespace(slot=s,rock=d,ready=False,family=families[s])
               for s,d in slots.items() if (not exclude or edict[s]!=4) and kind[s] in kindlist and len(d)>=2]
        rs=[t for t in controls(items)if t['sample']=='all'and t['mode']=='base']
        for v in rs:v['sample']=tag
        results.extend(rs)
        eligible=[t for t in rs if t['include']]
        if len(eligible)==105:
            random[tag,'base']={(r['query'],r['first'],r['second']):direction(r['gap']) for r in eligible}
        for k in ALL+'*':
            b=[r for r in eligible if k=='*'or r['query']==k]
            refs.append(dict(group=tag,slots=len(items),query=k,decisions=len(b),
                wins=sum(r['correct']==1 for r in b),ties=sum(r['correct']==.5 for r in b),
                losses=sum(r['correct']==0 for r in b)))
    save('royal-control',results);save('royal-totals',refs)
    save('royal-permutations',(v for key,blocks in
        [('all',[ALL]),('script',[BRAHMI,KHAR]),('brahmi',[BRAHMI])]for v in trials(key,blocks,loc,random)))

def consonants(rows):
    for rival in ALL[1:]:
        rs=[q for q in panel(rows,'g'+rival)if q.ready]
        for ed in EDS:
            for flag,changes in [('original',{}),('liquids',{'l':'r'}),('nasals',{'ṇ':'n'}),
                   ('sibilants',{'ś':'s','ṣ':'s'}),('three',MERGE),('clusters',{}),('all',MERGE)]:
                def shape(t):return tuple(changes.get(v,v)for v in spelling(t,'cr'if flag in ('clusters','all')else 'base'))
                def one(k,q):
                    target=shape(q.rock[k])
                    words=q.targets(ed)
                    return sum(n for v,n in words.items()if shape(v)==target)/sum(words.values())
                d={k:mean(rs,lambda q:one(k,q)) for k in ('g',rival)}
                f=by(rs,'family')
                diff={name:fmean(one('g',q)-one(rival,q)for q in b)for name,b in f.items()}
                c=Counter(map(direction,diff.values()))
                yield dict(rival=rival,edition=ed,rule=flag,n=len(rs),families=len(f),g=d['g'],other=d[rival],
                       gap=d['g']-d[rival],girnar=c[1],rival_only=c[-1],tie=c[0])

if __name__=='__main__':
    words=data('paths')
    outcomes(words);inscription_control()
    save('consonants',consonants(words))
    print('Family counts, full forms and independent geographical comparisons calculated.')
