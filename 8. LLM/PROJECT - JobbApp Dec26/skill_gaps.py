from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

OUTPUTS_DIR = Path("outputs")
MODEL_TAG = "llama3.2_1b"



def build_skill_gap_recommendations(
    min_score: float = 0.0,
    max_score: float = 99.9,
    top_n: int = 5,
) -> dict[str, list[dict[str, object]]]:
    """Identify the most frequent missing skills from near-match job ads per CV."""
    matches_path = OUTPUTS_DIR / f"step6_matches_{MODEL_TAG}.json"
    rankings_path = OUTPUTS_DIR / f"step7_rankings_{MODEL_TAG}.json"

    if not matches_path.exists() or not rankings_path.exists():
        print("Missing Step 6 or Step 7 JSON files in outputs/.")
        return {}

    matches_data = json.loads(matches_path.read_text(encoding="utf-8"))
    rankings_data = json.loads(rankings_path.read_text(encoding="utf-8"))

    recommendations: dict[str, list[dict[str, object]]] = {}


    for cv_name, rank_entry in rankings_data.items():
        missing_counter: Counter[str] = Counter()
        example_ads: dict[str, list[str]] = {}

        for ad_item in rank_entry.get("all_ads", rank_entry.get("top_3", [])):
            ad_name = ad_item.get("ad", "")
            score = float(ad_item.get("score", 0.0))
            if not (min_score <= score <= max_score):
                continue

            for m in matches_data.get(ad_name, {}).get(cv_name, []):
                if not m.get("met", False):
                    skill = (m.get("skill") or "").strip()
                    if not skill:
                        continue
                    missing_counter[skill] += 1
                    example_ads.setdefault(skill, []).append(ad_name)

        top_missing = [
            {
                "skill": skill,
                "missing_count": count,
                "ads": sorted(set(example_ads[skill])),
            }
            for skill, count in missing_counter.most_common(top_n)
        ]
        recommendations[cv_name] = top_missing

    out_path = OUTPUTS_DIR / f"go_further_skill_gaps_{MODEL_TAG}.json"
    out_path.write_text(
        json.dumps(recommendations, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved skill-gap recommendations to {out_path}")
    return recommendations


if __name__ == "__main__":
    build_skill_gap_recommendations()



#################
# Output: 
###############
#***********************************************************************************
# Saved skill-gap recommendations to outputs\go_further_skill_gaps_llama3.2_1b.json
#**********************************************************************************