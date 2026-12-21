"""Render data-based thesis figures from the generated CSV results."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"
FIG=OUT/"figures"
GREEN="#4b9e89"

def save(fig,name):
    fig.tight_layout()
    fig.savefig(FIG/f"{name}.pdf",bbox_inches="tight")
    plt.close(fig)

def read(name):
    return pd.read_csv(OUT/f"{name}.csv")

def events(ax,z,x,reference):
    a=z[z[x]!=reference]
    ax.errorbar(a[x],a.est,yerr=[a.est-a.ci_lo,a.ci_hi-a.est],fmt="o",ms=4,lw=1,color=GREEN)
    ax.scatter([reference],[0],facecolors="white",edgecolors="#666666",zorder=4)
    ax.axhline(0,color="#777777",lw=.8,ls="--")
    ax.grid(alpha=.18)

def main(rice_only=False):
    FIG.mkdir(parents=True,exist_ok=True)
    if not rice_only:
        z=read("figure_2");fig,ax=plt.subplots(figsize=(8,4))
        for col,label in [("area_enrollment_rate_pct","Enrollment rate"),("loss_ratio_pct","Loss ratio")]:
            ax.plot(z.year,z[col],marker="o",ms=3,label=label)
        ax.axhline(100,color="#777777",ls="--");ax.set(ylabel="Percent",xlabel="Year");ax.legend(frameon=False)
        save(fig,"figure_2")
        z=read("figure_3");fig,ax=plt.subplots(figsize=(8,3.8))
        ax.stackplot(z.year,z.central,z.local,z.policyholder,z.unattributed,labels=["Central government","Local governments","Policyholders","Unattributed"])
        ax.set(xlabel="Year",ylabel="Share of pure premium (%)",ylim=(0,100));ax.legend(loc="upper center",bbox_to_anchor=(.5,-.18),ncol=2,frameon=False)
        save(fig,"figure_3")
        z=read("figure_6");fig,axs=plt.subplots(3,1,figsize=(8,6),sharex=True)
        for ax,label in zip(axs,["Area","Yield","Production"]):
            events(ax,z[z.outcome.eq(label)],"event",-1);ax.axvline(-.5,color="#999999",ls=":")
            ax.set_title(label);ax.set_ylabel("Log points")
        axs[-1].set_xlabel("Years relative to pilot");save(fig,"figure_6")
        z=read("figure_7");fig,axs=plt.subplots(1,3,figsize=(8,3.7),sharey=True)
        crops=["soybean","onion","sweet_potato","corn","garlic","red_pepper"]
        for ax,label in zip(axs,["Area","Yield","Production"]):
            for panel,m,offset in [("A","o",-.08),("B","^",.08)]:
                a=z[(z.outcome==label)&(z.panel==panel)].set_index("crop_id").loc[crops]
                ax.scatter(a.contrast,np.arange(len(crops))+offset,marker=m,label="Full" if panel=="A" else "Exclude spring")
            ax.axvline(0,color="#777777",ls="--");ax.set_title(label);ax.set_xlabel("Log points")
        axs[0].set_yticks(range(len(crops)),[c.replace("_"," ").title() for c in crops]);axs[0].invert_yaxis();axs[-1].legend(frameon=False,fontsize=8)
        save(fig,"figure_7")
    z=read("figure_8");fig,ax=plt.subplots(figsize=(7,3.8));events(ax,z,"year",2008)
    ax.axvline(2008.5,ls=":",color="#999999");ax.set(xlabel="Year",ylabel="Log planted area (relative to 2008)")
    save(fig,"figure_8")

if __name__=="__main__":
    main()
