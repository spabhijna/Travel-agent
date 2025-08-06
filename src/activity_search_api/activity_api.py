import random

def search_activities(pricing_data: dict):
    """
    Simulate activity search based on real-time pricing and recommendations.
    """
    destination = pricing_data["destination"]
    activity_price_per_day = pricing_data["activities"]["price_per_day"]
    days = 5  # Placeholder; to be replaced with dynamic duration from recommendations

    # Simulated activity options
    activity_options = [
        {
            "name": f"Activity_{random.randint(1, 3)} in {destination}",
            "price_per_day": round(activity_price_per_day * random.uniform(0.9, 1.1), 2),
            "total_price": round(activity_price_per_day * days * random.uniform(0.9, 1.1), 2),
            "duration_hours": random.randint(2, 8),
            "location": destination,
            "currency": "USD"
        },
        {
            "name": f"Activity_{random.randint(1, 3)} in {destination}",
            "price_per_day": round(activity_price_per_day * random.uniform(0.9, 1.1), 2),
            "total_price": round(activity_price_per_day * days * random.uniform(0.9, 1.1), 2),
            "duration_hours": random.randint(2, 8),
            "location": destination,
            "currency": "USD"
        }
    ]

    return {"activity_options": activity_options}