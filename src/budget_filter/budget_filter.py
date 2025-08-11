def filter_by_budget(options: dict, budget: float):
    """
    Filter travel options based on the user's budget.
    """
    flight_options = options.get("flight_options", [])
    hotel_options = options.get("hotel_options", [])
    activity_options = options.get("activity_options", [])

    filtered_combinations = []

    # Simulate combining one option from each category
    for flight in flight_options:
        for hotel in hotel_options:
            for activity in activity_options:
                total_cost = (
                    flight["price"] + hotel["total_price"] + activity["total_price"]
                )
                if total_cost <= budget:
                    combination = {
                        "flight": flight,
                        "hotel": hotel,
                        "activity": activity,
                        "total_cost": round(total_cost, 2),
                        "currency": "USD",
                    }
                    filtered_combinations.append(combination)

    return {"filtered_combinations": filtered_combinations}
