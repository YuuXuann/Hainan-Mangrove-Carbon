"""SOC baseline sensitivity analysis for post-2000 mangroves in Hainan."""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "HN_Post2000_CarbonInput.csv"
OUTPUT = ROOT / "results" / "SOC_Sensitivity_Summary.csv"

PIXEL_AREA = 0.09
CARBON_FRACTION = 0.451
ROOT_SHOOT_RATIO = 0.5
SCENARIOS = {"LOW": "SOC_MATURE_LOW", "MEAN": "SOC_MATURE_MEAN", "HIGH": "SOC_MATURE_HIGH"}

PARAM = {
    "AGC": (0.728, -6.384, 2.777),
    "BGC": (0.740, -6.430, 3.148),
    "SOC": (0.748, 3.104, 3.059),
}

def recovery(age, pool):
    rmax, beta0, beta1 = PARAM[pool]
    return rmax / (1 + np.exp(-(beta0 + beta1 * np.log(age))))

def main():
    df = pd.read_csv(INPUT, encoding="utf-8-sig")
    agb = (-4.617 * np.abs(df["LAT"]) + 239.9) * PIXEL_AREA
    agc, bgc = agb * CARBON_FRACTION, agb * ROOT_SHOOT_RATIO * CARBON_FRACTION
    r_agc, r_bgc, r_soc = recovery(df["AGE"], "AGC"), recovery(df["AGE"], "BGC"), recovery(df["AGE"], "SOC")
    agc_current, bgc_current = agc * r_agc, bgc * r_bgc

    rows = []
    groups = [("HN", df)] + list(df.groupby("REGION", sort=False))

    for region, g in groups:
        idx = g.index
        for scenario, soc_col in SCENARIOS.items():
            soc = df.loc[idx, soc_col]
            mature = agc.loc[idx] + bgc.loc[idx] + soc
            current = agc_current.loc[idx] + bgc_current.loc[idx] + soc * r_soc.loc[idx]
            rows.append({"REGION": region, "SCENARIO": scenario, "N_PIXELS": len(g), "AREA_HA": len(g) * PIXEL_AREA, "C_MATURE_MgC": mature.sum(), "C_CURRENT_MgC": current.sum(), "C_GAP_MgC": (mature - current).sum()})

    out = pd.DataFrame(rows)

    for field in ["C_MATURE_MgC", "C_CURRENT_MgC", "C_GAP_MgC"]:
        mean = out[out["SCENARIO"] == "MEAN"].set_index("REGION")[field]
        out[f"{field}_CHANGE_PCT_VS_MEAN"] = [(value - mean[region]) / mean[region] * 100 for value, region in zip(out[field], out["REGION"])]

    ROOT.joinpath("results").mkdir(exist_ok=True)
    out.to_csv(OUTPUT, index=False, encoding="utf-8-sig", float_format="%.6f")

    hn = out[out["REGION"] == "HN"].set_index("SCENARIO")
    assert np.allclose(hn["C_GAP_MgC"].loc[["LOW", "MEAN", "HIGH"]], [24065.40, 33667.62, 46509.57], atol=0.2)

    mean_gap = hn.loc["MEAN", "C_GAP_MgC"]
    print("Verification passed.")
    print(f"LOW : {hn.loc['LOW', 'C_GAP_MgC']:.2f} Mg C ({(hn.loc['LOW', 'C_GAP_MgC'] / mean_gap - 1) * 100:.2f}%)")
    print(f"MEAN: {mean_gap:.2f} Mg C")
    print(f"HIGH: {hn.loc['HIGH', 'C_GAP_MgC']:.2f} Mg C ({(hn.loc['HIGH', 'C_GAP_MgC'] / mean_gap - 1) * 100:+.2f}%)")
    print(f"Output: {OUTPUT}")

if __name__ == "__main__":
    main()