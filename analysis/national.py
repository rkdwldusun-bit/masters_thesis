"""National crop comparisons, thesis equations (4)-(6) and Appendix A.

Reconstructed from the archived September panel and the final thesis's
six-crop sample and harvest-year timing. No causal claim is made.
"""
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "results"
TREATED = ["soybean", "onion", "sweet_potato", "corn", "garlic", "red_pepper"]
OUTCOMES = {"area_ha": "Area", "yield_kg10a": "Yield", "production_t": "Production"}
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])
DRAWS = 9999
SEED = 20261221
FIELD = ["red_bean", "mung_bean", "barley", "malting_barley", "wheat", "sesame", "perilla", "peanut"]
VEGETABLE_EXCLUSIONS = ["spring_napa", "highland_napa", "autumn_napa", "winter_napa",
                        "spring_radish", "highland_radish", "autumn_radish", "winter_radish",
                        "carrot", "large_green_onion", "small_green_onion"]


def load_panel():
    p = pd.read_csv(DATA / "national_crop_panel.csv")
    assert not p.duplicated(["crop_id", "year"]).any()
    return p


class Comparison:
    """Build explicit cell contrasts, then residual-based crop scores."""

    def __init__(self, panel, variable, controls, treated=TREATED,
                 reference="last", clock="expansion", event_study=False,
                 area_weights=None):
        self.p = panel.loc[panel.crop_id.isin([*treated, *controls])].copy()
        self.p = self.p.loc[self.p[variable].gt(0)].reset_index(drop=True)
        self.y = np.log(self.p[variable].to_numpy())
        self.keys = list(zip(self.p.crop_id, self.p.year))
        self.index = {k: i for i, k in enumerate(self.keys)}
        self.crops = sorted(self.p.crop_id.unique())
        self.groups = np.array([self.crops.index(c) for c in self.p.crop_id])
        self.meta = self.p.drop_duplicates("crop_id").set_index("crop_id")
        self.clean = self.p.pilot_year.isna() | self.p.year.lt(self.p.pilot_year)
        clean_keys = set(zip(self.p.loc[self.clean, "crop_id"], self.p.loc[self.clean, "year"]))
        self.events = list(range(-10, 13)) if event_study else list(range(10))
        self.maps = []
        self.details = []
        self.direct = {}
        weight = {c: 1 / len(treated) for c in treated} if area_weights is None else area_weights
        timing = "pilot_year" if event_study or clock == "pilot" else ("product_table_year" if clock == "product" else "expansion_year")
        for e in self.events:
            a = np.zeros(len(self.p))
            for c in treated:
                pilot = int(self.meta.loc[c, "pilot_year"])
                event_year = int(self.meta.loc[c, timing]) + e
                pre = sorted(t for j, t in clean_keys if j == c)
                baseline = pre[-1:] if reference == "last" else pre[-5:] if reference == "five" else pre
                pool = controls if event_study or clock != "pilot" else [*controls, *[j for j in treated if j != c]]
                donors = sorted(j for j in pool if all((j, year) in clean_keys for year in [event_year, *baseline]))
                assert donors and (c, event_year) in self.index, (c, e, variable)
                v = np.zeros(len(self.p))
                v[self.index[c, event_year]] += 1
                for b in baseline:
                    v[self.index[c, b]] -= 1 / len(baseline)
                for j in donors:
                    v[self.index[j, event_year]] -= 1 / len(donors)
                    for b in baseline:
                        v[self.index[j, b]] += 1 / len(donors) / len(baseline)
                a += weight[c] * v
                self.details.append(dict(crop_id=c, event=e, target=event_year,
                                         reference=";".join(map(str, baseline)),
                                         donors=";".join(donors), contrast=v @ self.y))
            self.maps.append(a)
        self.maps = np.array(self.maps)
        self.est = self.maps @ self.y
        # Least-squares crop/year FE on unexposed cells only.
        years = sorted(self.p.year.unique())
        X = np.column_stack([np.eye(len(self.crops))[self.groups],
                             np.eye(len(years))[[years.index(t) for t in self.p.year]][:, 1:]])
        coef = np.linalg.lstsq(X[self.clean], self.y[self.clean], rcond=None)[0]
        self.residual = self.y - X @ coef
        # Center exposed, contributing treated observations by their event contrast.
        for j, (c, t) in enumerate(self.keys):
            if c in treated and not self.clean.iloc[j]:
                e = t - int(self.meta.loc[c, timing])
                if e in self.events:
                    self.residual[j] -= (self.est[self.events.index(e)] if area_weights is None else
                                         np.mean([d["contrast"] for d in self.details if d["event"] == e]))
        # Reuse one draw matrix for all contrasts within a specification.
        self.V = np.random.default_rng(SEED).choice(WEBB, size=(DRAWS, len(self.crops)))

    def inference(self, a):
        theta = a @ self.y
        scores = np.bincount(self.groups, weights=a * self.residual, minlength=len(self.crops))
        active = np.unique(self.groups[np.abs(a) > 1e-12])
        G = len(active)
        se = np.sqrt(G / (G - 1) * (scores @ scores)) if G > 1 else 0
        star = self.V @ scores
        q = np.quantile(abs(star), .95)
        return dict(est=theta, se=se, ci_lo=theta-q, ci_hi=theta+q,
                    p=(1 + np.sum(abs(star) >= abs(theta))) / (DRAWS+1), clusters=G), star


def main():
    OUT.mkdir(exist_ok=True)
    p = load_panel()
    full = sorted(p.loc[p.role.eq("comparison"), "crop_id"].unique())
    spring = [c for c in full if c not in ("spring_napa", "spring_radish")]
    area = p[p.crop_id.isin(TREATED) & p.year.between(2003, 2007)].groupby("crop_id").area_ha.mean()
    weights = (area / area.sum()).to_dict()
    rows, event_rows, crop_rows, joint_rows, desc, pre, loo = [], [], [], [], [], [], []
    for y, label in OUTCOMES.items():
        specs = [
            ("4", "A", full, {}), ("4", "B", spring, {}),
            ("5", "A", full, {"reference": "five"}), ("5", "B", full, {"reference": "all"}),
            ("5", "C", [c for c in full if c in FIELD], {}),
            ("5", "D", [c for c in full if c not in VEGETABLE_EXCLUSIONS], {}),
            ("5", "E", full, {"clock": "product"}), ("5", "F", full, {"clock": "pilot"}),
            ("6", "A", full, {"area_weights": weights}), ("6", "B", spring, {"area_weights": weights}),
        ]
        for table, panel, pool, kwargs in specs:
            a = Comparison(p, y, pool, **kwargs)
            result, _ = a.inference(a.maps.mean(axis=0))
            rows.append(dict(table=table, panel=panel, outcome=label, **result))
            if table == "4":
                d = pd.DataFrame(a.details)
                for c, z in d.groupby("crop_id"):
                    crop_rows.append(dict(panel=panel, outcome=label, crop_id=c, contrast=z.contrast.mean()))
                if panel == "A":
                    members = defaultdict(set)
                    for r in d.itertuples():
                        b = int(r.reference)
                        members["Treated reference"].add((r.crop_id, b))
                        members["Treated target"].add((r.crop_id, r.target))
                        for j in r.donors.split(";"):
                            members["Comparison reference"].add((j, b))
                            members["Comparison target"].add((j, r.target))
                    raw = p.set_index(["crop_id", "year"])
                    for group, keys in members.items():
                        z=raw.loc[sorted(keys),y]
                        desc.append(dict(outcome=label, group=group, mean=z.mean(), sd=z.std(), min=z.min(), max=z.max(), observations=z.count(), crops=len({c for c,t in keys})))
                    donors = sorted({j for s in d.donors for j in s.split(";")})
                    slopes = []
                    for c in [*TREATED,*donors]:
                        z = p[p.crop_id.eq(c)&p.year.between(1998,2007)&p[y].gt(0)]
                        slopes.append((c,np.polyfit(z.year,np.log(z[y]),1)[0]))
                    t = np.array([s for c,s in slopes if c in TREATED]); u=np.array([s for c,s in slopes if c in donors])
                    pre.append(dict(outcome=label, treated_mean=t.mean(),treated_sd=t.std(ddof=1),comparison_mean=u.mean(),comparison_sd=u.std(ddof=1),difference=t.mean()-u.mean(),standardized_difference=(t.mean()-u.mean())/np.sqrt((t.var(ddof=1)+u.var(ddof=1))/2),treated_crops=len(t),comparison_crops=len(u)))
        a = Comparison(p, y, full, event_study=True)
        stars=[]; pre_est=[]; pre_se=[]
        for e, m in zip(a.events, a.maps):
            result, star = a.inference(m)
            event_rows.append(dict(outcome=label,event=e,**result))
            if e < -1:
                stars.append(star); pre_est.append(result["est"]); pre_se.append(result["se"])
        scale=np.array(pre_se); W=np.sum((np.array(pre_est)/scale)**2)
        Wstar=np.sum((np.column_stack(stars)/scale)**2,axis=1)
        joint_rows.append(dict(outcome=label,p=(1+np.sum(Wstar>=W))/(DRAWS+1)))
        for c in TREATED:
            a=Comparison(p,y,full,treated=[j for j in TREATED if j!=c])
            loo.append(dict(outcome=label,omitted_crop=c,contrast=a.est.mean()))
    for name, records in [("tables_4_5_6",rows),("table_2",desc),("table_9",pre),
                          ("table_A1",loo),("figure_6",event_rows),("figure_6_joint_test",joint_rows),("figure_7",crop_rows)]:
        pd.DataFrame(records).to_csv(OUT/f"{name}.csv",index=False)
    area.rename("mean_area_2003_2007").to_frame().assign(weight=area/area.sum()).to_csv(OUT/"table_6_weights.csv")
    print(pd.DataFrame(rows).round(3).to_string(index=False))

if __name__ == "__main__":
    main()
