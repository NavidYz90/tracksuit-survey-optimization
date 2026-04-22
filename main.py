import random
import numpy as np

from config import (
    DEFAULT_K,
    DEFAULT_Q,
    MAX_EXPECTED_TIME,
    N_SIMULATIONS,
    RANDOM_SEED,
    TARGET_COMPLETES,
    PLANNING_TARGET,

    GA_SA_POPULATION_SIZE,
    GA_SA_GENERATIONS,
    GA_SA_CROSSOVER_RATE,
    GA_SA_MUTATION_RATE,
    GA_SA_TOURNAMENT_SIZE,
    GA_SA_USE_LOCAL_SEARCH,
    GA_SA_LS_OUTER_ITERATIONS,
    GA_SA_LS_INNER_ITERATIONS,
    GA_SA_LS_NO_IMPROVEMENT_LIMIT,
    GA_SA_LS_INITIAL_TEMPERATURE,
    GA_SA_LS_COOLING_RATE,
    GA_SA_RESPONDENTS_UPPER_BOUND,
    GA_SA_BURDEN_UPPER_BOUND,
    GA_SA_SURVEYS_UPPER_BOUND,

    GREEDY_GA_SA_POPULATION_SIZE,
    GREEDY_GA_SA_GENERATIONS,
    GREEDY_GA_SA_CROSSOVER_RATE,
    GREEDY_GA_SA_MUTATION_RATE,
    GREEDY_GA_SA_TOURNAMENT_SIZE,
    GREEDY_GA_SA_USE_LOCAL_SEARCH,
    GREEDY_GA_SA_LS_OUTER_ITERATIONS,
    GREEDY_GA_SA_LS_INNER_ITERATIONS,
    GREEDY_GA_SA_LS_NO_IMPROVEMENT_LIMIT,
    GREEDY_GA_SA_LS_INITIAL_TEMPERATURE,
    GREEDY_GA_SA_LS_COOLING_RATE,
    GREEDY_GA_SA_RESPONDENTS_UPPER_BOUND,
    GREEDY_GA_SA_BURDEN_UPPER_BOUND,
    GREEDY_GA_SA_SURVEYS_UPPER_BOUND,
)
from data_loader import load_and_prepare_data
from greedy_simple import run_greedy_approach
from reporting import print_plan_summary, print_validation_summary
from simulation import validate_policy, summarize_validation
from ga_sa import run_pure_ga_sa_approach
from greedy_ga_sa import run_hybrid_greedy_ga_sa_approach

def ask_user_choice():
    print("\n Please select an approach:")
    print("\n1. Greedy Approach")
    print("\n2. Pure Metaheuristic (GA + SA Local Search) Approach")
    print("\n3. Hybrid Greedy-Seeded Metaheuristic (Greedy + GA + SA Local Search) Approach")
    return input("\n Please enter 1, 2, or 3: ").strip()

def ask_optional_parameters():
    print("\nPress Enter to use defaults.")
    
    k_input = input(
    f"Enter K = maximum number of categories (qualifiers) shown to a respondent in a single survey "
    f"[default {DEFAULT_K}]: "
    ).strip()

    q_input = input(
        f"Enter q = additional time cost (in seconds) per category qualifier shown to a respondent "
        f"[default {DEFAULT_Q}]: "
    ).strip()

    K = int(k_input) if k_input else DEFAULT_K
    q = float(q_input) if q_input else DEFAULT_Q
    return K, q

def ask_ga_weights():

    print("\nEnter weights for the selected GA-based model (press Enter to use defaults).")

    w1_input = input(
        "Weight for total respondents (controls overall survey cost, fewer respondents makes lower cost) "
        "[default 0.9]: "
    ).strip()

    w2_input = input(
        "Weight for average respondent survey time (controls respondent experience, shorter surveys are better) "
        "[default 0.05]: "
    ).strip()

    w3_input = input(
        "Weight for number of surveys (if the user wants fewer surveys) "
        "[default 0.05]: "
    ).strip()

    w1 = float(w1_input) if w1_input else 0.9
    w2 = float(w2_input) if w2_input else 0.05
    w3 = float(w3_input) if w3_input else 0.05

    if w1 < 0 or w2 < 0 or w3 < 0:
        raise ValueError("Weights must be non-negative.")

    if (w1 + w2 + w3) <= 0:
        raise ValueError("At least one weight must be positive.")

    return w1, w2, w3

def main():
    random.seed(RANDOM_SEED)
    np.random.seed(RANDOM_SEED)

    csv_path = "fake_category_data.csv"
    df = load_and_prepare_data(csv_path)

    choice = ask_user_choice()
    K, q = ask_optional_parameters()

    ga_weights = None
    if choice in {"2", "3"}:
        ga_weights = ask_ga_weights()

    

    if choice == "1":
        result = run_greedy_approach(
            df=df,
            max_expected_time=MAX_EXPECTED_TIME,
            K=K,
            q=q,
            planning_target=PLANNING_TARGET
        )

    elif choice == "2":
        w1, w2, w3 = ga_weights

        result = run_pure_ga_sa_approach(
            df=df,
            max_expected_time=MAX_EXPECTED_TIME,
            K=K,
            q=q,
            planning_target=PLANNING_TARGET,
            population_size=GA_SA_POPULATION_SIZE,
            generations=GA_SA_GENERATIONS,
            crossover_rate=GA_SA_CROSSOVER_RATE,
            mutation_rate=GA_SA_MUTATION_RATE,
            tournament_size=GA_SA_TOURNAMENT_SIZE,
            weight_respondents=w1,
            weight_burden=w2,
            weight_surveys=w3,
            respondents_upper_bound=GA_SA_RESPONDENTS_UPPER_BOUND,
            burden_upper_bound=GA_SA_BURDEN_UPPER_BOUND,
            surveys_upper_bound=GA_SA_SURVEYS_UPPER_BOUND,
            use_local_search=GA_SA_USE_LOCAL_SEARCH,
            ls_outer_iterations=GA_SA_LS_OUTER_ITERATIONS,
            ls_inner_iterations=GA_SA_LS_INNER_ITERATIONS,
            ls_no_improvement_limit=GA_SA_LS_NO_IMPROVEMENT_LIMIT,
            ls_initial_temperature=GA_SA_LS_INITIAL_TEMPERATURE,
            ls_cooling_rate=GA_SA_LS_COOLING_RATE
        )

    elif choice == "3":
        w1, w2, w3 = ga_weights

        result = run_hybrid_greedy_ga_sa_approach(
            df=df,
            max_expected_time=MAX_EXPECTED_TIME,
            K=K,
            q=q,
            planning_target=PLANNING_TARGET,
            population_size=GREEDY_GA_SA_POPULATION_SIZE,
            generations=GREEDY_GA_SA_GENERATIONS,
            crossover_rate=GREEDY_GA_SA_CROSSOVER_RATE,
            mutation_rate=GREEDY_GA_SA_MUTATION_RATE,
            tournament_size=GREEDY_GA_SA_TOURNAMENT_SIZE,
            weight_respondents=w1,
            weight_burden=w2,
            weight_surveys=w3,
            respondents_upper_bound=GREEDY_GA_SA_RESPONDENTS_UPPER_BOUND,
            burden_upper_bound=GREEDY_GA_SA_BURDEN_UPPER_BOUND,
            surveys_upper_bound=GREEDY_GA_SA_SURVEYS_UPPER_BOUND,
            use_local_search=GREEDY_GA_SA_USE_LOCAL_SEARCH,
            ls_outer_iterations=GREEDY_GA_SA_LS_OUTER_ITERATIONS,
            ls_inner_iterations=GREEDY_GA_SA_LS_INNER_ITERATIONS,
            ls_no_improvement_limit=GREEDY_GA_SA_LS_NO_IMPROVEMENT_LIMIT,
            ls_initial_temperature=GREEDY_GA_SA_LS_INITIAL_TEMPERATURE,
            ls_cooling_rate=GREEDY_GA_SA_LS_COOLING_RATE
        )

    else:
        raise ValueError("Invalid choice. Please enter 1, 2, or 3.")

    print_plan_summary(result, q=q)

    validation_results = validate_policy(
        all_survey_allocations=result["allocations"],
        df=df,
        target_completes=TARGET_COMPLETES,
        q=q,
        n_simulations=N_SIMULATIONS
    )

    validation_summary = summarize_validation(validation_results)
    print_validation_summary(validation_summary)

if __name__ == "__main__":
    main()