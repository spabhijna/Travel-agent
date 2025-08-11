import airportsdata
from pydantic import BaseModel, field_validator, ValidationError

# Load ICAO airports
icao_airports = airportsdata.load("ICAO")

# Priority city → ICAO mapping for famous cities
priority_airports = {
    "PARIS": "CDG",  # Charles de Gaulle
    "NEW YORK": "JFK",  # JFK International
    "TOKYO": "RJTT",  # Haneda
    "MUMBAI": "VABB",  # Chhatrapati Shivaji
    "DELHI": "VIDP",  # Indira Gandhi
    "LONDON": "EGLL",  # Heathrow
}


def to_icao(code_or_city: str) -> str:
    """Convert city name or ICAO code to standardized ICAO 4-letter code."""
    code_or_city = code_or_city.strip().upper()

    # Priority mapping check
    if code_or_city in priority_airports:
        return priority_airports[code_or_city]

    # If already ICAO
    if code_or_city in icao_airports:
        return code_or_city

    # Exact city match
    exact_matches = [
        icao
        for icao, data in icao_airports.items()
        if data["city"] and data["city"].upper() == code_or_city
    ]
    if exact_matches:
        return exact_matches[0]

    # Partial match by city or airport name
    partial_matches = [
        icao
        for icao, data in icao_airports.items()
        if (data["name"] and code_or_city in data["name"].upper())
        or (data["city"] and code_or_city in data["city"].upper())
    ]
    if partial_matches:
        return partial_matches[0]

    raise ValueError(f"No ICAO code found for '{code_or_city}'")


class TravelInput(BaseModel):
    origin: str
    destination: str
    days: int
    departure_date: str | None = None
    budget: float

    @field_validator("days")
    @classmethod
    def validate_days(cls, v):
        if not isinstance(v, int) or v <= 0:
            raise ValueError("Number of days must be a positive integer.")
        return v

    @field_validator("departure_date")
    @classmethod
    def validate_departure_date(cls, v):
        if v:
            from datetime import datetime

            datetime.strptime(v, "%Y-%m-%d")
        return v

    @field_validator("budget")
    @classmethod
    def validate_budget(cls, v):
        if not isinstance(v, (int, float)) or v <= 0:
            raise ValueError("Budget must be a positive number.")
        return float(v)


def parse_input(user_input):
    """Parses and validates travel input, converting origin/destination to ICAO."""
    if isinstance(user_input, str):
        parts = user_input.split(",")
        if len(parts) != 5:
            raise ValueError(
                "Input must contain origin, destination, days, departure_date, and budget separated by commas."
            )
        data = {
            "origin": to_icao(parts[0]),
            "destination": parts[1],
            "days": int(parts[2].strip()),
            "departure_date": parts[3].strip() or None,
            "budget": float(parts[4].strip()),
        }
    elif isinstance(user_input, dict):
        data = {
            "origin": to_icao(user_input["origin"]),
            "destination": user_input["destination"],
            "days": user_input["days"],
            "departure_date": user_input.get("departure_date"),
            "budget": user_input["budget"],
        }
    else:
        raise ValueError("Input must be a string or dictionary.")

    try:
        return TravelInput(**data)
    except ValidationError as e:
        raise ValueError(f"Invalid input: {e}")


if __name__ == "__main__":
    print(parse_input("Mumbai, Paris, 5, 2025-08-15, 1500"))
    print(
        parse_input(
            {
                "origin": "Tokyo",
                "destination": "New York",
                "departure_date": "2025-08-15",
                "days": 7,
                "budget": 2000,
            }
        )
    )
