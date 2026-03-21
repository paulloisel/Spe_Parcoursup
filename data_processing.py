import re

import pandas as pd

from varaibles import SPECIALITES

# ── Load ─────────────────────────────────────────────────────────────────────
df = pd.read_parquet(
    "data/fr-esr-parcoursup-enseignements-de-specialite-bacheliers-generaux-2.parquet"
)

# ── Step 1-3: split the doublette column ────────────────────────────────────
# Separator is a comma NOT surrounded by whitespace (e.g. "A,B" but not "A, B")

def split_doublette(dbl: str) -> tuple[str, str]:
    parts = re.split(r',(?!\s)', dbl)
    if len(parts) != 2:
        raise ValueError(f"Expected exactly 2 specialities, got {len(parts)} for: {dbl!r}")
    return parts[0], parts[1]

working = df.copy()
working[["spe_1", "spe_2"]] = working["doublette"].apply(
    lambda x: pd.Series(split_doublette(x))
)

# ── Step 4-5: validate against SPECIALITES.original_all ─────────────────────
all_spe_set = set(SPECIALITES.original_all)
invalid_mask = ~working["spe_1"].isin(all_spe_set) | ~working["spe_2"].isin(all_spe_set)

if invalid_mask.any():
    bad = working.loc[invalid_mask, ["doublette", "spe_1", "spe_2"]].drop_duplicates()
    raise ValueError(
        f"Unknown specialities found (not in SPECIALITES.original_all):\n{bad.to_string()}"
    )
print(f"✓ All specialities belong to SPECIALITES.original_all")

# ── Step 6: drop rows where either spe is not in SPECIALITES.available ───────
available_set = set(SPECIALITES.available)
keep_mask = working["spe_1"].isin(available_set) & working["spe_2"].isin(available_set)
dropped = (~keep_mask).sum()
working = working[keep_mask].copy()
print(f"  Dropped {dropped} rows with unavailable specialities → {len(working)} rows remain")

# ── Step 7: sort spe_1 / spe_2 alphabetically within each row ───────────────
working[["spe_1", "spe_2"]] = working.apply(
    lambda row: pd.Series(sorted([row["spe_1"], row["spe_2"]])),
    axis=1,
)

# ── Step 8: map to UI names via SPECIALITES.original_to_ui ───────────────────
working["doublette"] = working.apply(
    lambda row: f"{SPECIALITES.original_to_ui[row['spe_1']]} + {SPECIALITES.original_to_ui[row['spe_2']]}",
    axis=1,
)
working["spe_1"] = working["spe_1"].map(SPECIALITES.original_to_ui)
working["spe_2"] = working["spe_2"].map(SPECIALITES.original_to_ui)

# ── Step 9: filtered_df ───────────────────────────────────────────────────────
filtered_df = working

filtered_df.to_parquet("NICE_SPE_DF.parquet", index=False)

#We obtain the list of all available doublettes at Nice and their admission rate in a given formation, with doublettes simplified and also separated for further data analysis.