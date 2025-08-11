import google.generativeai as genai
from datetime import datetime, timedelta
import json
import asyncio
from dotenv import load_dotenv
import os

GENAI_API_KEY = os.getenv("GENAI_API_KEY")


async def recommend(parsed_input: dict):
    """
    Generate travel recommendations using Gemini AI

    Args:
        parsed_input (dict): Contains destination, departure_date, days, budget
        GNAI_API_KEY (str): Your Gemini API key

    Returns:
        dict: Comprehensive travel recommendations
    """

    # Configure Gemini
    if GENAI_API_KEY:
        genai.configure(api_key=GENAI_API_KEY)

    model = genai.GenerativeModel("gemini-1.5-flash")

    # Extract input data
    destination = parsed_input["destination"]
    departure_date = parsed_input["departure_date"]
    days = parsed_input["days"]
    budget = parsed_input["budget"]

    # Convert date if string
    if isinstance(departure_date, str):
        departure_date_obj = datetime.strptime(departure_date, "%Y-%m-%d")
    else:
        departure_date_obj = departure_date
        departure_date = departure_date.strftime("%Y-%m-%d")

    return_date = departure_date_obj + timedelta(days=days - 1)
    daily_budget = budget / days
    season = _get_season(departure_date_obj.month)

    # Build comprehensive prompt
    prompt = f"""
    You are an expert travel advisor. Generate comprehensive travel recommendations for this trip:

    **Trip Details:**
    - Destination: {destination}
    - Departure: {departure_date} ({season} season)
    - Duration: {days} days
    - Total Budget: ${budget:,.2f}
    - Daily Budget: ${daily_budget:.2f}

    **Generate recommendations in this exact JSON format:**

    {{
        "trip_overview": {{
            "destination": "{destination}",
            "departure_date": "{departure_date}",
            "return_date": "{return_date.strftime("%Y-%m-%d")}",
            "duration": {days},
            "total_budget": {budget},
            "daily_budget": {daily_budget:.2f},
            "season": "{season}",
            "budget_category": "budget/mid-range/luxury"
        }},
        "destination_insights": {{
            "destination_type": "cultural/adventure/beach/urban/nature",
            "climate": "Expected weather during {season}",
            "best_areas": ["area1", "area2", "area3"],
            "cultural_highlights": ["highlight1", "highlight2"],
            "safety_rating": "high/medium/low",
            "unique_experiences": ["experience1", "experience2"],
            "language": "primary language",
            "currency": "local currency"
        }},
        "budget_analysis": {{
            "feasibility": "tight/comfortable/generous",
            "cost_breakdown": {{
                "accommodation": 400,
                "food": 300,
                "activities": 250,
                "transport": 200,
                "miscellaneous": 150
            }},
            "money_saving_tips": ["tip1", "tip2", "tip3"],
            "splurge_recommendations": ["luxury1", "luxury2"]
        }},
        "daily_itinerary": [
            {{
                "day": 1,
                "theme": "Arrival & First Impressions",
                "morning": {{
                    "activity": "Activity description",
                    "location": "Specific location",
                    "cost": 25,
                    "duration": "2 hours"
                }},
                "afternoon": {{
                    "activity": "Activity description",
                    "location": "Specific location", 
                    "cost": 40,
                    "duration": "3 hours"
                }},
                "evening": {{
                    "activity": "Activity description",
                    "location": "Specific location",
                    "cost": 35,
                    "duration": "2 hours"
                }},
                "meals": {{
                    "breakfast": "Recommendation ($15)",
                    "lunch": "Recommendation ($25)",
                    "dinner": "Recommendation ($35)"
                }},
                "daily_total": 175,
                "transportation": "How to get around",
                "tips": "Day-specific advice"
            }}
        ],
        "recommendations": {{
            "accommodation": {{
                "recommended_areas": ["area1", "area2"],
                "property_types": ["hotel", "apartment"],
                "estimated_cost_per_night": 80,
                "booking_tips": "Best booking strategies"
            }},
            "transportation": {{
                "getting_there": {{
                    "best_options": ["flight", "train"],
                    "estimated_cost": 600,
                    "booking_tips": "When to book for best prices"
                }},
                "local_transport": {{
                    "best_methods": ["metro", "taxi", "bus"],
                    "daily_cost": 15,
                    "transport_passes": "Available passes"
                }}
            }},
            "dining": {{
                "must_try_dishes": ["dish1", "dish2", "dish3"],
                "restaurant_types": {{
                    "budget": "Street food, local eateries ($10-20)",
                    "mid_range": "Casual dining ($25-50)",
                    "fine_dining": "Premium restaurants ($60+)"
                }},
                "food_markets": ["market1", "market2"]
            }},
            "attractions": {{
                "must_see": ["attraction1", "attraction2", "attraction3"],
                "hidden_gems": ["gem1", "gem2"],
                "free_activities": ["free1", "free2"],
                "advance_booking": ["attraction requiring booking"]
            }},
            "cultural_etiquette": {{
                "dos": ["do1", "do2", "do3"],
                "donts": ["dont1", "dont2"],
                "tipping_culture": "Tipping expectations",
                "dress_code": "Appropriate clothing"
            }},
            "practical_info": {{
                "essential_apps": ["app1", "app2"],
                "mobile_connectivity": "SIM card or roaming options",
                "emergency_contacts": "Important numbers",
                "health_safety": ["safety tip1", "tip2"]
            }},
            "packing_essentials": {{
                "clothing": ["item1", "item2"],
                "electronics": ["charger", "adapter"],
                "documents": ["passport", "travel insurance"],
                "seasonal_items": ["seasonal1", "seasonal2"]
            }}
        }},
        "confidence_score": 0.9
    }}

    **Important Guidelines:**
    1. Ensure all costs fit within the ${budget} total budget
    2. Create {days} days of detailed itinerary
    3. Consider {season} weather and seasonal activities
    4. Provide specific, actionable recommendations
    5. Include realistic cost estimates
    6. Consider cultural sensitivity and local customs
    7. Return ONLY valid JSON, no additional text
    """

    try:
        # Call Gemini
        response = model.generate_content(prompt)

        # Parse JSON response
        response_text = response.text
        start_idx = response_text.find("{")
        end_idx = response_text.rfind("}") + 1

        if start_idx != -1 and end_idx != -1:
            json_str = response_text[start_idx:end_idx]
            recommendations = json.loads(json_str)
            recommendations["generated_by"] = "Gemini AI"
            return recommendations
        else:
            raise ValueError("No JSON found in response")

    except Exception as e:
        # Fallback recommendations
        return {
            "trip_overview": {
                "destination": destination,
                "departure_date": departure_date,
                "return_date": return_date.strftime("%Y-%m-%d"),
                "duration": days,
                "total_budget": budget,
                "daily_budget": daily_budget,
                "season": season,
                "budget_category": "mid-range" if daily_budget > 50 else "budget",
            },
            "error": f"AI generation failed: {str(e)}",
            "basic_plan": f"Plan a {days}-day trip to {destination} within ${budget}",
            "recommendations": {
                "accommodation": {"message": "Research hotels in city center"},
                "dining": {"message": "Try local cuisine and street food"},
                "attractions": {"message": "Visit popular tourist attractions"},
                "transportation": {"message": "Use public transport or taxis"},
            },
            "generated_by": "Fallback System",
            "confidence_score": 0.3,
        }


def _get_season(month: int) -> str:
    """Determine season based on month"""
    seasons = {
        (12, 1, 2): "winter",
        (3, 4, 5): "spring",
        (6, 7, 8): "summer",
        (9, 10, 11): "fall",
    }

    for months, season in seasons.items():
        if month in months:
            return season
    return "unknown"


# Synchronous wrapper
def recommend_sync(parsed_input: dict, gemini_api_key: str = None):
    """Synchronous version of recommend function"""
    return asyncio.run(recommend(parsed_input, gemini_api_key))
