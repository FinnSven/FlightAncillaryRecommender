"""
Search query models for natural language parsing

Represents the structured intent extracted from a natural language query.
The NLP parser converts free text into this model, which then gets
converted into a FlightSearchRequest for the search backend.
"""

from datetime import date
from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field


class TripPurpose(str, Enum):
    BUSINESS = "business"
    FAMILY = "family"
    ROMANTIC = "romantic"
    ADVENTURE = "adventure"
    SKI = "ski"
    BEACH = "beach"
    CITY_BREAK = "city_break"
    CULTURAL = "cultural"
    LEISURE = "leisure"


class BudgetLevel(str, Enum):
    BUDGET = "budget"
    MODERATE = "moderate"
    PREMIUM = "premium"
    ANY = "any"


class DateFlexibility(str, Enum):
    EXACT = "exact"
    FLEXIBLE_1_DAY = "flexible_1_day"
    FLEXIBLE_3_DAYS = "flexible_3_days"
    FLEXIBLE_WEEK = "flexible_week"
    ANYTIME = "anytime"


class ParsedSearchIntent(BaseModel):
    """
    Structured search intent extracted from natural language.

    Examples of what maps to what:
    - "cheapest weekend trip somewhere warm" ->
        budget=budget, duration_type=weekend, climate=warm, destination_flexible=True
    - "business trip to Frankfurt next Monday" ->
        purpose=business, destination=FRA, departure_date=next monday
    - "family holiday to Spain in July, 2 adults 2 kids" ->
        purpose=family, region=spain, month=july, adults=2, children=2
    """
    # Origin (often defaults to user's home airport)
    origin: Optional[str] = Field(None, description="IATA code or city name")
    origin_iata: Optional[str] = Field(None, description="Resolved IATA code")

    # Destination
    destination: Optional[str] = Field(None, description="IATA code, city, country, or region")
    destination_iata: Optional[str] = Field(None, description="Resolved IATA code")
    destination_flexible: bool = Field(default=False, description="User open to suggestions")
    preferred_climate: Optional[str] = Field(None, description="warm, cold, mild, tropical")
    preferred_region: Optional[str] = Field(None, description="europe, asia, americas, etc.")

    # Dates
    departure_date: Optional[date] = None
    return_date: Optional[date] = None
    month: Optional[str] = Field(None, description="Preferred travel month")
    duration_type: Optional[str] = Field(None, description="weekend, week, long_weekend, day_trip")
    duration_days: Optional[int] = None
    date_flexibility: DateFlexibility = DateFlexibility.EXACT

    # Passengers
    adults: int = Field(default=1, ge=1)
    children: int = Field(default=0, ge=0)
    infants: int = Field(default=0, ge=0)

    # Trip context
    purpose: Optional[TripPurpose] = None
    budget: BudgetLevel = BudgetLevel.ANY
    max_price: Optional[float] = None
    cabin_class: Optional[str] = None

    # Preferences
    direct_only: bool = False
    specific_airline: Optional[str] = None

    # Raw query for reference
    raw_query: str = ""

    # Confidence that the parse is correct (0-1)
    parse_confidence: float = Field(default=0.0, ge=0.0, le=1.0)

    @property
    def has_specific_destination(self) -> bool:
        return self.destination_iata is not None

    @property
    def has_dates(self) -> bool:
        return self.departure_date is not None

    @property
    def total_passengers(self) -> int:
        return self.adults + self.children + self.infants
