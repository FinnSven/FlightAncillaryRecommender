"""
AI Flight Finder & Ancillary Recommender API

FastAPI application combining:
- Natural language flight search (new)
- Context-aware travel recommendations (new)
- Best time to book predictions (new)
- AI-powered ancillary recommendations (existing)
"""

import os
from datetime import date
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from typing import List, Optional
from pydantic import BaseModel, Field

from models.booking import BookingRequest
from models.ancillary import AncillaryRecommendation
from models.flight import FlightSearchRequest, FlightSearchResult, CabinClass
from models.search_query import ParsedSearchIntent, TripPurpose
from models.travel_recommendation import TripRecommendationResponse
from services.recommender import AncillaryRecommenderService
from services.flight_search_client import FlightSearchClient
from services.nlp_parser import NLPQueryParser, intent_to_search_request
from services.trip_recommender import TripRecommender
from services.booking_predictor import predict_booking, BookingPrediction

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="AI Flight Finder & Recommender API",
    description=(
        "AI-powered flight search with natural language queries, "
        "context-aware travel recommendations, booking timing advice, "
        "and personalized ancillary recommendations."
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
try:
    recommender_service = AncillaryRecommenderService()
    print("Ancillary recommender: ready")
except Exception as e:
    print(f"Ancillary recommender: not initialized ({e})")
    recommender_service = None

flight_client = FlightSearchClient()
nlp_parser = NLPQueryParser()
trip_recommender = TripRecommender()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "AI Flight Finder & Recommender",
        "status": "healthy",
        "version": "2.0.0",
        "flight_search_backend": flight_client.backend_name,
        "ai_ready": recommender_service is not None,
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "api_key_configured": bool(os.getenv("ANTHROPIC_API_KEY")),
        "recommender_initialized": recommender_service is not None,
        "flight_backend": flight_client.backend_name,
        "model": os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001"),
    }


@app.post("/recommend", response_model=List[AncillaryRecommendation])
def recommend_ancillaries(booking: BookingRequest):
    """
    Generate personalized ancillary recommendations

    Takes a booking request and returns AI-generated ancillary recommendations
    ranked by relevance.

    Args:
        booking: Booking details including travellers, destination, dates

    Returns:
        List of recommended ancillaries with priority scores

    Raises:
        HTTPException: If recommender service is not initialized or API call fails
    """

    # Validate recommender is ready
    if not recommender_service:
        raise HTTPException(
            status_code=503,
            detail="Recommender service not initialized. Check API key configuration."
        )

    try:
        # Generate recommendations
        recommendations = recommender_service.recommend(booking)

        if not recommendations:
            raise HTTPException(
                status_code=500,
                detail="Failed to generate recommendations. Please try again."
            )

        return recommendations

    except ValueError as e:
        # Validation errors
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        # Unexpected errors
        print(f"Error in /recommend endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/ancillary-types")
async def get_ancillary_types():
    """
    Get list of all available ancillary types

    Returns dictionary of ancillary types with descriptions
    """

    from models.ancillary import AncillaryType

    ancillary_info = {
        AncillaryType.CHECKED_BAGGAGE: {
            "name": "Checked Baggage",
            "description": "Additional checked luggage allowance",
            "typical_price_range": "25-60 EUR"
        },
        AncillaryType.SEAT_SELECTION: {
            "name": "Seat Selection",
            "description": "Choose your preferred seat (window, aisle, or extra legroom)",
            "typical_price_range": "10-50 EUR"
        },
        AncillaryType.TRAVEL_INSURANCE: {
            "name": "Travel Insurance",
            "description": "Trip cancellation, medical coverage, and baggage protection",
            "typical_price_range": "15-80 EUR"
        },
        AncillaryType.PRIORITY_BOARDING: {
            "name": "Priority Boarding",
            "description": "Board the aircraft before general boarding",
            "typical_price_range": "8-20 EUR"
        },
        AncillaryType.CAR_RENTAL: {
            "name": "Car Rental",
            "description": "Rental car at your destination",
            "typical_price_range": "30-150 EUR/day"
        },
        AncillaryType.LOUNGE_ACCESS: {
            "name": "Lounge Access",
            "description": "Access to airport lounge with food, drinks, and WiFi",
            "typical_price_range": "25-60 EUR"
        },
        AncillaryType.AIRPORT_TRANSFER: {
            "name": "Airport Transfer",
            "description": "Shuttle or taxi service from airport to hotel",
            "typical_price_range": "20-80 EUR"
        },
        AncillaryType.EXTRA_LEGROOM: {
            "name": "Extra Legroom Seat",
            "description": "Seats with additional legroom for comfort",
            "typical_price_range": "15-60 EUR"
        },
        AncillaryType.MEAL_UPGRADE: {
            "name": "Premium Meal",
            "description": "Upgraded meal service with premium options",
            "typical_price_range": "10-30 EUR"
        },
        AncillaryType.WIFI: {
            "name": "In-Flight WiFi",
            "description": "Internet access during your flight",
            "typical_price_range": "5-15 EUR"
        },
        AncillaryType.FAST_TRACK_SECURITY: {
            "name": "Fast Track Security",
            "description": "Skip the regular security queue",
            "typical_price_range": "5-15 EUR"
        },
        AncillaryType.SPORTS_EQUIPMENT: {
            "name": "Sports Equipment Transport",
            "description": "Additional baggage allowance for sports gear (ski, surf, golf)",
            "typical_price_range": "40-100 EUR"
        },
    }

    return ancillary_info


# ============================================================
# NEW: AI Flight Finder endpoints
# ============================================================


class SearchQuery(BaseModel):
    """Natural language flight search query."""
    query: str = Field(
        ...,
        description="Natural language search, e.g. 'cheapest weekend trip somewhere warm'",
        min_length=3,
        max_length=500,
    )


class UnifiedSearchResponse(BaseModel):
    """Complete search response: flights + recommendations + booking advice."""
    parsed_intent: ParsedSearchIntent
    flights: FlightSearchResult
    travel_recommendations: TripRecommendationResponse
    booking_advice: BookingPrediction
    ancillary_recommendations: List[AncillaryRecommendation] = Field(default_factory=list)


@app.post("/search", response_model=UnifiedSearchResponse)
def search_flights_nlp(search: SearchQuery):
    """
    Natural language flight search.

    Takes a free-text query and returns flights, travel recommendations,
    booking timing advice, and ancillary suggestions - all in one response.

    Examples:
    - "cheapest weekend trip somewhere warm from Stockholm"
    - "business trip to Frankfurt next Monday"
    - "family holiday to Barcelona in July, 2 adults 2 kids"
    - "ski trip from Gothenburg"
    """
    try:
        # Step 1: Parse natural language into structured intent
        intent = nlp_parser.parse(search.query)

        # Step 2: Convert intent to search request
        search_request = intent_to_search_request(intent)

        # Step 3: Search for flights
        flight_results = flight_client.search(search_request)

        # Step 4: Get travel recommendations
        duration = None
        if search_request.return_date and search_request.departure_date:
            duration = (search_request.return_date - search_request.departure_date).days

        travel_recs = trip_recommender.recommend(
            destination_code=search_request.destination,
            purpose=intent.purpose,
            adults=search_request.adults,
            children=search_request.children,
            departure_date=search_request.departure_date,
            duration_days=duration,
        )

        # Step 5: Get booking timing advice
        booking_advice = predict_booking(
            origin=search_request.origin,
            destination=search_request.destination,
            departure_date=search_request.departure_date,
        )

        # Step 6: Get ancillary recommendations (if service available)
        ancillaries = []
        if recommender_service and flight_results.has_results:
            try:
                traveller_ages = (
                    [30] * search_request.adults
                    + [10] * search_request.children
                    + [1] * search_request.infants
                )
                booking_for_ancillaries = BookingRequest(
                    origin=search_request.origin,
                    destination=search_request.destination,
                    departure_date=search_request.departure_date,
                    return_date=search_request.return_date,
                    traveller_count=search_request.total_passengers,
                    traveller_ages=traveller_ages,
                    booking_class=search_request.cabin_class.value,
                    purpose=intent.purpose.value if intent.purpose else None,
                )
                ancillaries = recommender_service.recommend(booking_for_ancillaries)
            except Exception as e:
                print(f"Ancillary recommendation failed: {e}")

        return UnifiedSearchResponse(
            parsed_intent=intent,
            flights=flight_results,
            travel_recommendations=travel_recs,
            booking_advice=booking_advice,
            ancillary_recommendations=ancillaries,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Error in /search: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


class RecommendationRequest(BaseModel):
    """Request for context-aware travel recommendations."""
    destination: str = Field(..., min_length=3, max_length=3, description="IATA airport code")
    purpose: Optional[TripPurpose] = None
    adults: int = Field(default=1, ge=1)
    children: int = Field(default=0, ge=0)
    departure_date: Optional[date] = None
    duration_days: Optional[int] = None


@app.post("/recommendations", response_model=TripRecommendationResponse)
def get_travel_recommendations(request: RecommendationRequest):
    """
    Get context-aware travel recommendations.

    Returns hotels, restaurants, attractions, and tips based on
    destination, trip purpose, and traveler composition.

    Examples:
    - Business traveler to FRA -> hotels near business district, restaurants with WiFi
    - Family to BCN -> family hotels, beaches, playgrounds, theme parks
    - Couple to VIE -> boutique hotels, fine dining, concert halls
    """
    try:
        return trip_recommender.recommend(
            destination_code=request.destination,
            purpose=request.purpose,
            adults=request.adults,
            children=request.children,
            departure_date=request.departure_date,
            duration_days=request.duration_days,
        )
    except Exception as e:
        print(f"Error in /recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/booking-advice/{route}", response_model=BookingPrediction)
def get_booking_advice(
    route: str,
    departure_date: date = Query(..., description="Travel date (YYYY-MM-DD)"),
):
    """
    Get advice on the best time to book a flight.

    Route format: ORIGIN-DESTINATION (e.g., ARN-BCN)

    Returns whether to book now, wait, or set a price alert,
    with reasoning based on route type, season, and advance purchase data.
    """
    parts = route.upper().split("-")
    if len(parts) != 2 or len(parts[0]) != 3 or len(parts[1]) != 3:
        raise HTTPException(
            status_code=400,
            detail="Route must be in format ORIGIN-DESTINATION (e.g., ARN-BCN)"
        )

    origin, destination = parts
    try:
        return predict_booking(origin, destination, departure_date)
    except Exception as e:
        print(f"Error in /booking-advice: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/flights/search", response_model=FlightSearchResult)
def search_flights_structured(request: FlightSearchRequest):
    """
    Structured flight search (no NLP).

    For when you already have specific search parameters.
    Uses the configured backend (mock data or C# API).
    """
    try:
        return flight_client.search(request)
    except Exception as e:
        print(f"Error in /flights/search: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================

if __name__ == "__main__":
    import uvicorn

    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    debug = os.getenv("DEBUG", "True") == "True"

    print()
    print("=" * 70)
    print("  AI Flight Finder & Recommender API")
    print("=" * 70)
    print(f"  Server: http://{host}:{port}")
    print(f"  Docs: http://{host}:{port}/docs")
    print(f"  Debug Mode: {debug}")
    print(f"  Flight Backend: {flight_client.backend_name}")
    if recommender_service:
        print(f"  AI Model: {recommender_service.model_name}")
        print("  Ancillary Recommender: Ready")
    else:
        print("  Ancillary Recommender: Not initialized (check .env)")
    print("=" * 70)
    print()

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug
    )