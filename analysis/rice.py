"""Municipal rice analysis (equation 7, Tables 7-8, Figure 8).

Reconstructed from the archived source panel; fixed effects and CR1
are computed directly, with a null-imposed Webb wild cluster bootstrap-t.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t, f, ttest_ind

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])
DRAWS, SEED, GRID_STEP = 9999, 20261221, .0002
WEIR = ["구미시", "상주시", "나주시", "의성군"]


def within(a):
    """Double demean the balanced municipality-by-year panel (last two axes)."""
    return a - a.mean(axis=-1, keepdims=True) - a.mean(axis=-2, keepdims=True) + a.mean(axis=(-1,-2), keepdims=True)


def fit(X, y, groups=None):
    """OLS on within-transformed arrays, CR1 including absorbed FE degrees."""
    G, T = y.shape
    x = np.column_stack([within(z).ravel() for z in X])
    yw = within(y).ravel()
    bread = np.linalg.inv(x.T @ x)
    beta = bread @ x.T @ yw
    res = yw - x @ beta
    if groups is None:
        groups = np.arange(G)
    codes = np.unique(groups, return_inverse=True)[1]
    K, J, N = x.shape[1], len(np.unique(codes)), G*T
    scores = np.zeros((J,K))
    np.add.at(scores, np.repeat(codes,T), x*res[:,None])
    cr1 = J/(J-1)*(N-1)/(N-(G+T-1+K))
    cov = cr1*bread @ scores.T @ scores @ bread
    return beta, cov


def bootstrap(y, treatment):
    """Restricted residual bootstrap; invert the test with a .0002 log-point grid.

    Under H0 b, the bootstrap outcome is b*D + v_m*(within(y)-b*within(D)).
    We refit the fixed-effects model and studentize each draw using CR1.
    The linear components are precomputed for speed, not approximated.
    """
    G,T=y.shape
    x=within(treatment); u=within(y); xx=np.sum(x*x)
    beta=np.sum(x*u)/xx
    factor=G/(G-1)*(G*T-1)/(G*T-(G+T))
    se=np.sqrt(factor*np.sum(np.sum(x*(u-beta*x),axis=1)**2))/xx
    v=np.random.default_rng(SEED).choice(WEBB,(DRAWS,G,1))
    def components(z):
        zstar=within(v*z)
        bstar=np.sum(x*zstar,axis=(1,2))/xx
        score=np.sum(x*(zstar-bstar[:,None,None]*x),axis=2)
        return bstar,score
    a,sa=components(u); b,sb=components(x)
    aa=np.sum(sa*sa,axis=1); ab=np.sum(sa*sb,axis=1); bb=np.sum(sb*sb,axis=1)
    def pvalue(null):
        se_star=np.sqrt(np.maximum(factor*(aa-2*null*ab+null**2*bb),0))/xx
        stat=np.divide(abs(a-null*b),se_star,out=np.full(DRAWS,np.inf),where=se_star>0)
        return (1+np.sum(stat>=abs((beta-null)/se)))/(DRAWS+1)
    grid=np.arange(beta-8*se,beta+8*se+GRID_STEP/2,GRID_STEP)
    included=grid[np.array([pvalue(b0)>=.05 for b0 in grid])]
    assert len(included) and included[0]>grid[0] and included[-1]<grid[-1]
    return dict(est=beta,se=se,ci_lo=included[0],ci_hi=included[-1],p=pvalue(0),municipalities=G,observations=G*T)


def main():
    OUT.mkdir(exist_ok=True)
    panel=pd.read_csv(ROOT/"data/rice_municipality_panel.csv")
    assert not panel.duplicated(["id","year"]).any()
    ids=panel.drop_duplicates("id").set_index("id")
    y=np.log(panel.pivot(index="id",columns="year",values="area").sort_index())
    ids=ids.loc[y.index]
    early=ids.cohort.eq(2009).to_numpy()
    years=y.columns.to_numpy(); Y=y.to_numpy()
    assert Y.shape==(26,11) and early.sum()==17 and np.isfinite(Y).all()
    D=early[:,None]*(years>=2009)[None,:]
    rows=[]
    for label,mask in [("Main",np.ones(26,dtype=bool)),("Exclude weir-adjacent",~ids.name.isin(WEIR).to_numpy())]:
        result=bootstrap(Y[mask],D[mask])
        rows.append(dict(sample=label,early=int(early[mask].sum()),later=int((~early[mask]).sum()),**result))
    pd.DataFrame(rows).to_csv(OUT/"table_8.csv",index=False)
    pre=years<=2008
    slopes=np.array([np.polyfit(years[pre],z[pre],1) for z in Y])
    trend=slopes[:,0,None]*years[pre]+slopes[:,1,None]
    metrics={"Mean planted area":np.exp(Y[:,pre]).mean(axis=1),
             "Annual growth":slopes[:,0],
             "Log area change":Y[:,pre][:,-1]-Y[:,pre][:,0],
             "Dispersion around trend":(Y[:,pre]-trend).std(axis=1,ddof=1)}
    desc=[]
    for label,z in metrics.items():
        a,b=z[early],z[~early]
        desc.append(dict(metric=label,early_mean=a.mean(),early_sd=a.std(ddof=1),
                         later_mean=b.mean(),later_sd=b.std(ddof=1),difference=a.mean()-b.mean(),
                         welch_se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)),
                         p=ttest_ind(a,b,equal_var=False).pvalue))
    pd.DataFrame(desc).to_csv(OUT/"table_7.csv",index=False)
    event_years=years[years!=2008]
    X=np.array([early[:,None]*(years==year)[None,:] for year in event_years])
    coef,V=fit(X,Y)
    se=np.sqrt(np.diag(V)); q=t.ppf(.975,25)
    events=pd.DataFrame(dict(year=event_years,est=coef,se=se,ci_lo=coef-q*se,ci_hi=coef+q*se))
    events=pd.concat([events,pd.DataFrame([dict(year=2008,est=0,se=0,ci_lo=0,ci_hi=0)])]).sort_values("year")
    events.to_csv(OUT/"figure_8.csv",index=False)
    ix=event_years<2008; b=coef[ix]; cov=V[np.ix_(ix,ix)]
    w=b@np.linalg.solve(cov,b)/ix.sum()
    placebo=early[:,None]*(years[pre]>=2006)[None,:]
    pb,pv=fit([placebo],Y[:,pre]); ps=np.sqrt(pv[0,0])
    # Province clustering is an additional check, not the main inference.
    rb,rv=fit([D],Y,ids.province.to_numpy()); rs=np.sqrt(rv[0,0])
    pd.DataFrame([dict(check="Joint pre-pilot event coefficients",est=w,p=f.sf(w,ix.sum(),25)),
                  dict(check="2006-2008 placebo",est=pb[0],p=2*t.sf(abs(pb[0]/ps),25)),
                  dict(check="Province-clustered CR1",est=rb[0],p=2*t.sf(abs(rb[0]/rs),ids.province.nunique()-1))]).to_csv(OUT/"rice_diagnostics.csv",index=False)
    print(pd.DataFrame(rows).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
