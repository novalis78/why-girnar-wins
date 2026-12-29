"""Sensitivity to lexical-family weights. Requires NumPy. The same draws
for every editional comparison in each panel, including within gksm.
"""
from replicate import *
import numpy as np

def weights(rows):
    gen=np.random.default_rng(281226)
    for g in GROUPS:
        rs=[q for q in panel(rows,g)if q.ready]
        d=by(rs,'family')
        w=gen.dirichlet(np.ones(len(d)),size=4999)
        for y in g[1:]:
            for e in EDS:
                for m in ['base','three','four']:
                    v=[fmean(q.gap('g',y,e,m) for q in d[k]) for k in sorted(d)]
                    l,u=np.quantile(w@np.array(v),[.025,.975])
                    yield dict(group=g,rival=y,edition=e,mode=m,families=len(d),mean=fmean(v),lower=float(l),upper=float(u))
if __name__=='__main__':
    save('weights',weights(data()))
    save('paths-weights',weights(data('paths')))
