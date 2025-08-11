from pydantic import BaseModel
from langgraph.graph import StateGraph, END, START
from input_parser.parser import parse_input, to_icao
from flight_search_api.flight_api import search_flights
from hotel_search_api.hotel_api import search_hotels
from activity_search_api.activity_api import get_activity_options
from budget_filter.budget_filter import filter_by_budget
from duration_optimizer.duration_optimizer import optimize_duration
from best_combinations.best_combinations import get_best_combinations
from final_recommendations.final_recommendations import get_final_recommendations
from typing import Annotated
from langgraph.channels import AnyValue
from pprint import pprint
from datetime import datetime
import concurrent.futures


# Define the state as a Pydantic BaseModel
class TravelState(BaseModel):
    origin: Annotated[str, AnyValue] = "JFK"
    destination: Annotated[str, AnyValue]
    departure_date: Annotated[str, AnyValue] = ""
    days: Annotated[int, AnyValue] = 0
    budget: Annotated[float, AnyValue] = 0.0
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
    parsed_data = parse_input(
        {
            "origin": state.origin,
            "destination": state.destination,
            "departure_date": state.departure_date,
            "days": state.days,
            "budget": state.budget,
        }
    )
    return TravelState(**{**state.model_dump(), **parsed_data.model_dump()})


workflow.add_node("parse_input", parse_input_node)


def search_flights_task(destination: str, departure_date: str, origin: str) -> list:
    """Threaded flight search task"""
    try:
        return search_flights(to_icao(destination), departure_date, origin)
    except Exception as e:
        print(f"Error searching flights: {e}")
        return []


def search_hotels_task(destination: str, departure_date: str, days: int) -> list:
    """Threaded hotel search task"""
    try:
        return search_hotels(
            destination, datetime.strptime(departure_date, "%Y-%m-%d"), days
        )
    except Exception as e:
        print(f"Error searching hotels: {e}")
        return []


def search_activities_task(destination: str, days: int, budget: float) -> list:
    """Threaded activity search task"""
    try:
        budget_per_day = budget / days if days > 0 else budget
        return get_activity_options(
            destination,
            days,
            n=2,
            traveler_type="mid-range",
            budget_per_day=budget_per_day,
        )
    except Exception as e:
        print(f"Error searching activities: {e}")
        return []


def search_all_concurrent_node(state: TravelState) -> TravelState:
    """
    Concurrent search node that runs flight, hotel, and activity searches in parallel
    """
    # Use ThreadPoolExecutor to run searches concurrently
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        # Submit all search tasks
        flight_future = executor.submit(
            search_flights_task, state.destination, state.departure_date, state.origin
        )

        hotel_future = executor.submit(
            search_hotels_task, state.destination, state.departure_date, state.days
        )

        activity_future = executor.submit(
            search_activities_task, state.destination, state.days, state.budget
        )

        # Wait for all tasks to complete and get results
        try:
            flight_options = flight_future.result(timeout=30)  # 30 second timeout
            hotel_options = hotel_future.result(timeout=30)
            activity_options = activity_future.result(timeout=30)
        except concurrent.futures.TimeoutError:
            print("Warning: Some search operations timed out")
            # Get partial results
            flight_options = flight_future.result() if flight_future.done() else []
            hotel_options = hotel_future.result() if hotel_future.done() else []
            activity_options = (
                activity_future.result() if activity_future.done() else []
            )
        except Exception as e:
            print(f"Error in concurrent search: {e}")
            flight_options = []
            hotel_options = []
            activity_options = []

    # Update state with all results
    return TravelState(
        **{
            **state.model_dump(),
            "flight_options": flight_options,
            "hotel_options": hotel_options,
            "activity_options": activity_options,
        }
    )


# Add the concurrent search node
workflow.add_node("search_all_concurrent", search_all_concurrent_node)


def filter_budget_node(state: TravelState) -> TravelState:
    filtered = filter_by_budget(
        {
            "flight_options": state.flight_options,
            "hotel_options": state.hotel_options,
            "activity_options": state.activity_options,
        },
        state.budget,
    )["filtered_combinations"]
    return TravelState(**{**state.model_dump(), "filtered_combinations": filtered})


workflow.add_node("filter_budget", filter_budget_node)


def optimize_duration_node(state: TravelState) -> TravelState:
    optimized = optimize_duration(state.model_dump(), state.days)[
        "optimized_combinations"
    ]
    return TravelState(**{**state.model_dump(), "optimized_combinations": optimized})


workflow.add_node("optimize_duration", optimize_duration_node)


def get_best_combinations_node(state: TravelState) -> TravelState:
    best = get_best_combinations(state.model_dump())["best_combinations"]
    return TravelState(**{**state.model_dump(), "best_combinations": best})


workflow.add_node("get_best_combinations", get_best_combinations_node)


def get_final_recommendations_node(state: TravelState) -> TravelState:
    final = get_final_recommendations(state.model_dump())["final_recommendations"]
    return TravelState(**{**state.model_dump(), "final_recommendations": final})


workflow.add_node("get_final_recommendations", get_final_recommendations_node)

# Define edges - updated to use the concurrent search node
workflow.add_edge(START, "parse_input")
workflow.add_edge(
    "parse_input", "search_all_concurrent"
)  # Single concurrent search step
workflow.add_edge("search_all_concurrent", "filter_budget")
workflow.add_edge("filter_budget", "optimize_duration")
workflow.add_edge("optimize_duration", "get_best_combinations")
workflow.add_edge("get_best_combinations", "get_final_recommendations")
workflow.add_edge("get_final_recommendations", END)

# Compile the graph
app = workflow.compile()

# Example usage with initial state
if __name__ == "__main__":
    import time

    initial_state = TravelState(
        origin="New York",
        destination="Paris",
        departure_date="2025-08-15",
        days=5,
        budget=20000,
    )

    # Time the execution to see the performance improvement
    start_time = time.time()
    result = app.invoke(initial_state)
    end_time = time.time()

    print(f"Total execution time: {end_time - start_time:.2f} seconds")
    print("\nBest Combinations:")
    pprint(result["best_combinations"])
    print("\nFinal Recommendations:")
    pprint(result["final_recommendations"])
