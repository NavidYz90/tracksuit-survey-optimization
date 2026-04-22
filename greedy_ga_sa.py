import random
from greedy_simple import build_greedy_surveys
from heuristic_mid import local_search_improvement, generate_neighbor
from models import (
    df_to_category_list,
    decode_chromosome_to_surveys,
    repair_surveys,
    build_full_allocation_plan,
    compute_weighted_average_burden,
)
# ---------------------------------------------------
# Chromosome helpers
# ---------------------------------------------------
def random_chromosome(num_categories, max_initial_surveys):
    return [random.randint(0, max_initial_surveys - 1) for _ in range(num_categories)]

def surveys_to_chromosome(surveys, categories):
    cat_id_to_label = {}
    for label, survey in enumerate(surveys):
        for cat in survey:
            cat_id_to_label[cat["category_id"]] = label

    chromosome = []
    for cat in categories:
        chromosome.append(cat_id_to_label[cat["category_id"]])

    return chromosome


def relabel_chromosome(chromosome):
    mapping = {}
    next_label = 0
    new_chromosome = []

    for gene in chromosome:
        if gene not in mapping:
            mapping[gene] = next_label
            next_label += 1
        new_chromosome.append(mapping[gene])

    return new_chromosome


# ---------------------------------------------------
# Initialization
# ---------------------------------------------------

def initialize_population(df, population_size, max_expected_time, K, q):
    categories = df_to_category_list(df)
    num_categories = len(categories)

    population = []

    # Seed 1: greedy solution
    greedy_surveys = build_greedy_surveys(
        df=df,
        max_expected_time=max_expected_time,
        K=K,
        q=q
    )
    greedy_chromosome = surveys_to_chromosome(greedy_surveys, categories)
    population.append(relabel_chromosome(greedy_chromosome))

    # Additional seeded variants based on greedy perturbation
    while len(population) < max(5, population_size // 4):
        new_chrom = greedy_chromosome[:]

        for _ in range(max(1, num_categories // 10)):
            idx = random.randrange(num_categories)
            new_chrom[idx] = random.randint(0, max(new_chrom) + 1)

        population.append(relabel_chromosome(new_chrom))

    # Random individuals for diversity
    while len(population) < population_size:
        chrom = random_chromosome(
            num_categories,
            max_initial_surveys=max(3, num_categories // 5)
        )
        population.append(relabel_chromosome(chrom))

    return population



# ---------------------------------------------------
# Raw objective evaluation
# ---------------------------------------------------

def evaluate_surveys_raw(
    surveys,
    df,
    planning_target,
    q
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

    return {
        "total_respondents": total_respondents,
        "weighted_avg_burden": weighted_avg_burden,
        "num_surveys": num_surveys,
        "allocations": allocations,
        "expected_counts": expected_counts,
        "surveys": surveys,
    }


def decode_and_evaluate_raw(
    chromosome,
    df,
    planning_target,
    max_expected_time,
    K,
    q,
    w_resp,
    w_burden,
    w_surveys,
    respondents_upper_bound,
    burden_upper_bound,
    surveys_upper_bound,
    use_local_search=False,
    apply_local_search=False,
    ls_outer_iterations=12,
    ls_inner_iterations=5,
    ls_no_improvement_limit=12,
    ls_initial_temperature=8.0,
    ls_cooling_rate=0.97,
):
    categories = df_to_category_list(df)
    surveys = decode_chromosome_to_surveys(chromosome, categories)

    surveys = repair_surveys(
        surveys=surveys,
        max_expected_time=max_expected_time,
        K=K,
        q=q,
        planning_target=planning_target
    )

    if use_local_search and apply_local_search:
        improved_surveys, _ = local_search_improvement(
            initial_surveys=surveys,
            df=df,
            max_expected_time=max_expected_time,
            K=K,
            q=q,
            planning_target=planning_target,
            outer_iterations=ls_outer_iterations,
            inner_iterations=ls_inner_iterations,
            no_improvement_limit=ls_no_improvement_limit,
            initial_temperature=ls_initial_temperature,
            cooling_rate=ls_cooling_rate,
            objective_mode="ga",
            w_resp=w_resp,
            w_burden=w_burden,
            w_surveys=w_surveys,
            respondents_upper_bound=respondents_upper_bound,
            burden_upper_bound=burden_upper_bound,
            surveys_upper_bound=surveys_upper_bound,
        )
        surveys = improved_surveys

    raw_eval = evaluate_surveys_raw(
        surveys=surveys,
        df=df,
        planning_target=planning_target,
        q=q
    )

    return {
        "chromosome": relabel_chromosome(chromosome),
        "surveys": surveys,
        "total_respondents": raw_eval["total_respondents"],
        "weighted_avg_burden": raw_eval["weighted_avg_burden"],
        "num_surveys": raw_eval["num_surveys"],
        "allocations": raw_eval["allocations"],
        "expected_counts": raw_eval["expected_counts"],
        "fitness": None,
    }


# ---------------------------------------------------
# Fitness normalization
# ---------------------------------------------------

def assign_weighted_fitness(
    population,
    w_resp,
    w_burden,
    w_surveys,
    respondents_upper_bound,
    burden_upper_bound,
    surveys_upper_bound,
):
    eps = 1e-9

    for ind in population:
        norm_resp = ind["total_respondents"] / (respondents_upper_bound + eps)
        norm_burden = ind["weighted_avg_burden"] / (burden_upper_bound + eps)
        norm_surveys = ind["num_surveys"] / (surveys_upper_bound + eps)

        ind["fitness"] = (
            w_resp * norm_resp
            + w_burden * norm_burden
            + w_surveys * norm_surveys
        )


# ---------------------------------------------------
# Selection
# ---------------------------------------------------

def tournament_selection(population, tournament_size=2):
    competitors = random.sample(population, tournament_size)
    competitors = sorted(competitors, key=lambda ind: ind["fitness"])
    return competitors[0]


# ---------------------------------------------------
# Crossover + mutation
# ---------------------------------------------------

def uniform_crossover(parent1, parent2, crossover_rate):
    c1 = parent1["chromosome"][:]
    c2 = parent2["chromosome"][:]

    if random.random() > crossover_rate:
        return relabel_chromosome(c1), relabel_chromosome(c2)

    for i in range(len(c1)):
        if random.random() < 0.5:
            c1[i], c2[i] = c2[i], c1[i]

    return relabel_chromosome(c1), relabel_chromosome(c2)


def mutate_chromosome(
    chromosome,
    mutation_rate,
    df,
    max_expected_time,
    K,
    q,
    planning_target
):
    if random.random() > mutation_rate:
        return relabel_chromosome(chromosome[:])

    categories = df_to_category_list(df)
    surveys = decode_chromosome_to_surveys(chromosome, categories)
    surveys = repair_surveys(
        surveys=surveys,
        max_expected_time=max_expected_time,
        K=K,
        q=q,
        planning_target=planning_target
    )

    mutated_surveys, changed = generate_neighbor(
        surveys,
        max_expected_time=max_expected_time,
        K=K,
        q=q,
        planning_target=planning_target
    )

    if not changed:
        return relabel_chromosome(chromosome[:])

    return relabel_chromosome(surveys_to_chromosome(mutated_surveys, categories))


# ---------------------------------------------------
# Main GA
# ---------------------------------------------------

def run_hybrid_greedy_ga_sa_optimization(
    df,
    population_size,
    generations,
    crossover_rate,
    mutation_rate,
    tournament_size,
    planning_target,
    max_expected_time,
    K,
    q,
    w_resp,
    w_burden,
    w_surveys,
    respondents_upper_bound,
    burden_upper_bound,
    surveys_upper_bound,
    use_local_search=False,
    ls_outer_iterations=12,
    ls_inner_iterations=5,
    ls_no_improvement_limit=12,
    ls_initial_temperature=8.0,
    ls_cooling_rate=0.97,
    verbose=True,
    print_every=5
):
    initial_chromosomes = initialize_population(
        df=df,
        population_size=population_size,
        max_expected_time=max_expected_time,
        K=K,
        q=q
    )

    population = [
        decode_and_evaluate_raw(
            chromosome=chrom,
            df=df,
            planning_target=planning_target,
            max_expected_time=max_expected_time,
            K=K,
            q=q,
            use_local_search=use_local_search,
            apply_local_search=False,
            ls_outer_iterations=ls_outer_iterations,
            ls_inner_iterations=ls_inner_iterations,
            ls_no_improvement_limit=ls_no_improvement_limit,
            ls_initial_temperature=ls_initial_temperature,
            ls_cooling_rate=ls_cooling_rate,
            w_resp=w_resp,
            w_burden=w_burden,
            w_surveys=w_surveys,
            respondents_upper_bound=respondents_upper_bound,
            burden_upper_bound=burden_upper_bound,
            surveys_upper_bound=surveys_upper_bound,
        )
        for chrom in initial_chromosomes
    ]

    assign_weighted_fitness(
    population,
    w_resp,
    w_burden,
    w_surveys,
    respondents_upper_bound,
    burden_upper_bound,
    surveys_upper_bound,
    )

    best_global = min(population, key=lambda ind: ind["fitness"]).copy()

    history = []

    for gen in range(generations):
        offspring = []

        while len(offspring) < population_size:
            parent1 = tournament_selection(population, tournament_size=tournament_size)
            parent2 = tournament_selection(population, tournament_size=tournament_size)

            child1_chrom, child2_chrom = uniform_crossover(
                parent1, parent2, crossover_rate
            )

            child1_chrom = mutate_chromosome(
                child1_chrom,
                mutation_rate,
                df=df,
                max_expected_time=max_expected_time,
                K=K,
                q=q,
                planning_target=planning_target
            )

            child2_chrom = mutate_chromosome(
                child2_chrom,
                mutation_rate,
                df=df,
                max_expected_time=max_expected_time,
                K=K,
                q=q,
                planning_target=planning_target
            )

            child1 = decode_and_evaluate_raw(
                chromosome=child1_chrom,
                df=df,
                planning_target=planning_target,
                max_expected_time=max_expected_time,
                K=K,
                q=q,
                use_local_search=False,
                apply_local_search=False,
                ls_outer_iterations=ls_outer_iterations,
                ls_inner_iterations=ls_inner_iterations,
                ls_no_improvement_limit=ls_no_improvement_limit,
                ls_initial_temperature=ls_initial_temperature,
                ls_cooling_rate=ls_cooling_rate,
                w_resp=w_resp,
                w_burden=w_burden,
                w_surveys=w_surveys,
                respondents_upper_bound=respondents_upper_bound,
                burden_upper_bound=burden_upper_bound,
                surveys_upper_bound=surveys_upper_bound,
            )

            child2 = decode_and_evaluate_raw(
                chromosome=child2_chrom,
                df=df,
                planning_target=planning_target,
                max_expected_time=max_expected_time,
                K=K,
                q=q,
                use_local_search=False,
                apply_local_search=False,
                ls_outer_iterations=ls_outer_iterations,
                ls_inner_iterations=ls_inner_iterations,
                ls_no_improvement_limit=ls_no_improvement_limit,
                ls_initial_temperature=ls_initial_temperature,
                ls_cooling_rate=ls_cooling_rate,
                w_resp=w_resp,
                w_burden=w_burden,
                w_surveys=w_surveys,
                respondents_upper_bound=respondents_upper_bound,
                burden_upper_bound=burden_upper_bound,
                surveys_upper_bound=surveys_upper_bound,
            )

            offspring.append(child1)
            if len(offspring) < population_size:
                offspring.append(child2)

        combined = population + offspring
        
        assign_weighted_fitness(
        combined,
        w_resp,
        w_burden,
        w_surveys,
        respondents_upper_bound,
        burden_upper_bound,
        surveys_upper_bound,
        )

        combined = sorted(combined, key=lambda ind: ind["fitness"])
        population = combined[:population_size]

        best = population[0]
        
        # Apply local search only to the best solution of this generation
        if use_local_search:
            best_ls = decode_and_evaluate_raw(
                chromosome=best["chromosome"],
                df=df,
                planning_target=planning_target,
                max_expected_time=max_expected_time,
                K=K,
                q=q,
                use_local_search=True,
                apply_local_search=True,
                ls_outer_iterations=ls_outer_iterations,
                ls_inner_iterations=ls_inner_iterations,
                ls_no_improvement_limit=ls_no_improvement_limit,
                ls_initial_temperature=ls_initial_temperature,
                w_resp=w_resp,
                w_burden=w_burden,
                w_surveys=w_surveys,
                respondents_upper_bound=respondents_upper_bound,
                burden_upper_bound=burden_upper_bound,
                surveys_upper_bound=surveys_upper_bound,
            )

            assign_weighted_fitness(
                [best_ls],
                w_resp,
                w_burden,
                w_surveys,
                respondents_upper_bound,
                burden_upper_bound,
                surveys_upper_bound,
            )

            if best_ls["fitness"] < best["fitness"]:
                population[0] = best_ls
                population = sorted(population, key=lambda ind: ind["fitness"])
                best = population[0]

        if best["fitness"] < best_global["fitness"]:
            best_global = best.copy()

        history.append({
            "generation": gen + 1,
            "best_fitness": best["fitness"],
            "best_total_respondents": best["total_respondents"],
            "best_weighted_burden": best["weighted_avg_burden"],
            "best_num_surveys": best["num_surveys"],
            "global_best_fitness": best_global["fitness"],
            "global_best_total_respondents": best_global["total_respondents"],
            "global_best_weighted_burden": best_global["weighted_avg_burden"],
            "global_best_num_surveys": best_global["num_surveys"],
        })

        if verbose and ((gen + 1) % print_every == 0 or gen == 0 or gen == generations - 1):
            print(
                f"[Generation {gen + 1}/{generations}] "
                f"current fitness={best['fitness']:.4f} | "
                f"global best fitness={best_global['fitness']:.4f} | "
                f"global respondents={best_global['total_respondents']} | "
                f"global burden={best_global['weighted_avg_burden']:.2f} | "
                f"global surveys={best_global['num_surveys']}"
            )

    return population, best_global, history


def run_hybrid_greedy_ga_sa_approach(
    df,
    max_expected_time=480,
    K=10,
    q=3,
    planning_target=230,
    population_size=50,
    generations=150,
    crossover_rate=0.9,
    mutation_rate=0.3,
    tournament_size=2,
    weight_respondents=0.5,
    weight_burden=0.3,
    weight_surveys=0.2,
    respondents_upper_bound=9000.0,
    burden_upper_bound=480.0,
    surveys_upper_bound=20.0,
    use_local_search=True,
    ls_outer_iterations=12,
    ls_inner_iterations=5,
    ls_no_improvement_limit=12,
    ls_initial_temperature=8.0,
    ls_cooling_rate=0.97,
    verbose=True,
    print_every=5
):
    total_w = weight_respondents + weight_burden + weight_surveys
    if total_w <= 0:
        raise ValueError("At least one GA weight must be positive.")

    w_resp = weight_respondents / total_w
    w_burden = weight_burden / total_w
    w_surveys = weight_surveys / total_w

    population, best, history = run_hybrid_greedy_ga_sa_optimization(
        df=df,
        population_size=population_size,
        generations=generations,
        crossover_rate=crossover_rate,
        mutation_rate=mutation_rate,
        tournament_size=tournament_size,
        planning_target=planning_target,
        max_expected_time=max_expected_time,
        K=K,
        q=q,
        w_resp=w_resp,
        w_burden=w_burden,
        w_surveys=w_surveys,
        respondents_upper_bound=respondents_upper_bound,
        burden_upper_bound=burden_upper_bound,
        surveys_upper_bound=surveys_upper_bound,
        use_local_search=use_local_search,
        ls_outer_iterations=ls_outer_iterations,
        ls_inner_iterations=ls_inner_iterations,
        ls_no_improvement_limit=ls_no_improvement_limit,
        ls_initial_temperature=ls_initial_temperature,
        ls_cooling_rate=ls_cooling_rate,
        verbose=verbose,
        print_every=print_every
    )

    return {
        "approach": "Model 3: Hybrid Greedy-Seeded Metaheuristic (Greedy + GA + SA Local Search)",
        "surveys": best["surveys"],
        "allocations": best["allocations"],
        "expected_counts": best["expected_counts"],
        "K": K,
        "q": q,
        "history": history,
        "ga_weights": {
            "respondents": w_resp,
            "burden": w_burden,
            "surveys": w_surveys,
        },
        "best_fitness": best["fitness"],
    }