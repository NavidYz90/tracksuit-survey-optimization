import math
import copy
from collections import defaultdict
from simulation import estimate_success_rate

def category_to_dict(row):
    return {
        "category_id": int(row["category_id"]),
        "category_name": row["category_name"],
        "incidence_rate": float(row["incidence_rate"]),
        "category_length_seconds": float(row["category_length_seconds"]),
        "expected_time": float(row["expected_time"]),
    }

def compute_expected_burden(categories, q: float) -> float:
    expected_time_sum = sum(cat["expected_time"] for cat in categories)
    return expected_time_sum + q * len(categories)

def is_survey_feasible(survey, max_expected_time, K, q):
    if len(survey) == 0:
        return True
    if len(survey) > K:
        return False
    burden = compute_expected_burden(survey, q)
    return burden <= max_expected_time

def deep_copy_surveys(surveys):
    return copy.deepcopy(surveys)

def safe_ceil(x: float) -> int:
    return int(math.ceil(x))

def normalize_surveys(surveys):
    return [survey for survey in surveys if len(survey) > 0]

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

def build_full_allocation_plan(surveys, df, planning_target):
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

    return all_survey_allocations, expected_counts

def required_exposure_for_category(cat, planning_target):
    return planning_target / cat["incidence_rate"]

def df_to_category_list(df):
    return [category_to_dict(row) for _, row in df.iterrows()]

def decode_chromosome_to_surveys(chromosome, categories):
    """
    chromosome[i] = survey label for categories[i]
    """
    grouped = defaultdict(list)
    for idx, label in enumerate(chromosome):
        grouped[label].append(copy.deepcopy(categories[idx]))

    # normalize labels by sorted order
    surveys = [grouped[key] for key in sorted(grouped.keys())]
    return normalize_surveys(surveys)

def repair_surveys(surveys, max_expected_time, K, q, planning_target):
    """
    Repair infeasible surveys by splitting categories out one by one.
    """
    repaired = []

    for survey in surveys:
        current = []

        # sort hardest / largest expected-time categories first for safer repair
        sorted_survey = sorted(
            survey,
            key=lambda c: (
                required_exposure_for_category(c, planning_target),
                c["expected_time"]
            ),
            reverse=True
        )

        for cat in sorted_survey:
            candidate = current + [cat]
            if is_survey_feasible(candidate, max_expected_time, K, q):
                current = candidate
            else:
                if current:
                    repaired.append(current)
                current = [cat]

        if current:
            repaired.append(current)

    return normalize_surveys(repaired)

def compute_weighted_average_burden(surveys, allocations, q):
    total_respondents = sum(item["respondents_assigned"] for item in allocations)
    if total_respondents == 0:
        return 0.0

    weighted_sum = 0.0
    for item in allocations:
        burden = compute_expected_burden(item["categories"], q)
        weighted_sum += burden * item["respondents_assigned"]

    return weighted_sum / total_respondents

def compute_overallocation_waste(all_survey_allocations, planning_target):
    total_waste = 0.0
    expected_counts = compute_expected_completes(all_survey_allocations)

    for _, value in expected_counts.items():
        total_waste += max(0.0, value - planning_target)

    return total_waste

def survey_exposure_mismatch(survey, planning_target):
    if len(survey) <= 1:
        return 0.0

    exposures = [required_exposure_for_category(cat, planning_target) for cat in survey]
    return max(exposures) - min(exposures)

def total_exposure_mismatch(surveys, planning_target):
    return sum(survey_exposure_mismatch(survey, planning_target) for survey in surveys)

def score_solution_for_ga(
    surveys,
    df,
    planning_target,
    q,
    w_resp,
    w_burden,
    w_surveys,
    respondents_upper_bound,
    burden_upper_bound,
    surveys_upper_bound,
):
    allocations, expected_counts = build_full_allocation_plan(
        surveys=surveys,
        df=df,
        planning_target=planning_target
    )

    total_respondents = sum(item["respondents_assigned"] for item in allocations)
    weighted_avg_burden = compute_weighted_average_burden(
        surveys=surveys,
        allocations=allocations,
        q=q
    )
    num_surveys = len(surveys)

    eps = 1e-9
    norm_resp = total_respondents / (respondents_upper_bound + eps)
    norm_burden = weighted_avg_burden / (burden_upper_bound + eps)
    norm_surveys = num_surveys / (surveys_upper_bound + eps)

    score = (
        w_resp * norm_resp
        + w_burden * norm_burden
        + w_surveys * norm_surveys
    )

    return {
        "score": score,
        "total_respondents": total_respondents,
        "weighted_avg_burden": weighted_avg_burden,
        "num_surveys": num_surveys,
        "allocations": allocations,
        "expected_counts": expected_counts,
    }