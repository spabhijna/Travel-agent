import os
from serpapi import GoogleSearch
from dotenv import load_dotenv
from src.input_parser.parser import to_icao

load_dotenv()


def search_flights(destination, departure_date, origin="JFK"):
    """
    Fetch real flight offers from SerpApi's Google Flights API and format them.
    """
    try:
        params = {
            "api_key": os.getenv("SERPAPI_API_KEY"),
            "engine": "google_flights",
            "hl": "en",
            "gl": "us",
            "currency": "USD",
            "departure_id": origin,
            "arrival_id": destination,
            "outbound_date": departure_date,
            "adults": 1,
            "type": 2,  # 2 for one-way flights
        }

        search = GoogleSearch(params)
        response = search.get_dict()

        all_flights = response.get("best_flights", []) + response.get(
            "other_flights", []
        )

        flight_options = []
        for flight in all_flights[:2]:  # Limit to 2 results
            if "flights" not in flight or not flight["flights"]:
                continue

            segment = flight[
                "flights"
            ][
                0
            ]  # Taking the first segment for simplicity (assuming non-stop or primary leg)

            airline = segment.get("airline", "Unknown")
            price = round(float(flight.get("price", 0)), 2)
            departure_time = segment.get("departure_airport", {}).get("time", "N/A")
            arrival_time = segment.get("arrival_airport", {}).get("time", "N/A")

            flight_options.append(
                {
                    "airline": airline,
                    "price": price,
                    "departure": departure_time,
                    "arrival": arrival_time,
                    "destination": destination,
                    "currency": "USD",
                }
            )

        return flight_options

    except Exception as error:
        print(f"SerpApi error: {error}")
        return []


# --------------------
# Example Usage
# --------------------
if __name__ == "__main__":
    flights = search_flights(
        destination=to_icao("Paris"),  # Paris Charles de Gaulle Airport
        departure_date="2025-08-15",  # Example date
        origin="JFK",  # New York John F. Kennedy International Airport
    )
    print(flights)
