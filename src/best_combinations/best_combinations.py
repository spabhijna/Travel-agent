def get_best_combinations(optimized_combinations: dict):
    """
    Select the best travel combinations based on optimized data.
    """
    combinations = optimized_combinations.get("optimized_combinations", [])

    # Simple ranking: Select combinations with the lowest total cost
    best_combinations = sorted(combinations, key=lambda x: x["total_cost"])[
        :2
    ]  # Top 2 cheapest

    return {"best_combinations": best_combinations}
