import argparse
import json
import math
from pathlib import Path

import pandas as pd

from varaibles import SPECIALITES

INPUT_PATH = Path("NICE_SPE_DF.parquet")
OUTPUT_PATH = Path("docs/data/formation-stats.json")
INCLUDED_YEARS = ("2023", "2024")
ELIGIBILITY_THRESHOLD_RATIO = 0.05
REQUIRED_COLUMNS = {
    "annee_du_bac",
    "doublette",
    "formation",
    "voeux",
    "propositions_d_admissions",
    "spe_1",
    "spe_2",
}


def normalize_pair(spe_1: str, spe_2: str) -> tuple[str, str]:
    return tuple(sorted((spe_1, spe_2)))


def pair_id(spe_1: str, spe_2: str) -> str:
    left, right = normalize_pair(spe_1, spe_2)
    return f"{left}::{right}"


def safe_div(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return float(numerator) / float(denominator)


def average_rates(yearly_entries: list[dict]) -> float:
    rates = [entry["admissionRate"] for entry in yearly_entries if entry["admissionRate"] is not None]
    if not rates:
        return 0.0
    return sum(rates) / len(rates)


def load_source_frame(input_path: Path) -> pd.DataFrame:
    df = pd.read_parquet(input_path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    working = df.copy()
    working["annee_du_bac"] = working["annee_du_bac"].astype(str)
    working = working[working["annee_du_bac"].isin(INCLUDED_YEARS)].copy()
    if working.empty:
        raise ValueError(f"No rows left after filtering to years {INCLUDED_YEARS}")

    allowed_specialities = set(SPECIALITES.ui_names)
    seen_specialities = set(working["spe_1"]).union(working["spe_2"])
    unknown = sorted(seen_specialities - allowed_specialities)
    if unknown:
        raise ValueError(f"Unexpected UI specialities in parquet: {unknown}")

    return working


def build_export(df: pd.DataFrame, input_path: Path) -> dict:
    base_df = df.assign(
        pair_id=df.apply(lambda row: pair_id(row["spe_1"], row["spe_2"]), axis=1),
        pair_label=df.apply(
            lambda row: " + ".join(normalize_pair(row["spe_1"], row["spe_2"])),
            axis=1,
        ),
        spe_1_norm=df.apply(lambda row: normalize_pair(row["spe_1"], row["spe_2"])[0], axis=1),
        spe_2_norm=df.apply(lambda row: normalize_pair(row["spe_1"], row["spe_2"])[1], axis=1),
    )

    formation_yearly_df = (
        base_df.groupby(["formation", "annee_du_bac"], as_index=False)
        .agg(
            voeux=("voeux", "sum"),
            propositions=("propositions_d_admissions", "sum"),
        )
        .sort_values(["formation", "annee_du_bac"])
    )
    pair_yearly_df = (
        base_df.groupby(
            ["formation", "pair_id", "pair_label", "spe_1_norm", "spe_2_norm", "annee_du_bac"],
            as_index=False,
        )
        .agg(
            voeux=("voeux", "sum"),
            propositions=("propositions_d_admissions", "sum"),
        )
        .sort_values(["formation", "pair_id", "annee_du_bac"])
    )

    formation_stats = {}
    formations = sorted(formation_yearly_df["formation"].unique().tolist())
    for formation in formations:
        formation_year_rows = formation_yearly_df[formation_yearly_df["formation"] == formation]
        yearly_stats = []
        total_voeux = int(formation_year_rows["voeux"].sum())
        total_propositions = float(formation_year_rows["propositions"].sum())

        for year in INCLUDED_YEARS:
            year_rows = formation_year_rows[formation_year_rows["annee_du_bac"] == year]
            if year_rows.empty:
                yearly_stats.append(
                    {
                        "year": year,
                        "voeux": 0,
                        "propositions": 0.0,
                        "admissionRate": None,
                        "hasData": False,
                    }
                )
                continue

            row = year_rows.iloc[0]
            yearly_stats.append(
                {
                    "year": year,
                    "voeux": int(row["voeux"]),
                    "propositions": float(row["propositions"]),
                    "admissionRate": safe_div(row["propositions"], row["voeux"]),
                    "hasData": True,
                }
            )

        normal_admission_rate = average_rates(yearly_stats)
        pair_rows = pair_yearly_df[pair_yearly_df["formation"] == formation]
        pair_stats_map = {}

        for pair_key in pair_rows["pair_id"].drop_duplicates().tolist():
            pair_group = pair_rows[pair_rows["pair_id"] == pair_key]
            first_row = pair_group.iloc[0]
            pair_yearly_stats = []
            pair_voeux_total = int(pair_group["voeux"].sum())
            pair_propositions_total = float(pair_group["propositions"].sum())

            for year in INCLUDED_YEARS:
                year_rows = pair_group[pair_group["annee_du_bac"] == year]
                if year_rows.empty:
                    pair_yearly_stats.append(
                        {
                            "year": year,
                            "voeux": 0,
                            "propositions": 0.0,
                            "admissionRate": None,
                            "hasData": False,
                        }
                    )
                    continue

                row = year_rows.iloc[0]
                pair_yearly_stats.append(
                    {
                        "year": year,
                        "voeux": int(row["voeux"]),
                        "propositions": float(row["propositions"]),
                        "admissionRate": safe_div(row["propositions"], row["voeux"]),
                        "hasData": True,
                    }
                )

            pair_admission_rate = average_rates(pair_yearly_stats)
            admission_advantage_points = (pair_admission_rate - normal_admission_rate) * 100.0
            admission_advantage_pct = (
                0.0
                if normal_admission_rate == 0
                else ((pair_admission_rate / normal_admission_rate) - 1.0) * 100.0
            )
            candidate_share = safe_div(pair_voeux_total, total_voeux)

            pair_stats_map[pair_key] = {
                "label": first_row["pair_label"],
                "spe1": first_row["spe_1_norm"],
                "spe2": first_row["spe_2_norm"],
                "pairVoeux": pair_voeux_total,
                "pairPropositions": pair_propositions_total,
                "pairAdmissionRate": pair_admission_rate,
                "admissionAdvantagePct": admission_advantage_pct,
                "admissionAdvantagePoints": admission_advantage_points,
                "effectiveAdmissionRate": pair_admission_rate,
                "candidateShare": candidate_share,
                "lowSampleWarning": candidate_share < ELIGIBILITY_THRESHOLD_RATIO,
                "yearly": pair_yearly_stats,
            }

        sorted_pairs = sorted(
            pair_stats_map.items(),
            key=lambda item: (-item[1]["effectiveAdmissionRate"], item[1]["label"]),
        )
        formation_stats[formation] = {
            "normalAdmissionRate": normal_admission_rate,
            "totalVoeux": total_voeux,
            "totalPropositions": total_propositions,
            "yearly": yearly_stats,
            "pairs": dict(sorted_pairs),
        }

    return {
        "metadata": {
            "sourceFile": input_path.name,
            "includedYears": list(INCLUDED_YEARS),
            "thresholdRatio": ELIGIBILITY_THRESHOLD_RATIO,
            "admissionMetric": "propositions_d_admissions / voeux",
        },
        "specialities": list(SPECIALITES.ui_names),
        "formations": formations,
        "formationStats": formation_stats,
    }


def verify_export(data: dict) -> None:
    allowed_specialities = set(data["specialities"])
    if sorted(data["metadata"]["includedYears"]) != sorted(INCLUDED_YEARS):
        raise AssertionError("Export metadata years do not match expected year filter")

    for formation in data["formations"]:
        stats = data["formationStats"][formation]
        if [entry["year"] for entry in stats["yearly"]] != list(INCLUDED_YEARS):
            raise AssertionError(f"Year ordering mismatch for {formation}")

        expected_normal = average_rates(stats["yearly"])
        if not math.isclose(stats["normalAdmissionRate"], expected_normal, rel_tol=1e-9, abs_tol=1e-12):
            raise AssertionError(f"Normal admission rate mismatch for {formation}")

        for key, pair_stats in stats["pairs"].items():
            if key != pair_id(pair_stats["spe1"], pair_stats["spe2"]):
                raise AssertionError(f"Unstable pair id for {formation}: {key}")
            if pair_stats["spe1"] not in allowed_specialities or pair_stats["spe2"] not in allowed_specialities:
                raise AssertionError(f"Unexpected speciality in pair {key} for {formation}")
            if [entry["year"] for entry in pair_stats["yearly"]] != list(INCLUDED_YEARS):
                raise AssertionError(f"Year ordering mismatch for {formation} / {key}")

            expected_pair_rate = average_rates(pair_stats["yearly"])
            if not math.isclose(
                pair_stats["pairAdmissionRate"], expected_pair_rate, rel_tol=1e-9, abs_tol=1e-12
            ):
                raise AssertionError(f"Pair admission rate mismatch for {formation} / {key}")
            if not math.isclose(
                pair_stats["effectiveAdmissionRate"], pair_stats["pairAdmissionRate"], rel_tol=1e-9, abs_tol=1e-12
            ):
                raise AssertionError(f"Effective rate mismatch for {formation} / {key}")

            expected_advantage_points = (pair_stats["pairAdmissionRate"] - stats["normalAdmissionRate"]) * 100.0
            if not math.isclose(
                pair_stats["admissionAdvantagePoints"], expected_advantage_points, rel_tol=1e-9, abs_tol=1e-12
            ):
                raise AssertionError(f"Advantage points mismatch for {formation} / {key}")

            if stats["normalAdmissionRate"] == 0:
                expected_advantage_pct = 0.0
            else:
                expected_advantage_pct = (
                    (pair_stats["pairAdmissionRate"] / stats["normalAdmissionRate"]) - 1.0
                ) * 100.0
            if not math.isclose(
                pair_stats["admissionAdvantagePct"], expected_advantage_pct, rel_tol=1e-9, abs_tol=1e-12
            ):
                raise AssertionError(f"Advantage mismatch for {formation} / {key}")

            expected_candidate_share = safe_div(pair_stats["pairVoeux"], stats["totalVoeux"])
            if not math.isclose(
                pair_stats["candidateShare"], expected_candidate_share, rel_tol=1e-9, abs_tol=1e-12
            ):
                raise AssertionError(f"Candidate share mismatch for {formation} / {key}")
            expected_warning = expected_candidate_share < ELIGIBILITY_THRESHOLD_RATIO
            if pair_stats["lowSampleWarning"] != expected_warning:
                raise AssertionError(f"Warning mismatch for {formation} / {key}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the static formation stats JSON for the docs app.")
    parser.add_argument("--input", type=Path, default=INPUT_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate the input and export shape without writing the JSON file.",
    )
    args = parser.parse_args()

    df = load_source_frame(args.input)
    exported = build_export(df, args.input)
    verify_export(exported)

    if args.check:
        print(
            f"Validated export for {len(exported['formations'])} formations "
            f"using years {', '.join(exported['metadata']['includedYears'])}."
        )
        return

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(exported, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output} with {len(exported['formations'])} formations.")


if __name__ == "__main__":
    main()
