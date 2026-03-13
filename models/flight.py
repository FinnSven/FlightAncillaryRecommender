"""
Flight search data models

Mirrors the structure of real flight search APIs (Amadeus, Sabre, etc.)
so that swapping from mock data to real APIs requires no model changes.
"""

from datetime import date, datetime, time
from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field


class CabinClass(str, Enum):
    ECONOMY = "economy"
    PREMIUM_ECONOMY = "premium_economy"
    BUSINESS = "business"
    FIRST = "first"


class FlightSegment(BaseModel):
    """
    One leg of a journey (e.g. ARN -> LHR).

    In IBE terms, this maps to a single flight segment within an itinerary.
    A direct flight has 1 segment; a connection has 2+.
    """
    departure_airport: str = Field(..., min_length=3, max_length=3)
    arrival_airport: str = Field(..., min_length=3, max_length=3)
    departure_time: datetime
    arrival_time: datetime
    airline_code: str = Field(..., min_length=2, max_length=3)
    airline_name: str
    flight_number: str
    duration_minutes: int = Field(..., ge=0)
    aircraft_type: Optional[str] = None

    @property
    def duration_display(self) -> str:
        hours = self.duration_minutes // 60
        mins = self.duration_minutes % 60
        return f"{hours}h {mins}m"


class FlightOffer(BaseModel):
    """
    A complete flight offer with price.

    For round trips, contains both outbound and return segments.
    Maps to what Amadeus calls a "flight-offer" in their Shopping API.
    """
    offer_id: str
    outbound_segments: List[FlightSegment]
    return_segments: List[FlightSegment] = Field(default_factory=list)
    cabin_class: CabinClass = CabinClass.ECONOMY
    price_total: float = Field(..., ge=0)
    price_currency: str = "EUR"
    seats_remaining: Optional[int] = None
    is_direct: bool = True
    total_duration_outbound: int = Field(..., ge=0, description="Minutes")
    total_duration_return: Optional[int] = Field(None, ge=0, description="Minutes")

    @property
    def stops_outbound(self) -> int:
        return max(0, len(self.outbound_segments) - 1)

    @property
    def stops_return(self) -> int:
        return max(0, len(self.return_segments) - 1)

    @property
    def price_display(self) -> str:
        return f"{self.price_total:.2f} {self.price_currency}"


class FlightSearchRequest(BaseModel):
    """
    Structured flight search parameters.

    The NLP parser converts natural language into this model.
    The flight search client uses this to query backends.
    """
    origin: str = Field(..., min_length=3, max_length=3)
    destination: str = Field(..., min_length=3, max_length=3)
    departure_date: date
    return_date: Optional[date] = None
    adults: int = Field(default=1, ge=1, le=9)
    children: int = Field(default=0, ge=0, le=8)
    infants: int = Field(default=0, ge=0, le=4)
    cabin_class: CabinClass = CabinClass.ECONOMY
    max_stops: Optional[int] = None
    max_price: Optional[float] = None
    flexible_dates: bool = False

    @property
    def is_round_trip(self) -> bool:
        return self.return_date is not None

    @property
    def total_passengers(self) -> int:
        return self.adults + self.children + self.infants


class FlightSearchResult(BaseModel):
    """
    Collection of flight offers for a search query.

    Includes metadata about the search for display purposes.
    """
    search_request: FlightSearchRequest
    offers: List[FlightOffer] = Field(default_factory=list)
    total_offers: int = 0
    cheapest_price: Optional[float] = None
    fastest_duration: Optional[int] = None
    search_timestamp: datetime = Field(default_factory=datetime.now)
    data_source: str = "mock"

    @property
    def has_results(self) -> bool:
        return len(self.offers) > 0
