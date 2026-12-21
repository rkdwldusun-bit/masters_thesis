"""Table 1, Table 3 and Figures 2-3: supplied APFS summaries and thesis timing."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def main():
    data, out = ROOT/"data", ROOT/"results"
    out.mkdir(exist_ok=True)
    p=pd.read_csv(data/"national_insurance_2001_2025.csv")
    p[["year","insured_area_ha","area_enrollment_rate_pct","loss_ratio_pct"]].to_csv(out/"figure_2.csv",index=False)
    q=p[p.year<=2024].copy().set_index("year")
    share=pd.DataFrame({"central":q.central_gov_mkrw/q.net_premium_mkrw*100,
                        "local":(q.provincial_mkrw+q.municipal_mkrw)/q.net_premium_mkrw*100,
                        "policyholder":q.farmer_mkrw/q.net_premium_mkrw*100})
    share["unattributed"]=0.0
    share.loc[[2010,2011],"unattributed"]=100-share.loc[[2010,2011]].sum(axis=1)
    share.to_csv(out/"figure_3.csv")
    pd.read_csv(data/"selected_crop_insurance_2023.csv").to_csv(out/"table_1.csv",index=False)
    p=pd.read_csv(data/"national_crop_panel.csv")
    timing=p[p.role.eq("treated")].drop_duplicates("crop_id")[["crop_id","pilot_year","expansion_year","product_table_year"]].set_index("crop_id")
    timing=timing.loc[["soybean","onion","sweet_potato","corn","garlic","red_pepper"]].astype(int)
    timing["reference_year"]=timing.pilot_year-1
    timing["transition_years"]=timing.expansion_year-timing.pilot_year
    timing.to_csv(out/"table_3.csv")

if __name__=="__main__":
    main()
