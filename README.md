# Travel Planner Agentic System

A modular AI-powered travel planner built with `LangGraph`, `LangChain`, `Gemini`, `SerpAPI`, and `Streamlit`.

It generates:
- flight suggestions
- hotel suggestions
- dynamic trip expense estimation (INR)
- day-wise itinerary
- direct booking handoff links
- persistent SQLite memory for repeated queries

## 1. What This Project Does

Given one user travel request, the system runs a multi-step agent workflow and returns a complete plan:

1. Extracts trip details (cities, IATA codes, dates, budget type).
2. Finds and summarizes hotel options.
3. Finds and summarizes flight options.
4. Estimates total cost dynamically using live Google/SerpAPI cost signals.
5. Generates a full itinerary.
6. Produces direct booking links and assisted booking handoff.

The frontend is a polished light-theme Streamlit app with structured selectors and tabbed results.

## 2. Tech Stack

- Python 3.12+
- Streamlit
- LangGraph
- LangChain Core
- langchain-google-genai (Gemini LLM)
- SerpAPI Python client
- Pydantic
- python-dotenv

Dependencies are listed in [requirements.txt](C:/Users/yagna/Travel_Planner/requirements.txt).

## 3. Project Structure

```text
Travel_Planner/
  backend/
    app.py
    config/
      settings.py
    models/
      state.py
      trip_details.py
    services/
      llm.py
      booking_links.py
      expense_estimator.py
      memory_store.py
    tools/
      travel_tools.py
      expense_tools.py
      itinerary_tools.py
      booking_tools.py
    nodes/
      detail.py
      hotel.py
      flight.py
      expense.py
      itinerary.py
      booking.py
    workflow/
      graph.py
  frontend/
    app.py
    components/
      theme.py
      header.py
      query_form.py
      results.py
    config/
      ui.py
    services/
      planner_service.py
    state/
      session.py
  streamlit_app.py
  main.py
  data/
    travel_memory.db
  .env
  requirements.txt
```

## 4. Agent Workflow Analysis

The workflow is defined in [graph.py](C:/Users/yagna/Travel_Planner/backend/workflow/graph.py) as:

`START -> detail -> hotel -> flight -> expense -> itinerary -> booking -> END`

### 4.1 `detail` node

File: [detail.py](C:/Users/yagna/Travel_Planner/backend/nodes/detail.py)  
Purpose:
- Uses Gemini structured output (`TripDetails`) to parse:
  - departure city
  - arrival city
  - departure IATA
  - arrival IATA
  - outbound date
  - return date
  - budget type

Validation:
- IATA codes must be uppercase and length 3.

### 4.2 `hotel` node

File: [hotel.py](C:/Users/yagna/Travel_Planner/backend/nodes/hotel.py)  
Purpose:
- Calls `hotel_tool` to summarize best hotel options.
- Builds hotel booking links using:
  - city
  - budget type
  - check-in/check-out
  - inferred traveler count

### 4.3 `flight` node

File: [flight.py](C:/Users/yagna/Travel_Planner/backend/nodes/flight.py)  
Purpose:
- Calls `flight_tool` for flight recommendation.
- Builds flight booking links, including direct route links when dates are valid ISO format.

### 4.4 `expense` node

File: [expense.py](C:/Users/yagna/Travel_Planner/backend/nodes/expense.py)  
Purpose:
- Calls `trip_expense_tool`.
- Produces dynamic INR estimate:
  - category breakdown
  - subtotal
  - contingency
  - estimated total
  - assumptions/source notes

### 4.5 `itinerary` node

File: [itinerary.py](C:/Users/yagna/Travel_Planner/backend/nodes/itinerary.py)  
Purpose:
- Uses LLM to generate complete day-wise itinerary from:
  - parsed trip details
  - hotel/flight suggestions
  - estimated budget

### 4.6 `booking` node

File: [booking.py](C:/Users/yagna/Travel_Planner/backend/nodes/booking.py)  
Purpose:
- Chooses best direct booking link for hotel and flight.
- Returns message + two primary booking URLs.

## 5. State Contract Analysis

State is defined in [state.py](C:/Users/yagna/Travel_Planner/backend/models/state.py).

Key groups:
- Input and parsed trip details:
  - `query`, `departure_city`, `arrive_city`, `departure_city_code`, `arrive_city_code`, `outbound_date`, `return_date`, `budget_type`
- Recommendation outputs:
  - `hotel_suggestion`, `flight_suggestion`
- Booking link outputs:
  - `hotel_booking_links`, `flight_booking_links`
  - `direct_hotel_booking_link`, `direct_flight_booking_link`, `booking_agent_message`
- Expense outputs:
  - `traveler_count`, `trip_days`
  - `expense_breakdown`, `subtotal_expense_inr`, `contingency_expense_inr`, `estimated_total_expense_inr`, `expense_assumptions`
- Itinerary output:
  - `itinerary_plan`

## 6. Dynamic Expense Estimation Analysis

Core file: [expense_estimator.py](C:/Users/yagna/Travel_Planner/backend/services/expense_estimator.py)

How it works:

1. Reads trip context:
   - traveler count from query
   - trip duration from dates
2. Collects live cost signals via SerpAPI from:
   - Google Flights engine
   - Google search (hotel, food, local transport, activities, misc, insurance, visa)
3. Extracts INR-like values from nested response JSON.
4. Filters unrealistic ranges per category.
5. Chooses representative price (min/median by category).
6. Calculates totals by travelers x days/nights.
7. Adds 10% contingency.
8. Returns assumptions including source strings for traceability.

Important:
- If a category has no direct value, estimator derives it from other dynamic values found in the same run (not static profiles).
- Results are still estimates and may vary from final checkout values.

## 7. Booking Link and Handoff Analysis

Core files:
- [booking_links.py](C:/Users/yagna/Travel_Planner/backend/services/booking_links.py)
- [booking_tools.py](C:/Users/yagna/Travel_Planner/backend/tools/booking_tools.py)

Capabilities:
- Creates provider links with route/date params.
- Supports:
  - Google Flights direct route links
  - Skyscanner direct route links
  - MakeMyTrip direct route links
  - Booking.com with check-in/checkout and adults
  - Google Hotels / Hotels.com / MakeMyTrip Hotels links
- Selects primary "direct booking" links based on budget type.

Security/automation note:
- This system performs booking handoff.
- Payment and OTP are user-controlled on provider websites.
- Fully automated checkout is not implemented (site/API/captcha/session constraints).

## 8. Frontend UI/UX Analysis

Core files:
- [app.py](C:/Users/yagna/Travel_Planner/frontend/app.py)
- [theme.py](C:/Users/yagna/Travel_Planner/frontend/components/theme.py)
- [query_form.py](C:/Users/yagna/Travel_Planner/frontend/components/query_form.py)
- [results.py](C:/Users/yagna/Travel_Planner/frontend/components/results.py)

UI behavior:
- Structured form:
  - departure city
  - arrival city
  - travelers selectbox
  - budget selectbox
  - outbound date / return date
  - free-form notes
- Query is enriched with structured details before backend call.
- Result screen uses tabs:
  - Recommendations
  - Budget
  - Itinerary
  - Booking
- Snapshot displays `Estimated Budget` (from estimator) instead of budget type.
- Includes "Start Assisted Booking" button to open booking pages in browser.

Theme:
- Light theme with custom CSS.
- High-contrast black text for readability.

## 9. Setup Instructions

### 9.1 Create and activate virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

### 9.2 Install dependencies

```powershell
pip install -r requirements.txt
```

### 9.3 Configure environment variables

Create `.env` in project root:

```env
SERP_API_KEY=your_serpapi_key
GOOGLE_API_KEY=your_gemini_api_key
```

Notes:
- `GEMINI_API_KEY` is also supported.
- If both are present, `GEMINI_API_KEY` takes precedence.

## 10. Memory (SQLite Cache)

Core files:
- [memory_store.py](C:/Users/yagna/Travel_Planner/backend/services/memory_store.py)
- [app.py](C:/Users/yagna/Travel_Planner/backend/app.py)

How it works:
1. Incoming query is normalized (trim + lowercase + whitespace collapse).
2. A SHA-256 cache key is generated.
3. On repeat query:
   - cached response is returned directly from SQLite (`data/travel_memory.db`)
   - `memory_hit=True` is added to response
4. On cache miss:
   - full workflow executes
   - final response is persisted in SQLite for future reuse

UI behavior:
- Streamlit shows an info message when result is returned from cache.

Why this helps:
- lower latency
- reduced LLM/SerpAPI usage
- consistent response for same query

## 11. Run the Application

### Streamlit UI (recommended)

```powershell
streamlit run streamlit_app.py
```

### CLI mode

```powershell
python main.py
```

## 12. Example Query

```text
I want to travel from Ahmedabad to Goa for 2 people from 2026-04-30 to 2026-05-04 with a mid-range budget.
Prefer beaches and local seafood.
```

## 13. Common Issues and Fixes

1. `Missing environment variable ...`
   - Check `.env` exists at project root and keys are valid.

2. `ModuleNotFoundError`
   - Activate `.venv` and reinstall requirements.

3. Booking provider page not found
   - Provider URL formats change over time. Update builders in [booking_links.py](C:/Users/yagna/Travel_Planner/backend/services/booking_links.py).

4. Slow response
   - Expense estimation runs multiple live searches and can take time.

5. Assisted booking button does not open tabs
   - `webbrowser` opening works reliably for local desktop execution.
   - In remote/server deployments, browser opening behavior may differ.

## 14. Current Limitations

1. No formal automated test suite yet.
2. LLM output quality depends on input clarity.
3. Cost estimates rely on scraped/public signals and can drift.
4. Direct payment/OTP automation is intentionally not handled.

## 15. Suggested Next Improvements

1. Add cache TTL controls and manual cache invalidation endpoint.
2. Add provider-specific adapters for stronger booking deep links.
3. Add retry and timeout strategy around all external calls.
4. Add pytest suite for tools/nodes/state schema validation.
5. Add structured logging and observability for each node.

---



