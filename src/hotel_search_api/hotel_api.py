import os
import json
from serpapi import GoogleSearch
from datetime import datetime, timedelta
from dotenv import load_dotenv


def search_hotels(city, check_in_date, days=5, adults=1):
    """
    Search for hotels in a specified city using SerpAPI.

    Args:
        city (str): The city to search for hotels (e.g., "Paris").
        check_in_date (datetime): The check-in date for the hotel stay.
        days (int): Number of days for the stay (default: 5).
        adults (int): Number of adults (default: 2).

    Returns:
        list: List of hotel dictionaries with name, rating, price_per_night, total_price, and link.
        None: If an error occurs or no hotels are found.
    """
    load_dotenv()

    # Get API key from environment variable
    SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
    if not SERPAPI_API_KEY:
        print("Error: SERPAPI_API_KEY not found in environment variables.")
        return None

    # Define dynamic dates
    check_in_date_str = check_in_date.strftime("%Y-%m-%d")
    check_out_date = (check_in_date + timedelta(days=days)).strftime("%Y-%m-%d")
    print(
        f"Searching for hotels in {city} with check-in date: {check_in_date_str} and check-out date: {check_out_date}\n"
    )

    # Set up search parameters
    params = {
        "engine": "Google_Hotels",
        "q": f"hotels in {city}",
        "check_in_date": check_in_date_str,
        "check_out_date": check_out_date,
        "adults": adults,
        "api_key": SERPAPI_API_KEY,
    }

    try:
        # Perform the search
        search = GoogleSearch(params)
        results = search.get_dict()

        # Check if properties exist in results
        if "properties" in results and results["properties"]:
            hotels = results["properties"]
            hotel_list = []

            print(f"Found {len(hotels)} hotel listings in {city}:\n")

            for hotel in hotels:
                # Extract price per night, handle cases where it's a string with currency
                price_per_night = hotel.get("rate_per_night", {}).get("lowest", "N/A")
                total_price = "N/A"
                if isinstance(price_per_night, str) and price_per_night != "N/A":
                    # Remove currency symbols and convert to float
                    try:
                        price_value = float(
                            "".join(filter(str.isdigit, price_per_night))
                        )
                        total_price = price_value * days
                    except ValueError:
                        total_price = "N/A"

                hotel_info = {
                    "name": hotel.get("name", "N/A"),
                    "rating": hotel.get("overall_rating", "N/A"),
                    "price_per_night": price_per_night,
                    "total_price": total_price,
                    "link": hotel.get("link", "N/A"),
                }
                hotel_list.append(hotel_info)

            return hotel_list

        else:
            print("No hotel properties found in the search results.")
            print(json.dumps(results, indent=2))
            return None

    except Exception as e:
        print(f"An error occurred: {e}")
        return None


# Example usage
if __name__ == "__main__":
    # Example 1: Search for hotels in Paris with default parameters
    print("Example 1: Default search for hotels in Paris")
    paris_hotels = search_hotels(
        "Paris", datetime.now() + timedelta(days=30), days=5, adults=2
    )

    # Example 2: Search for hotels in New York with custom check-in date and 4 adults
    print("\nExample 2: Search for hotels in New York for 4 adults")
    ny_hotels = search_hotels(
        "New York", datetime.now() + timedelta(days=15), days=7, adults=4
    )

    # Example 3: Process the returned hotel list (if available)
    if paris_hotels:
        print("\nExample 3: Filtering hotels in Paris with rating >= 4.0")
        high_rated_hotels = [
            hotel
            for hotel in paris_hotels
            if isinstance(hotel["rating"], float) and hotel["rating"] >= 4.0
        ]
        for hotel in high_rated_hotels:
            print(f"High-rated Hotel: {hotel['name']} (Rating: {hotel['rating']})")
