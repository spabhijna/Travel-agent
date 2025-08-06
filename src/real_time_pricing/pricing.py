import random

def get_real_time_pricing(recommendation: dict):
    destination = recommendation['destination']
    days = recommendation['days']

    # Simulate pricing, Replace it later with real-time API calls
    pricing_data = {
        "flights": {
            "price": round(random.uniform(200, 1000), 2),
            "currency": "USD"
        },
        "hotels": {
            "price_per_night": round(random.uniform(50, 300), 2),
            "total_price": round(random.uniform(50, 300) * days, 2),
            "currency": "USD"
        },
        "activities": {
            "price_per_day": round(random.uniform(20, 150), 2),
            "total_price": round(random.uniform(20, 150) * days, 2),
            "currency": "USD"
        },
        "destination": destination
    }

    return pricing_data

