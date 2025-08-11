# activities_with_google_genai.py
import os
import json
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

# import the LangChain Google GenAI LLM
from langchain_google_genai import ChatGoogleGenerativeAI

# 1. load .env
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise RuntimeError("Missing GOOGLE_API_KEY in environment (.env?)")

# (Optional) set in os.environ so any underlying SDK picks it up
GOOGLE_API_KEY = os.environ["GOOGLE_API_KEY"]

# 2. create the LLM (model name can be gemini-1.5, gemini-1.5-pro, etc, depending on availability)
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-pro",  # change if you have access to a different model
    temperature=0.2,
    api_key=GOOGLE_API_KEY,  # some installs accept explicit api_key param
)

# 3. strict JSON prompt template
PROMPT = PromptTemplate(
    input_variables=["destination", "days", "n", "traveler_type", "budget_per_day"],
    template="""
SYSTEM:
You are a JSON generator. Output ONLY valid JSON with a single key "activity_options", an array.
Each activity object must have exactly these keys:
  name (string),
  price_per_day (number, USD, two decimals),
  total_price (number, USD, two decimals),
  duration_hours (integer),
  location (string),
  currency (string),
  confidence (0.0-1.0),
  assumptions (string)

USER:
Destination: {destination}
Days: {days}
Return up to {n} activities.
Traveler type: {traveler_type}
Budget per day (optional): {budget_per_day}

Rules:
1) Output must be valid JSON parsable by json.loads().
2) Numeric fields should have at most two decimals.
3) If uncertain, set confidence < 0.6 and explain in assumptions.
""",
)

chain = PROMPT | llm | StrOutputParser()


def get_activity_options(
    destination: str,
    days: int = 1,
    n: int = 2,
    traveler_type: str = "mid-range",
    budget_per_day: float | None = None,
):
    raw = chain.invoke(
        {
            "destination": destination,
            "days": str(days),
            "n": str(n),
            "traveler_type": traveler_type,
            "budget_per_day": "" if budget_per_day is None else str(budget_per_day),
        }
    )

    # robust JSON extraction (strip surrounding text or backticks)
    s = raw.strip()
    try:
        start = s.index("{")
        end = s.rindex("}")
        json_text = s[start : end + 1]
        data = json.loads(json_text)
    except Exception as e:
        raise ValueError(
            f"Failed to parse JSON from model output. Raw:\n{s}\nError: {e}"
        )

    acts = data.get("activity_options")
    if not isinstance(acts, list):
        raise ValueError("Output JSON missing 'activity_options' list.")
    # basic normalization
    for a in acts:
        a["price_per_day"] = round(float(a["price_per_day"]), 2)
        a["total_price"] = round(float(a["total_price"]), 2)
        a["duration_hours"] = int(a["duration_hours"])
        a["confidence"] = float(a["confidence"])
    return acts


# Example usage
if __name__ == "__main__":
    activities = get_activity_options(
        "Bengaluru, India", days=2, n=2, traveler_type="budget"
    )
    print(json.dumps({"activity_options": activities}, indent=2))
