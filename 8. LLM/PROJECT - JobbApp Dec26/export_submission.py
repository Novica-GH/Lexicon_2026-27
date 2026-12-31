from __future__ import annotations

import csv
import json
from pathlib import Path

OUTPUTS_DIR = Path("outputs")
MODEL_TAG = "llama3.2_1b"


def _load_json(name: str) -> dict:
    path = OUTPUTS_DIR / name
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def export_cover_letters_csv_and_txt() -> None:
    letters = _load_json(f"step8_cover_letters_{MODEL_TAG}.json")
    factcheck = _load_json(f"step9_factcheck_{MODEL_TAG}.json")

    csv_path = OUTPUTS_DIR / "cover_letters_report.csv"
    txt_path = OUTPUTS_DIR / "cover_letters_report.txt"

    rows: list[dict[str, str]] = []
    txt_blocks: list[str] = []

    for cv_name, letter_entry in letters.items():
        fc_entry = factcheck.get(cv_name, {})
        top_ad = letter_entry.get("top_ad", "")
        status = fc_entry.get("status", "unknown")
        attempts = str(fc_entry.get("attempts", ""))
        reasons = "; ".join(fc_entry.get("reasons", []))
        word_count = str(fc_entry.get("word_count", letter_entry.get("word_count", "")))
        final_letter = fc_entry.get("cover_letter", letter_entry.get("cover_letter", ""))

        rows.append(
            {
                "cv": cv_name,
                "top_ad": top_ad,
                "status": status,
                "attempts": attempts,
                "word_count": word_count,
                "reasons": reasons,
                "cover_letter": final_letter,
            }
        )

        txt_blocks.append(
            "\n".join(
                [
                    "=" * 72,
                    f"CV: {cv_name} | Top Ad: {top_ad} | Status: {status} | Words: {word_count}",
                    f"Reasons: {reasons or 'None'}",
                    "-" * 72,
                    final_letter,
                ]
            )
        )

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["cv", "top_ad", "status", "attempts", "word_count", "reasons", "cover_letter"],
        )
        writer.writeheader()
        writer.writerows(rows)

    txt_path.write_text("\n\n".join(txt_blocks) + "\n", encoding="utf-8")
    print(f"Exported {csv_path} and {txt_path}")


def export_results_summary_csv() -> None:
    rankings = _load_json(f"step7_rankings_{MODEL_TAG}.json")
    factcheck = _load_json(f"step9_factcheck_{MODEL_TAG}.json")

    out_path = OUTPUTS_DIR / "results_summary.csv"
    rows: list[dict[str, str]] = []

    for cv_name, rank_entry in rankings.items():
        fc_entry = factcheck.get(cv_name, {})
        top_ad = fc_entry.get("top_ad", "")
        letter_status = fc_entry.get("status", "unknown")

        for item in rank_entry.get("all_ads", rank_entry.get("top_3", [])):
            ad_name = item.get("ad", "")
            rows.append(
                {
                    "cv": cv_name,
                    "ad": ad_name,
                    "extraction_score": str(item.get("score", "")),
                    "is_top_ad_for_cv": str(ad_name == top_ad),
                    "letter_status": letter_status if ad_name == top_ad else "n/a",
                }
            )

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["cv", "ad", "extraction_score", "is_top_ad_for_cv", "letter_status"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Exported {out_path}")


if __name__ == "__main__":
    export_cover_letters_csv_and_txt()
    export_results_summary_csv()

#***************************** END ***********************************************