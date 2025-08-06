
def optimize_duration(filtered_combinations: dict, days: int):
    """
    Optimize the duration of travel plans based on filtered combinations.
    """
    optimized_combinations = []

    for combination in filtered_combinations.get("filtered_combinations", []):
        # Simple optimization: Ensure duration matches input days
        # In a real scenario, this could adjust activities or suggest alternatives
        optimized_combination = combination.copy()
        optimized_combination["duration"] = days
        optimized_combination["status"] = "optimized"
        optimized_combinations.append(optimized_combination)

    return {"optimized_combinations": optimized_combinations}