"""Baseline carbon-stock analysis for post-2000 mangroves in Hainan."""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "HN_Post2000_CarbonInput.csv"
OUTPUT = ROOT / "results" / "Carbon_Analysis_Summary.csv"

PIXEL_AREA = 0.09
CARBON_FRACTION = 0.451
ROOT_SHOOT_RATIO = 0.5

PARAM = {
    "AGC": (0.728, -6.384, 2.777),
    "BGC": (0.740, -6.430, 3.148),
    "SOC": (0.748, 3.104, 3.059),
}

def recovery(age, pool):
    rmax, beta0, beta1 = PARAM[pool]
    return rmax / (1 + np.exp(-(beta0 + beta1 * np.log(age))))

def summarize(g, region):
    return {"REGION": region, "N_PIXELS": len(g), "AREA_HA": len(g) * PIXEL_AREA, "C_MATURE_MgC": g["C_MATURE"].sum(), "C_CURRENT_MgC": g["C_CURRENT"].sum(), "C_GAP_MgC": g["C_GAP"].sum(), "RECOVERY_RATIO": g["C_CURRENT"].sum() / g["C_MATURE"].sum()}

def main():
    df = pd.read_csv(INPUT, encoding="utf-8-sig")
    agb = (-4.617 * np.abs(df["LAT"]) + 239.9) * PIXEL_AREA
    df["C_AGC_MATURE"] = agb * CARBON_FRACTION
    df["C_BGC_MATURE"] = agb * ROOT_SHOOT_RATIO * CARBON_FRACTION
    df["R_AGC"] = recovery(df["AGE"], "AGC")
    df["R_BGC"] = recovery(df["AGE"], "BGC")
    df["R_SOC"] = recovery(df["AGE"], "SOC")
    df["C_MATURE"] = df["C_AGC_MATURE"] + df["C_BGC_MATURE"] + df["SOC_MATURE_MEAN"]
    df["C_CURRENT"] = df["C_AGC_MATURE"] * df["R_AGC"] + df["C_BGC_MATURE"] * df["R_BGC"] + df["SOC_MATURE_MEAN"] * df["R_SOC"]
    df["C_GAP"] = df["C_MATURE"] - df["C_CURRENT"]

    rows = [summarize(df, "HN")] + [summarize(g, region) for region, g in df.groupby("REGION", sort=False)]
    out = pd.DataFrame(rows)
    ROOT.joinpath("results").mkdir(exist_ok=True)
    out.to_csv(OUTPUT, index=False, encoding="utf-8-sig", float_format="%.6f")

    hn = out.iloc[0]
    assert np.allclose([hn["C_MATURE_MgC"], hn["C_CURRENT_MgC"], hn["C_GAP_MgC"]], [73690.98, 40023.36, 33667.62], atol=0.2)

    print("Verification passed.")
    print(f"Mature-reference carbon: {hn['C_MATURE_MgC']:.2f} Mg C")
    print(f"Current carbon stock: {hn['C_CURRENT_MgC']:.2f} Mg C")
    print(f"Carbon stock potential: {hn['C_GAP_MgC']:.2f} Mg C")
    print(f"Output: {OUTPUT}")

if __name__ == "__main__":
    main()