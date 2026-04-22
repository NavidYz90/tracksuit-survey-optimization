import math
import random

from models import (
    deep_copy_surveys,
    normalize_surveys,
    is_survey_feasible,
    score_solution_for_ga,
    required_exposure_for_category,
)

def select_hard_category_index(survey, planning_target):
    exposures = [required_exposure_for_category(cat, planning_target) for cat in survey]
    return exposures.index(max(exposures))

def try_move_random_category(surveys, max_expected_time, K, q):
    if len(surveys) < 2:
        return surveys, False

    new_surveys = deep_copy_surveys(surveys)

    source_idx = random.randrange(len(new_surveys))
    if len(new_surveys[source_idx]) == 0:
        return surveys, False

    cat_idx = random.randrange(len(new_surveys[source_idx]))
    category = new_surveys[source_idx].pop(cat_idx)

    target_idx = random.randrange(len(new_surveys))
    while target_idx == source_idx and len(new_surveys) > 1:
        target_idx = random.randrange(len(new_surveys))

    new_surveys[target_idx].append(category)

    if not is_survey_feasible(new_surveys[target_idx], max_expected_time, K, q):
        return surveys, False
    if len(new_surveys[source_idx]) > 0 and not is_survey_feasible(new_surveys[source_idx], max_expected_time, K, q):
        return surveys, False

    return normalize_surveys(new_surveys), True

def try_swap_random_categories(surveys, max_expected_time, K, q):
    if len(surveys) < 2:
        return surveys, False

    new_surveys = deep_copy_surveys(surveys)
    idx1, idx2 = random.sample(range(len(new_surveys)), 2)

    if len(new_surveys[idx1]) == 0 or len(new_surveys[idx2]) == 0:
        return surveys, False

    c1 = random.randrange(len(new_surveys[idx1]))
    c2 = random.randrange(len(new_surveys[idx2]))

    new_surveys[idx1][c1], new_surveys[idx2][c2] = new_surveys[idx2][c2], new_surveys[idx1][c1]

    if not is_survey_feasible(new_surveys[idx1], max_expected_time, K, q):
        return surveys, False
    if not is_survey_feasible(new_surveys[idx2], max_expected_time, K, q):
        return surveys, False

    return new_surveys, True

def try_split_hardest_category(surveys, max_expected_time, K, q, planning_target):
    candidate_indices = [i for i, s in enumerate(surveys) if len(s) >= 2]
    if not candidate_indices:
        return surveys, False

    new_surveys = deep_copy_surveys(surveys)
    source_idx = random.choice(candidate_indices)

    cat_idx = select_hard_category_index(new_surveys[source_idx], planning_target)
    category = new_surveys[source_idx].pop(cat_idx)

    if len(new_surveys[source_idx]) > 0 and not is_survey_feasible(new_surveys[source_idx], max_expected_time, K, q):
        return surveys, False

    new_surveys.append([category])
    return normalize_surveys(new_surveys), True

def try_merge_compatible_surveys(surveys, max_expected_time, K, q):
    if len(surveys) < 2:
        return surveys, False

    new_surveys = deep_copy_surveys(surveys)
    idx1, idx2 = random.sample(range(len(new_surveys)), 2)
    merged = new_surveys[idx1] + new_surveys[idx2]

    if not is_survey_feasible(merged, max_expected_time, K, q):
        return surveys, False

    for idx in sorted([idx1, idx2], reverse=True):
        del new_surveys[idx]

    new_surveys.append(merged)
    return normalize_surveys(new_surveys), True

def try_move_hard_category_to_best_survey(surveys, max_expected_time, K, q, planning_target):
    if len(surveys) < 2:
        return surveys, False

    new_surveys = deep_copy_surveys(surveys)

    source_idx = random.randrange(len(new_surveys))
    if len(new_surveys[source_idx]) == 0:
        return surveys, False

    cat_idx = select_hard_category_index(new_surveys[source_idx], planning_target)
    category = new_surveys[source_idx].pop(cat_idx)

    cat_exp = required_exposure_for_category(category, planning_target)

    best_target = None
    best_diff = float("inf")

    for idx, survey in enumerate(new_surveys):
        if idx == source_idx:
            continue

        candidate = survey + [category]
        if not is_survey_feasible(candidate, max_expected_time, K, q):
            continue

        existing_exposures = [required_exposure_for_category(cat, planning_target) for cat in survey]
        if existing_exposures:
            avg_exp = sum(existing_exposures) / len(existing_exposures)
            diff = abs(avg_exp - cat_exp)
        else:
            diff = 0.0

        if diff < best_diff:
            best_diff = diff
            best_target = idx

    if best_target is None:
        return surveys, False

    new_surveys[best_target].append(category)

    if len(new_surveys[source_idx]) > 0 and not is_survey_feasible(new_surveys[source_idx], max_expected_time, K, q):
        return surveys, False

    return normalize_surveys(new_surveys), True

def try_swap_to_reduce_mismatch(surveys, max_expected_time, K, q, planning_target):
    if len(surveys) < 2:
        return surveys, False

    new_surveys = deep_copy_surveys(surveys)
    idx1, idx2 = random.sample(range(len(new_surveys)), 2)

    if len(new_surveys[idx1]) == 0 or len(new_surveys[idx2]) == 0:
        return surveys, False

    c1 = select_hard_category_index(new_surveys[idx1], planning_target)
    c2 = select_hard_category_index(new_surveys[idx2], planning_target)

    new_surveys[idx1][c1], new_surveys[idx2][c2] = new_surveys[idx2][c2], new_surveys[idx1][c1]

    if not is_survey_feasible(new_surveys[idx1], max_expected_time, K, q):
        return surveys, False
    if not is_survey_feasible(new_surveys[idx2], max_expected_time, K, q):
        return surveys, False

    return new_surveys, True

def generate_neighbor(surveys, max_expected_time, K, q, planning_target):
    operators = [
        lambda s: try_move_hard_category_to_best_survey(s, max_expected_time, K, q, planning_target),
        lambda s: try_swap_to_reduce_mismatch(s, max_expected_time, K, q, planning_target),
        lambda s: try_split_hardest_category(s, max_expected_time, K, q, planning_target),
        lambda s: try_move_random_category(s, max_expected_time, K, q),
        lambda s: try_swap_random_categories(s, max_expected_time, K, q),
        lambda s: try_merge_compatible_surveys(s, max_expected_time, K, q),
    ]

    random.shuffle(operators)

    for op in operators:
        candidate, success = op(surveys)
        if success:
            return candidate, True

    return surveys, False

def accept_candidate(current_score, candidate_score, temperature):
    if candidate_score < current_score:
        return True

    if temperature <= 1e-9:
        return False

    delta = candidate_score - current_score
    probability = math.exp(-delta / temperature)
    return random.random() < probability

def local_search_improvement(
    initial_surveys,
    df,
    max_expected_time,
    K,
    q,
    planning_target,
    outer_iterations,
    inner_iterations,
    no_improvement_limit,
    initial_temperature,
    cooling_rate,
    objective_mode="heuristic",
    w_resp=None,
    w_burden=None,
    w_surveys=None,
    respondents_upper_bound=None,
    burden_upper_bound=None,
    surveys_upper_bound=None,
):
    def evaluate(surveys):

        if objective_mode == "ga":
            return score_solution_for_ga(
                surveys=surveys,
                df=df,
                planning_target=planning_target,
                q=q,
                w_resp=w_resp,
                w_burden=w_burden,
                w_surveys=w_surveys,
                respondents_upper_bound=respondents_upper_bound,
                burden_upper_bound=burden_upper_bound,
                surveys_upper_bound=surveys_upper_bound,
            )

        else:
            raise ValueError(f"Unknown objective_mode: {objective_mode}")

    current_surveys = deep_copy_surveys(initial_surveys)
    current_eval = evaluate(current_surveys)

    best_surveys = deep_copy_surveys(current_surveys)
    best_eval = current_eval

    temperature = initial_temperature
    no_improvement_counter = 0

    for _ in range(outer_iterations):
        improved_in_this_temperature = False

        for _ in range(inner_iterations):
            candidate_surveys, changed = generate_neighbor(
                current_surveys,
                max_expected_time=max_expected_time,
                K=K,
                q=q,
                planning_target=planning_target
            )

            if not changed:
                continue

            candidate_eval = evaluate(candidate_surveys)

            if accept_candidate(current_eval["score"], candidate_eval["score"], temperature):
                current_surveys = candidate_surveys
                current_eval = candidate_eval

            if candidate_eval["score"] < best_eval["score"]:
                best_surveys = deep_copy_surveys(candidate_surveys)
                best_eval = candidate_eval
                improved_in_this_temperature = True

        if improved_in_this_temperature:
            no_improvement_counter = 0
        else:
            no_improvement_counter += 1

        temperature *= cooling_rate

        if no_improvement_counter >= no_improvement_limit:
            break

    return best_surveys, best_eval