"""Compare regenerated estimates with values printed in the submitted thesis.

The thesis prints three decimal places. Bootstrap intervals are stochastic
and the original final seed was not recovered; those are audited, not coerced.
"""
from pathlib import Path
import numpy as np
import pandas as pd

OUT=Path(__file__).resolve().parents[1]/"results"
# Each entry: area, yield, production; columns estimate, SE, lower, upper.
EXPECTED={
 ("4","A"):[(.011,.141,-.253,.275),(-.012,.056,-.118,.093),(-.002,.168,-.318,.315)],
 ("4","B"):[(-.069,.139,-.332,.193),(-.014,.059,-.125,.096),(-.084,.169,-.406,.238)],
 ("5","A"):[(.051,.154,-.244,.346),(.008,.049,-.085,.102),(.059,.170,-.264,.382)],
 ("5","B"):[(.238,.202,-.144,.621),(-.029,.076,-.172,.114),(.209,.208,-.184,.601)],
 ("5","C"):[(-.082,.198,-.450,.285),(-.011,.083,-.166,.143),(-.094,.250,-.557,.369)],
 ("5","D"):[(-.113,.160,-.414,.187),(-.005,.067,-.130,.120),(-.118,.196,-.487,.250)],
 ("5","E"):[(.015,.139,-.247,.277),(-.012,.056,-.116,.092),(.002,.165,-.308,.313)],
 ("5","F"):[(.001,.117,-.220,.221),(-.010,.050,-.102,.082),(-.009,.136,-.267,.249)],
 ("6","A"):[(-.108,.140,-.368,.152),(.004,.092,-.158,.165),(-.105,.189,-.439,.229)],
 ("6","B"):[(-.186,.135,-.433,.060),(.001,.095,-.168,.169),(-.186,.192,-.527,.156)],
}
RICE={"Main":(-.021,.022,-.064,.022),"Exclude weir-adjacent":(-.002,.021,-.045,.039)}

def compare(records,key,actual,expected):
    for metric,value,ref in zip(["est","se","ci_lo","ci_hi"],actual,expected):
        difference=value-ref
        deterministic=metric in ("est","se")
        records.append(dict(result=key,metric=metric,thesis=ref,reconstructed=value,
                            difference=difference,check="rounding" if deterministic else "Monte Carlo; report only",
                            matches_printed_rounding=abs(difference)<=.0005001))
        if deterministic:
            assert abs(difference)<=.0005001,(key,metric,value,ref)

def main(rice_only=False):
    records=[]
    if not rice_only:
        d=pd.read_csv(OUT/"tables_4_5_6.csv",dtype={"table":str})
        for (table,panel),values in EXPECTED.items():
            for outcome,expected in zip(["Area","Yield","Production"],values):
                z=d[(d.table==table)&(d.panel==panel)&(d.outcome==outcome)].iloc[0]
                compare(records,f"Table {table} {panel} {outcome}",z[["est","se","ci_lo","ci_hi"]],expected)
        d=pd.read_csv(OUT/"table_2.csv")
        for outcome in ["Area","Yield","Production"]:
            z=d[d.outcome.eq(outcome)]
            assert z.observations.tolist()==[6,60,66,232] and z.crops.tolist()==[6,6,22,22]
        d=pd.read_csv(OUT/"table_9.csv");assert np.allclose(d.standardized_difference,[.833,-.371,.643],atol=.0005001)
        d=pd.read_csv(OUT/"table_A1.csv")
        for outcome,expected in {"Area":[.037,-.063,-.032,.023,.005,.096],
                                 "Yield":[-.047,-.020,0,-.027,-.009,.029],
                                 "Production":[-.011,-.083,-.033,-.005,-.004,.125]}.items():
            assert np.allclose(d[d.outcome.eq(outcome)].contrast,expected,atol=.0005001)
    d=pd.read_csv(OUT/"table_8.csv")
    for _,z in d.iterrows():
        compare(records,f"Table 8 {z['sample']}",z[["est","se","ci_lo","ci_hi"]],RICE[z["sample"]])
    assert d.observations.tolist()==[286,242] and d.municipalities.tolist()==[26,22]
    check=pd.DataFrame(records);check.to_csv(OUT/"thesis_comparison.csv",index=False)
    det=check[check.check.eq("rounding")]
    print(f"All {len(det)} deterministic estimate/SE checks match thesis rounding.")
    print("Maximum absolute bootstrap interval difference:",check[check.check.ne("rounding")].difference.abs().max())

if __name__=="__main__":
    main()
