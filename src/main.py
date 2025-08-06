from pydantic import BaseModel
from langgraph.graph import StateGraph, END, START
from input_parser.parser import parse_input
from recommendation_engine.engine import recommend
from real_time_pricing.pricing import get_real_time_pricing
from flight_search_api.flight_api import search_flights
from hotel_search_api.hotel_api import search_hotels
from activity_search_api.activity_api import search_activities
from budget_filter.budget_filter import filter_by_budget
from duration_optimizer.duration_optimizer import optimize_duration
from best_combinations.best_combinations import get_best_combinations
from final_recommendations.final_recommendations import get_final_recommendations
from typing import Annotated
from langgraph.channels import AnyValue
from pprint import pprint


# Define the state as a Pydantic BaseModel
class TravelState(BaseModel):
    destination: Annotated[str, AnyValue]
    days: Annotated[int, AnyValue] = 0
    budget: Annotated[float, AnyValue] = 0.0
    recommendations: Annotated[dict, AnyValue] = {}
    pricing_data: Annotated[dict, AnyValue] = {}
    flight_options: Annotated[list, AnyValue] = []
    hotel_options: Annotated[list, AnyValue] = []
    activity_options: Annotated[list, AnyValue] = []
    filtered_combinations: Annotated[list, AnyValue] = []
    optimized_combinations: Annotated[list, AnyValue] = []
    best_combinations: Annotated[list, AnyValue] = []
    final_recommendations: Annotated[list, AnyValue] = []

# Initialize the StateGraph with the TravelState class
workflow = StateGraph(TravelState)

# Define nodes
def parse_input_node(state: TravelState) -> TravelState:
    parsed_data = parse_input({"destination": state.destination, "days": state.days, "budget": state.budget})
    return TravelState(**{**state.model_dump(), **parsed_data.model_dump()})

workflow.add_node("parse_input", parse_input_node)

def recommend_node(state: TravelState) -> TravelState:
    recommendations = recommend(state.model_dump())
    return TravelState(**{**state.model_dump(), "recommendations": recommendations})


workflow.add_node("recommend", recommend_node)

def get_pricing_node(state: TravelState) -> TravelState:
    pricing_data = get_real_time_pricing(state.model_dump())
    return TravelState(**{**state.model_dump(), "pricing_data": pricing_data})

workflow.add_node("get_pricing", get_pricing_node)

def search_flights_node(state: TravelState) -> TravelState:
    flight_options = search_flights(state.pricing_data)["flight_options"]
    return TravelState(**{**state.model_dump(), "flight_options": flight_options})

workflow.add_node("search_flights", search_flights_node)

def search_hotels_node(state: TravelState) -> TravelState:
    hotel_options = search_hotels(state.pricing_data)["hotel_options"]
    return TravelState(**{**state.model_dump(), "hotel_options": hotel_options})

workflow.add_node("search_hotels", search_hotels_node)

def search_activities_node(state: TravelState) -> TravelState:
    activity_options = search_activities(state.pricing_data)["activity_options"]
    return TravelState(**{**state.model_dump(), "activity_options": activity_options})


workflow.add_node("search_activities", search_activities_node)

def filter_budget_node(state: TravelState) -> TravelState:
    filtered = filter_by_budget({
        "flight_options":  state.flight_options,
        "hotel_options":   state.hotel_options,
        "activity_options":state.activity_options
    }, state.budget)["filtered_combinations"]
    return TravelState(**{**state.model_dump(), "filtered_combinations": filtered})

workflow.add_node("filter_budget", filter_budget_node)

def optimize_duration_node(state: TravelState) -> TravelState:
    optimized = optimize_duration(
        state.model_dump(), state.days
    )["optimized_combinations"]
    return TravelState(**{**state.model_dump(), "optimized_combinations": optimized})

workflow.add_node("optimize_duration", optimize_duration_node)

def get_best_combinations_node(state: TravelState) -> TravelState:
    best = get_best_combinations(
        state.model_dump()
    )["best_combinations"]
    return TravelState(**{**state.model_dump(), "best_combinations": best})

workflow.add_node("get_best_combinations", get_best_combinations_node)

def get_final_recommendations_node(state: TravelState) -> TravelState:
    final = get_final_recommendations(
        state.model_dump()
    )["final_recommendations"]
    return TravelState(**{**state.model_dump(), "final_recommendations": final})

workflow.add_node("get_final_recommendations", get_final_recommendations_node)



# Define edges
workflow.add_edge(START, "parse_input")
workflow.add_edge("parse_input", "recommend")
workflow.add_edge("recommend", "get_pricing")
workflow.add_edge("get_pricing",     "search_flights")
workflow.add_edge("search_flights",  "search_hotels")
workflow.add_edge("search_hotels",   "search_activities")
workflow.add_edge("search_activities", "filter_budget")
workflow.add_edge("filter_budget", "optimize_duration")
workflow.add_edge("optimize_duration", "get_best_combinations")
workflow.add_edge("get_best_combinations", "get_final_recommendations")
workflow.add_edge("get_final_recommendations", END)

# Compile the graph
app = workflow.compile()

# Example usage with initial state
if __name__ == "__main__":
    initial_state = TravelState(destination="Paris", days=5, budget=2000000)
    result = app.invoke(initial_state)
    pprint(result)

