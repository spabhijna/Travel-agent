from pydantic import BaseModel, field_validator, ValidationError

class TravelInput(BaseModel):
    destination: str
    days: int
    budget: float

    @field_validator('days')
    @classmethod
    def validate_days(cls, v):
        if v <= 0:
            raise ValueError('Number of days must be greater than zero.')
        return v

    @field_validator('budget')
    @classmethod
    def validate_budget(cls, v):
        if v <= 0:
            raise ValueError('Budget must be greater than zero.')
        return v
def parse_input(user_input):
    if isinstance(user_input, str):
        parts = user_input.split(',')
        if len(parts) != 3:
            raise ValueError("Input must contain destination, days, and budget separated by commas")
        data = {"destination": parts[0].strip(), "days": parts[1].strip(), "budget": parts[2].strip()}
    elif isinstance(user_input, dict):
        data = user_input
    else:
        raise ValueError("Input must be a string or dictionary")

    try:
        return TravelInput(**data)  # This returns a TravelInput object
    except ValidationError as e:
        raise ValueError(f"Invalid input: {e}")

if __name__ == "__main__":
    # Example usage
    try:
        input_data = parse_input("Paris, 5, 1500")
        print(input_data)
    except ValueError as e:
        print(e)

    try:
        input_data = parse_input({"destination": "New York", "days": 7, "budget": 2000})
        print(input_data)
    except ValueError as e:
        print(e)