Travel Agent

Travel Agent is a Python-based application that allows users to search for hotels, flights, and activities using third-party APIs with a simple CLI interface.

**Features**

- Flight Search via flight_search_api

- Hotel Search via hotel_search_api

- Activity Search via activity_search_api

- Budget Filtering to match user preferences

- Duration Optimization for efficient scheduling

- Real-time Pricing integration

- Recommendation Engine to combine results

- Final Recommendations generated for the user

API integrations

- SerpAPI
- Gemini


Configurable via .env file

⚡ Fast dependency management using uv

🛠 Project Setup
1. Clone the repository
```bash
git clone git@github.com:spabhijna/Travel-agent.git
cd Travel-agent
```

2. Create and activate a virtual environment (using uv)
```bash 
uv venv
source .venv/bin/activate   # Linux / macOS
```

3. Install dependencies
```bash
uv sync
```


4. Setup environment variables
Add valid API keys to .env files in following directory:
- src/activity_search_api
- src/flight_search_api
- src/hotel_search_api

5. Run the project
uv run src/main.py

📂 Project Structure
## 📂 Project Structure

```text
.
├── LICENSE
├── README.md
├── pyproject.toml
├── src
│   ├── activity_search_api
│   │   └── activity_api.py
│   ├── best_combinations
│   │   └── best_combinations.py
│   ├── budget_filter
│   │   └── budget_filter.py
│   ├── duration_optimizer
│   │   └── duration_optimizer.py
│   ├── final_recommendations
│   │   └── final_recommendations.py
│   ├── flight_search_api
│   │   └── flight_api.py
│   ├── hotel_search_api
│   │   └── hotel_api.py
│   ├── input_parser
│   │   └── parser.py
│   ├── main.py
│   ├── real_time_pricing
│   │   └── pricing.py
│   └── recommendation_engine
│       └── engine.py
└── uv.lock
```
Notes

This project uses uv instead of pip for dependency management.


License

This project is licensed under the MIT License – see the LICENSE
 file for details.

