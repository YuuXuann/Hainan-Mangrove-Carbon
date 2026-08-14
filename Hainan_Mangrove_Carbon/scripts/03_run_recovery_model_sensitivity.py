"""Recovery-model sensitivity analysis for post-2000 mangroves in Hainan."""

from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "HN_Post2000_CarbonInput.csv"
OUTPUT = ROOT / "results" / "Recovery_Model_Sensitivity_Summary.csv"
ROBUSTNESS_OUTPUT = ROOT / "results" / "Recovery_Model_Robustness_Summary.csv"

PIXEL_AREA = 0.09
CARBON_FRACTION = 0.451
ROOT_SHOOT_RATIO = 0.5
STATES = ["L", "C", "U"]

PARAM = {
    "AGC": (0.728, -6.384, 2.777),
    "BGC": (0.740, -6.430, 3.148),
    "SOC": (0.748, 3.104, 3.059),
}

INTERVAL = {
    "AGC": {"L": 0.57, "C": 0.71, "U": 0.91},
    "BGC": {"L": 0.58, "C": 0.73, "U": 0.94},
    "SOC": {"L": 0.67, "C": 0.75, "U": 0.82},
}

def recovery(age, pool, state):
    rmax, beta0, beta1 = PARAM[pool]
    central = rmax / (1 + np.exp(-(beta0 + beta1 * np.log(age))))
    return central if state == "C" else central * INTERVAL[pool][state] / INTERVAL[pool]["C"]

def main():
    df = pd.read_csv(INPUT, encoding="utf-8-sig")
    agb = (-4.617 * np.abs(df["LAT"]) + 239.9) * PIXEL_AREA
    agc, bgc, soc = agb * CARBON_FRACTION, agb * ROOT_SHOOT_RATIO * CARBON_FRACTION, df["SOC_MATURE_MEAN"]
    mature = agc + bgc + soc

    rec = {(pool, state): recovery(df["AGE"], pool, state) for pool in ["AGC", "BGC", "SOC"] for state in STATES}
    rows, masks = [], []

    for a, b, s in product(STATES, repeat=3):
        scenario = a + b + s
        current = agc * rec["AGC", a] + bgc * rec["BGC", b] + soc * rec["SOC", s]
        gap = mature - current
        ratio = current / mature
        above = ratio > 0.5
        masks.append(above.to_numpy())
        rows.append({"SCENARIO": scenario, "AGC_STATE": a, "BGC_STATE": b, "SOC_STATE": s, "C_MATURE_MgC": mature.sum(), "C_CURRENT_MgC": current.sum(), "C_GAP_MgC": gap.sum(), "RECOVERY_RATIO_TOTAL": current.sum() / mature.sum(), "AREA_ABOVE50_PERCENT": above.mean() * 100})

    out = pd.DataFrame(rows)
    n_above = np.column_stack(masks).sum(axis=1)
    robustness = pd.DataFrame([
        {"CLASS": "Robustly above 0.5", "N_PIXELS": int((n_above == 27).sum())},
        {"CLASS": "Scenario-dependent", "N_PIXELS": int(((n_above > 0) & (n_above < 27)).sum())},
        {"CLASS": "Robustly at or below 0.5", "N_PIXELS": int((n_above == 0).sum())},
    ])
    robustness["AREA_HA"] = robustness["N_PIXELS"] * PIXEL_AREA
    robustness["AREA_PERCENT"] = robustness["N_PIXELS"] / len(df) * 100

    ROOT.joinpath("results").mkdir(exist_ok=True)
    out.to_csv(OUTPUT, index=False, encoding="utf-8-sig", float_format="%.6f")
    robustness.to_csv(ROBUSTNESS_OUTPUT, index=False, encoding="utf-8-sig", float_format="%.6f")

    ccc = out.set_index("SCENARIO").loc["CCC"]
    assert np.allclose([ccc["C_CURRENT_MgC"], ccc["C_GAP_MgC"], out["C_CURRENT_MgC"].min(), out["C_CURRENT_MgC"].max(), out["C_GAP_MgC"].min(), out["C_GAP_MgC"].max()], [40023.36, 33667.62, 34788.77, 45719.88, 27971.10, 38902.22], atol=0.3)

    print("Verification passed.")
    print(f"CCC current carbon: {ccc['C_CURRENT_MgC']:.2f} Mg C")
    print(f"Current carbon range: {out['C_CURRENT_MgC'].min():.2f}-{out['C_CURRENT_MgC'].max():.2f} Mg C")
    print(f"CCC carbon stock potential: {ccc['C_GAP_MgC']:.2f} Mg C")
    print(f"Carbon stock potential range: {out['C_GAP_MgC'].min():.2f}-{out['C_GAP_MgC'].max():.2f} Mg C")
    print(f"CCC area > 0.5: {ccc['AREA_ABOVE50_PERCENT']:.2f}%")
    print(f"Area > 0.5 range: {out['AREA_ABOVE50_PERCENT'].min():.2f}-{out['AREA_ABOVE50_PERCENT'].max():.2f}%")
    print("\nRobustness classes:")
    for row in robustness.itertuples(index=False): print(f"{row.CLASS}: {row.AREA_PERCENT:.2f}%")
    print(f"\nOutputs: {OUTPUT}\n {ROBUSTNESS_OUTPUT}")

if __name__ == "__main__":
    main()