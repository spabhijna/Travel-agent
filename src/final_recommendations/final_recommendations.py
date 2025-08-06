from typing import Dict

def get_final_recommendations(best_combinations: Dict):
    """
    Format the best combinations into final travel recommendations.
    """
    combinations = best_combinations.get("best_combinations", [])
    final_recommendations = []

    for idx, combination in enumerate(combinations, 1):
        recommendation = {
            "recommendation_id": idx,
            "destination": combination["flight"]["destination"],
            "itinerary": {
                "flight": f"{combination['flight']['airline']} - ${combination['flight']['price']} "
                          f"({combination['flight']['departure']} to {combination['flight']['arrival']})",
                "hotel": f"{combination['hotel']['name']} - ${combination['hotel']['total_price']} "
                         f"for {combination['duration']} days",
                "activity": f"{combination['activity']['name']} - ${combination['activity']['total_price']} "
                           f"for {combination['duration']} days",
            },
            "total_cost": f"${combination['total_cost']}",
            "duration": f"{combination['duration']} days",
            "currency": "USD"
        }
        final_recommendations.append(recommendation)

    return {"final_recommendations": final_recommendations}