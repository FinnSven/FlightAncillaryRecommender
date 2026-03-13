# AI Flight Finder - Full Documentation

## What This Is

An AI-powered flight search and travel recommendation API. You type natural language like "cheapest weekend trip somewhere warm" and get back flights, hotel/restaurant/activity recommendations tailored to your trip type, and advice on when to book.

Built as an extension to the existing Flight Ancillary Recommender, adding flight search and intelligent travel recommendations on top of the original ancillary suggestion engine.

## Why It Exists

Three purposes:

1. **Portfolio project** - Demonstrates AI + travel domain expertise for job interviews. Shows natural language processing, context-aware recommendations, and clean API design.

2. **IBE domain knowledge** - Translates Jamie's experience with the IBE (Internet Booking Engine) production system (300+ modules, Amadeus/Sabre/Travelport integrations) into a tangible project that proves understanding of flight search, ancillaries, and booking flows.

3. **Future C# integration** - The Python AI service will eventually connect to a C# flight search module built during the CSharpIBE walkthrough project, demonstrating polyglot architecture.

---

## Architecture

```
User: "family holiday to Barcelona in July, 2 adults 2 kids"
                          |
                    [NLP Parser]
                     Extracts: purpose=family, dest=BCN, month=July, 2a+2c
                          |
                    [Flight Search Client]
                     Backend: mock (now) | C# API (later) | Amadeus (later)
                     Returns: 5-8 flight offers with realistic pricing
                          |
              +-----------+-----------+
              |           |           |
      [Trip Recommender]  |   [Booking Predictor]
       Family hotels,     |    "Book soon - summer
       playgrounds,       |     prices rising"
       beaches,           |
       kid restaurants    |
              |           |
              |   [Ancillary Recommender]
              |    Checked baggage, insurance,
              |    car rental, seat selection
              |           |
              +-----------+-----------+
                          |
                 [Unified Response]
                  Flights + recommendations + booking advice + ancillaries
```

### Key Design Decisions

**Strategy Pattern for Flight Search**: The `FlightSearchClient` uses a pluggable backend. Right now it's `MockFlightBackend` (generates realistic data locally). Later it can be swapped to `CSharpApiBackend` (calls the C# module) or `AmadeusBackend` (calls Amadeus directly) via an environment variable. No code changes needed to switch.

**Curated Profiles as Fallback**: When the AI API is unavailable, the trip recommender falls back to hand-crafted recommendation profiles for 8 trip types (business, family, ski, romantic, adventure, city break, cultural, beach). This means the entire service works without any API keys - crucial for demos and portfolio presentations.

**Trip Purpose Auto-Detection**: If the user doesn't say "business trip" or "family holiday", the system infers it from context:
- Children in the party -> family
- Solo traveler to a business hub (FRA, MUC) -> business
- Destination is a ski resort (INN, GVA) -> ski
- "Somewhere warm" -> beach

---

## API Endpoints

### POST /search (The Main One)

Natural language flight search. This is the unified endpoint that calls everything.

**Request:**
```json
{
  "query": "cheapest weekend trip somewhere warm from Stockholm"
}
```

**Response:** Contains all of these in one response:
- `parsed_intent` - What the NLP understood (purpose, destination, dates, passengers)
- `flights` - Flight offers (price, airline, times, stops)
- `travel_recommendations` - Hotels, restaurants, attractions for that trip type
- `booking_advice` - Whether to book now, wait, or set a price alert
- `ancillary_recommendations` - Relevant add-ons (baggage, insurance, etc.)

### POST /recommendations

Context-aware travel recommendations for a specific destination and trip type.

**Request:**
```json
{
  "destination": "BCN",
  "purpose": "family",
  "adults": 2,
  "children": 2,
  "departure_date": "2026-07-15",
  "duration_days": 7
}
```

**Response:** Hotels, restaurants, attractions, activities, and practical tips tailored to the traveler type.

### GET /booking-advice/{route}

Best time to book prediction.

**Request:** `GET /booking-advice/ARN-BCN?departure_date=2026-08-01`

**Response:**
```json
{
  "advice": "wait",
  "headline": "Too early - set a price alert instead",
  "reasoning": "With 170 days until departure...",
  "optimal_booking_window": "Check again in 50-80 days",
  "price_trend": "Will trend downward as optimal window approaches",
  "savings_estimate": "Waiting could save 15-25%",
  "day_of_week_tip": null
}
```

### POST /flights/search

Structured flight search when you already have specific parameters (no NLP).

### POST /recommend (Existing)

Original ancillary recommendation endpoint. Takes a booking and returns ancillary suggestions.

### GET /ancillary-types (Existing)

Lists all 12 ancillary types with descriptions and price ranges.

---

## How the NLP Parser Works

Two modes:

### 1. AI Mode (Claude API)
Sends the query to Claude with a structured prompt that extracts: origin, destination, dates, passengers, purpose, budget, cabin class, preferences. Returns a `ParsedSearchIntent` with confidence score.

### 2. Fallback Mode (Keyword Matching)
When no AI API is available, uses pattern matching:
- "business/work/meeting" -> business purpose
- "family/kids/children" -> family purpose
- "cheap/cheapest/budget" -> budget level
- "weekend" -> Friday-Sunday dates
- City names -> IATA code lookup (50+ cities mapped)
- "2 adults 3 kids" -> passenger extraction via regex

The fallback has lower confidence (0.3 vs 0.5+) but handles common queries well.

---

## How the Mock Flight Generator Works

Produces realistic-looking flight offers without external API calls.

### Pricing Model
Five factors multiply together:
1. **Base route price**: Real-world approximation per route (ARN-BCN: 120 EUR base)
2. **Season multiplier**: Summer peak 1.4x, Christmas 1.6x, low season 0.85x
3. **Advance purchase**: Last minute 2.0x, 1-3 months out 0.9x, optimal 1.0x
4. **Day of week**: Tuesday/Wednesday 0.95x, Friday 1.15x
5. **Cabin class**: Economy 1.0x, Business 3.5x, First 6.0x

Plus random noise (0.85-1.15x) for variety.

### Route Data
30+ real routes from Scandinavian hubs (ARN, GOT, CPH, OSL) to European destinations. Unknown routes get sensible defaults so any airport pair returns results.

### Flight Generation
- 3-5 direct flights per search
- 1-3 connecting flights (cheaper, via hubs like CPH, FRA, AMS)
- Real airline codes and names (SAS, Norwegian, Ryanair, etc.)
- Realistic departure times (06:15 to 21:30)
- Seat availability warnings

---

## How the Trip Recommender Works

### 8 Traveler Profiles

Each profile defines:
- **Needs**: What matters most (e.g., business: "efficient transport, workspace, connectivity")
- **Recommendations**: 4-6 specific suggestions with category, description, relevance reason, and priority score
- **Tips**: 3-4 practical travel tips

| Profile | Key Recommendations |
|---------|-------------------|
| **Business** | Hotel near business district, car rental with GPS, business lunch restaurants, co-working space |
| **Family** | Family hotel with pool/kitchen, theme parks, beaches/playgrounds, family restaurants, car with child seats |
| **Ski** | Ski-in/ski-out hotel, equipment rental, resort transfer, ski pass |
| **Romantic** | Boutique hotel, fine dining, sunset cruise/wine tasting, couples spa |
| **Adventure** | Hostel/eco-lodge, guided outdoor activities, 4WD rental, comprehensive insurance |
| **City Break** | Central hotel, walking tour, museum passes, food markets, transit pass |
| **Cultural** | Heritage hotel, guided historical tours, traditional cuisine, local customs tips |
| **Beach** | Beachfront hotel, water sports, beachside restaurants, scooter rental, sun protection |

### AI Enhancement
When the AI API is available, the recommender asks for destination-SPECIFIC recommendations (e.g., actual neighborhood names in Barcelona, specific local dishes, real attraction names). The curated profiles are the fallback.

---

## How the Booking Predictor Works

Heuristic model based on industry data:

### Route Classification
- **Domestic** (ARN-GOT): Optimal booking 14-60 days ahead
- **Short-haul** (ARN-BCN): Optimal 30-120 days ahead
- **Medium-haul** (ARN-DXB): Optimal 45-150 days ahead
- **Long-haul** (ARN-JFK): Optimal 60-180 days ahead

### Factors Considered
- Days until departure vs optimal booking window
- Holiday periods (Christmas, summer, Easter, Sportlov)
- Business routes (steadier pricing)
- Day-of-week departure (Tuesday cheapest, Friday most expensive)

### Advice Categories
- **Book now** - Past the optimal window, prices climbing
- **Book soon** - In the sweet spot, near the best prices
- **Wait** - Too early, prices likely to drop
- **Flexible** - Business route, book when schedule confirmed

---

## Project Structure

```
flight-ancillary-recommender/
  main.py                          # FastAPI app, all endpoints
  models/
    booking.py                     # BookingRequest (existing)
    ancillary.py                   # AncillaryRecommendation (existing)
    flight.py                      # FlightSegment, FlightOffer, FlightSearchRequest
    search_query.py                # ParsedSearchIntent, TripPurpose
    travel_recommendation.py       # TravelRecommendation, TripRecommendationResponse
  services/
    recommender.py                 # Ancillary recommender (existing, uses AI)
    destination.py                 # Airport/destination classifier (existing, 80+ airports)
    mock_flights.py                # Mock flight data generator
    nlp_parser.py                  # Natural language query parser
    trip_recommender.py            # Context-aware travel recommendations
    booking_predictor.py           # Best time to book predictor
    flight_search_client.py        # Pluggable flight search backend
  data/                            # (planned) Rich destination profiles
  .env                             # API keys and config
  requirements.txt                 # Python dependencies
```

---

## Running the Service

```bash
cd /Users/jameshussey/Projects/flight-ancillary-recommender
source .venv/bin/activate
python main.py
# -> http://localhost:8000
# -> http://localhost:8000/docs (Swagger UI)
```

Works without any API keys (mock flights + curated recommendations).
With an Anthropic API key in `.env`, gets AI-enhanced NLP parsing and destination-specific recommendations.

---

## Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| `ANTHROPIC_API_KEY` | Claude API for NLP + recommendations | No (fallback works) |
| `FLIGHT_SEARCH_BACKEND` | `mock` or `csharp` | No (defaults to mock) |
| `CSHARP_API_URL` | URL of C# flight search API | No (only if backend=csharp) |
| `API_HOST` | Server host | No (default: 0.0.0.0) |
| `API_PORT` | Server port | No (default: 8000) |
| `DEBUG` | Enable auto-reload | No (default: False) |

---

## Planned Improvements

### Next Session
- [ ] Switch AI integration from Gemini to Anthropic Claude API
- [ ] Expand destination profiles (weather data, seasonal activities)
- [ ] Create demo test scenarios for each trip type

### Later (CSharpIBE Integration)
- [ ] Build C# flight search module (Clean Architecture, Amadeus API)
- [ ] Connect Python service to C# API via FlightSearchClient
- [ ] Add queue-based async processing (CSharpIBE Phase 3 pattern)
- [ ] Docker Compose for one-command startup

### Future Enhancements
- [ ] Real-time price tracking for booking predictor (ML model)
- [ ] Google Places API for real hotel/restaurant suggestions
- [ ] User preferences/history for personalized recommendations
- [ ] Multi-city trip planning
- [ ] React frontend

---

## Interview Talking Points

1. "I built an AI flight search that understands natural language queries and recommends travel services based on traveler context - a solo businessman gets hotel and restaurant suggestions, while a family gets beach and playground recommendations."

2. "The architecture uses the Strategy pattern for flight search backends - mock data for demos, with a pluggable interface ready for Amadeus API or a C# microservice."

3. "I drew on my experience with a 300-module production booking engine to model realistic flight pricing, ancillary services, and the booking flow that real travelers experience."

4. "The system works completely offline with curated fallback profiles, so it's always demo-ready. When AI is available, it generates destination-specific recommendations."
