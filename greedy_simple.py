from collections import defaultdict
from models import category_to_dict, compute_expected_burden, safe_ceil

def build_greedy_surveys(df, max_expected_time=480, K=10, q=3):
    df_sorted = df.sort_values(by="required_exposures", ascending=False).reset_index(drop=True)

    surveys = []
    current_survey = []

    for _, row in df_sorted.iterrows():
        category = category_to_dict(row)

        candidate_survey = current_survey + [category]
        candidate_burden = compute_expected_burden(candidate_survey, q=q)

        if len(candidate_survey) <= K and candidate_burden <= max_expected_time:
            current_survey = candidate_survey
        else:
            if current_survey:
                surveys.append(current_survey)
            current_survey = [category]

    if current_survey:
        surveys.append(current_survey)

    return surveys

def allocate_respondents_to_surveys(surveys, planning_target=200):
    remaining = {}
    for survey in surveys:
        for cat in survey:
            remaining[cat["category_id"]] = planning_target

    survey_allocations = []

    for idx, survey in enumerate(surveys, start=1):
        required_n = []

        for cat in survey:
            cat_id = cat["category_id"]
            r = cat["incidence_rate"]
            rem = remaining[cat_id]

            if rem > 0:
                required_n.append(rem / r)

        N_j = safe_ceil(max(required_n)) if required_n else 0

        expected_completes = {}
        for cat in survey:
            cat_id = cat["category_id"]
            r = cat["incidence_rate"]
            delivered = N_j * r
            expected_completes[cat_id] = delivered
            remaining[cat_id] = max(0, remaining[cat_id] - delivered)

        survey_allocations.append({
            "survey_id": idx,
            "respondents_assigned": N_j,
            "categories": survey,
            "expected_completes": expected_completes
        })

    return survey_allocations, remaining

def repair_remaining_categories(remaining, df):
    repair_surveys = []

    for _, row in df.iterrows():
        cat_id = int(row["category_id"])
        rem = remaining.get(cat_id, 0)

        if rem > 0:
            category = category_to_dict(row)
            N_j = safe_ceil(rem / category["incidence_rate"])

            repair_surveys.append({
                "survey_id": None,
                "respondents_assigned": N_j,
                "categories": [category],
                "expected_completes": {
                    cat_id: N_j * category["incidence_rate"]
                }
            })

    return repair_surveys

def compute_expected_completes(all_survey_allocations):
    expected_counts = defaultdict(float)

    for item in all_survey_allocations:
        N_j = item["respondents_assigned"]
        for cat in item["categories"]:
            expected_counts[cat["category_id"]] += N_j * cat["incidence_rate"]

    return expected_counts

def run_greedy_approach(
    df,
    max_expected_time=480,
    K=10,
    q=3,
    planning_target=200
):
    surveys = build_greedy_surveys(
        df=df,
        max_expected_time=max_expected_time,
        K=K,
        q=q
    )

    survey_allocations, remaining = allocate_respondents_to_surveys(
        surveys=surveys,
        planning_target=planning_target
    )

    repair_surveys = repair_remaining_categories(remaining, df)

    start_id = len(survey_allocations) + 1
    for i, item in enumerate(repair_surveys, start=start_id):
        item["survey_id"] = i

    all_survey_allocations = survey_allocations + repair_surveys
    expected_counts = compute_expected_completes(all_survey_allocations)

    return {
        "approach": "Model 1: Greedy",
        "surveys": surveys,
        "allocations": all_survey_allocations,
        "expected_counts": expected_counts,
        "K": K,
        "q": q
    }