import random
import numpy as np
from collections import defaultdict

def simulate_one_month(all_survey_allocations, q=3):
    qualified_counts = defaultdict(int)
    total_time = 0.0
    total_respondents = 0

    for item in all_survey_allocations:
        N_j = item["respondents_assigned"]
        survey = item["categories"]

        for _ in range(N_j):
            respondent_time = q * len(survey)

            for cat in survey:
                if random.random() < cat["incidence_rate"]:
                    qualified_counts[cat["category_id"]] += 1
                    respondent_time += cat["category_length_seconds"]

            total_time += respondent_time
            total_respondents += 1

    avg_time = total_time / total_respondents if total_respondents > 0 else 0.0
    return qualified_counts, avg_time, total_respondents

def estimate_success_rate(all_survey_allocations, df, target_completes=200, q=3, n_simulations=20):
    category_ids = df["category_id"].astype(int).tolist()
    success_count = 0

    for _ in range(n_simulations):
        qualified_counts, _, _ = simulate_one_month(all_survey_allocations, q=q)
        success = all(qualified_counts[cat_id] >= target_completes for cat_id in category_ids)
        if success:
            success_count += 1

    return success_count / n_simulations if n_simulations > 0 else 0.0

def validate_policy(all_survey_allocations, df, target_completes=200, q=3, n_simulations=300):
    results = []
    category_ids = df["category_id"].astype(int).tolist()

    for sim in range(n_simulations):
        qualified_counts, avg_time, total_respondents = simulate_one_month(all_survey_allocations, q=q)
        success = all(qualified_counts[cat_id] >= target_completes for cat_id in category_ids)

        results.append({
            "simulation": sim + 1,
            "avg_time": avg_time,
            "total_respondents": total_respondents,
            "all_categories_hit_target": success
        })

    return results

def summarize_validation(validation_results):
    avg_times = [r["avg_time"] for r in validation_results]
    success_flags = [r["all_categories_hit_target"] for r in validation_results]

    return {
        "success_rate": float(np.mean(success_flags)),
        "mean_avg_time": float(np.mean(avg_times)),
        "max_avg_time": float(np.max(avg_times)),
    }