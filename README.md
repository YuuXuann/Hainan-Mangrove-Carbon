# Hainan Mangrove Age–Carbon Analysis

This repository provides the derived data and Python scripts used to reproduce the carbon stock calculations and sensitivity analyses for post-2000 mangroves in Hainan Island.

The original spatial preprocessing was conducted in ArcGIS 10.2. The scripts provided here reproduce the carbon stock calculations from the archived pixel-level derived dataset and implement the sensitivity analyses.

## Repository structure

```text
Hainan_Mangrove_Carbon/
│
├── README.md
├── requirements.txt
│
├── data/
│   └── HN_Post2000_CarbonInput.csv
│
├── scripts/
│   ├── 01_run_carbon_analysis.py
│   ├── 02_run_soc_sensitivity.py
│   └── 03_run_recovery_model_sensitivity.py
│
└── results/
```

The `results` directory is automatically created by the scripts and contains generated summary tables.

## Data

### HN_Post2000_CarbonInput.csv

| Field             | Description                                                              |
| ----------------- | ------------------------------------------------------------------------ |
| `CELL_ID`         | Unique 30 m pixel identifier                                             |
| `AGE`             | Mangrove age in 2023 (years)                                             |
| `REGION`          | Regional code                                                            |
| `LAT`             | Pixel latitude in decimal degrees                                        |
| `SOC_MATURE_LOW`  | Mature-reference SOC under the lower SOC prediction bound (Mg C pixel⁻¹) |
| `SOC_MATURE_MEAN` | Mature-reference SOC under the mean SOC prediction (Mg C pixel⁻¹)        |
| `SOC_MATURE_HIGH` | Mature-reference SOC under the upper SOC prediction bound (Mg C pixel⁻¹) |

## Software requirements

Software requirements

The analyses were implemented in Python and require the following packages:

* Python 3.10 or later
* NumPy 1.24 or later
* pandas 2.0 or later

The scripts use relative paths and can be run after moving the entire repository to another directory or computer.

## Citation

Citation information and the permanent repository DOI will be added after the archived dataset is deposited.
