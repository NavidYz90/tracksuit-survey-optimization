from models import compute_expected_burden

def print_plan_summary(result, q=3):
    print("\n" + "=" * 80)
    print(f"Approach: {result['approach']}")
    print("=" * 80)
    
    if "ga_weights" in result:
        print(
            "GA weights -> "
            f"respondents: {result['ga_weights']['respondents']:.3f}, "
            f"burden: {result['ga_weights']['burden']:.3f}, "
            f"surveys: {result['ga_weights']['surveys']:.3f}"
        )
        print(f"Best scalar fitness: {result['best_fitness']:.4f}")

    total_respondents = 0

    for item in result["allocations"]:
        survey_id = item["survey_id"]
        survey = item["categories"]
        respondents = item["respondents_assigned"]
        burden = compute_expected_burden(survey, q=q)
        category_names = ", ".join(cat["category_name"] for cat in survey)

        print(f"\nSurvey {survey_id}")
        print(f"  Respondents assigned : {respondents}")
        print(f"  Categories           : {len(survey)}")
        print(f"  Expected burden      : {burden:.2f} sec")
        print(f"  Category names       : {category_names}")

        total_respondents += respondents

    print("\n" + "-" * 80)
    print(f"Total respondents used: {total_respondents}")
    print("-" * 80)

def print_validation_summary(summary):
    print("\nValidation Summary")
    print("-" * 80)
    print(f"Success rate (all categories reached target): {summary['success_rate']:.3f}")
    print(f"Mean simulated average respondent time      : {summary['mean_avg_time']:.2f} sec")
    print(f"Max simulated average respondent time       : {summary['max_avg_time']:.2f} sec")
    print("-" * 80)