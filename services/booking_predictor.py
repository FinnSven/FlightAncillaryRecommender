"""
Best time to book predictor

Heuristic model based on industry data about when flight prices
are typically lowest for different route types and seasons.

Can be enhanced with real price tracking data later.
"""

from datetime import date, timedelta
from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field

from services.destination import DestinationClassifier, DestinationType


class BookingAdvice(str, Enum):
    BOOK_NOW = "book_now"
    BOOK_SOON = "book_soon"
    WAIT = "wait"
    FLEXIBLE = "flexible"


class BookingPrediction(BaseModel):
    """Prediction about the best time to book a flight."""
    advice: BookingAdvice
    headline: str = Field(..., max_length=100)
    reasoning: str = Field(..., max_length=300)
    confidence: float = Field(..., ge=0.0, le=1.0)
    optimal_booking_window: str
    price_trend: str
    savings_estimate: Optional[str] = None
    day_of_week_tip: Optional[str] = None


# Route type classification
class RouteType(str, Enum):
    DOMESTIC = "domestic"
    SHORT_HAUL = "short_haul"      # Under 4 hours
    MEDIUM_HAUL = "medium_haul"    # 4-8 hours
    LONG_HAUL = "long_haul"        # 8+ hours


# Scandinavian domestic routes
DOMESTIC_PAIRS = {
    ("ARN", "GOT"), ("GOT", "ARN"),
    ("ARN", "MMX"), ("MMX", "ARN"),
    ("ARN", "LLA"), ("LLA", "ARN"),
    ("CPH", "AAL"), ("AAL", "CPH"),
    ("OSL", "BGO"), ("BGO", "OSL"),
    ("OSL", "TRD"), ("TRD", "OSL"),
}

# Approximate flight times for route type classification (minutes)
SHORT_HAUL_MAX = 240   # 4 hours
MEDIUM_HAUL_MAX = 480  # 8 hours


def _classify_route(origin: str, destination: str) -> RouteType:
    """Determine route type for booking advice."""
    if (origin, destination) in DOMESTIC_PAIRS:
        return RouteType.DOMESTIC

    # Use destination classifier for approximate distance
    from services.mock_flights import ROUTE_DATA
    route_key = (origin, destination)
    reverse_key = (destination, origin)

    duration = None
    if route_key in ROUTE_DATA:
        duration = ROUTE_DATA[route_key]["duration"]
    elif reverse_key in ROUTE_DATA:
        duration = ROUTE_DATA[reverse_key]["duration"]

    if duration:
        if duration <= SHORT_HAUL_MAX:
            return RouteType.SHORT_HAUL
        elif duration <= MEDIUM_HAUL_MAX:
            return RouteType.MEDIUM_HAUL
        else:
            return RouteType.LONG_HAUL

    # Default assumption for unknown routes
    return RouteType.SHORT_HAUL


def _is_holiday_period(travel_date: date) -> tuple[bool, str]:
    """Check if the date falls in a peak holiday period."""
    month, day = travel_date.month, travel_date.day

    if (month == 12 and day >= 15) or (month == 1 and day <= 7):
        return True, "Christmas/New Year"
    if month == 7 or (month == 8 and day <= 20):
        return True, "Summer peak"
    if month == 4 and 5 <= day <= 25:
        return True, "Easter"
    if month == 2 and 15 <= day <= 28:
        return True, "Winter school break (Sportlov)"
    if month == 6 and day >= 15:
        return True, "Midsummer/Early summer"
    return False, ""


def _is_business_route(origin: str, destination: str) -> bool:
    """Check if this is a typical business route."""
    business_hubs = {"FRA", "MUC", "LHR", "CDG", "BRU", "CPH", "ARN", "OSL",
                     "HEL", "JFK", "SFO", "SIN", "HKG", "DXB", "ZRH", "AMS"}
    return origin in business_hubs and destination in business_hubs


# Optimal booking windows (days before departure)
BOOKING_WINDOWS = {
    RouteType.DOMESTIC: {"min": 14, "optimal": 30, "max": 60},
    RouteType.SHORT_HAUL: {"min": 30, "optimal": 60, "max": 120},
    RouteType.MEDIUM_HAUL: {"min": 45, "optimal": 90, "max": 150},
    RouteType.LONG_HAUL: {"min": 60, "optimal": 120, "max": 180},
}

# Holiday booking should be earlier
HOLIDAY_EXTRA_DAYS = 30


def predict_booking(
    origin: str,
    destination: str,
    departure_date: date,
    departure_month: Optional[str] = None,
) -> BookingPrediction:
    """
    Predict the best time to book a flight.

    Based on route type, travel date, day of week, and advance purchase.
    """
    origin = origin.upper()
    destination = destination.upper()
    today = date.today()

    days_until = (departure_date - today).days
    route_type = _classify_route(origin, destination)
    is_holiday, holiday_name = _is_holiday_period(departure_date)
    is_business = _is_business_route(origin, destination)

    window = BOOKING_WINDOWS[route_type].copy()
    if is_holiday:
        window["min"] += HOLIDAY_EXTRA_DAYS
        window["optimal"] += HOLIDAY_EXTRA_DAYS
        window["max"] += HOLIDAY_EXTRA_DAYS

    # Day-of-week analysis
    dow = departure_date.weekday()
    day_tip = None
    if dow == 4:  # Friday
        day_tip = "Friday departures are typically 10-15% more expensive. Consider Thursday or Saturday if flexible."
    elif dow in [1, 2]:  # Tuesday/Wednesday
        day_tip = "Tuesday/Wednesday flights are typically the cheapest days to fly."
    elif dow == 6:  # Sunday
        day_tip = "Sunday flights tend to be pricier due to weekend return demand."

    # Generate prediction
    if days_until <= 3:
        return BookingPrediction(
            advice=BookingAdvice.BOOK_NOW,
            headline="Book immediately - last-minute premium",
            reasoning=f"With only {days_until} day(s) until departure, prices are at their highest. "
                      "Last-minute bookings typically cost 50-100% more than optimal timing.",
            confidence=0.9,
            optimal_booking_window="You're past the optimal window",
            price_trend="Prices rising sharply - will not drop",
            savings_estimate=None,
            day_of_week_tip=day_tip,
        )

    if days_until < window["min"]:
        return BookingPrediction(
            advice=BookingAdvice.BOOK_NOW,
            headline="Book now - prices are climbing",
            reasoning=f"For {route_type.value.replace('_', ' ')} flights, prices typically start rising "
                      f"{window['min']} days before departure. You have {days_until} days left."
                      + (f" {holiday_name} period adds extra demand." if is_holiday else ""),
            confidence=0.75,
            optimal_booking_window=f"Ideally {window['optimal']}-{window['min']} days before",
            price_trend="Upward - expect 10-20% increase per week",
            savings_estimate="Book today to avoid 15-25% increase",
            day_of_week_tip=day_tip,
        )

    if window["min"] <= days_until <= window["optimal"]:
        return BookingPrediction(
            advice=BookingAdvice.BOOK_SOON,
            headline="Good time to book - near the sweet spot",
            reasoning=f"You're in the optimal booking window for {route_type.value.replace('_', ' ')} routes. "
                      f"Prices are typically at their lowest {window['optimal']}-{window['min']} days before departure."
                      + (f" Book sooner rather than later - {holiday_name} demand is high." if is_holiday else ""),
            confidence=0.7,
            optimal_booking_window=f"{window['optimal']}-{window['min']} days before (you're at {days_until})",
            price_trend="Stable now, will start rising soon",
            savings_estimate="Current prices are near the best you'll find",
            day_of_week_tip=day_tip,
        )

    if window["optimal"] < days_until <= window["max"]:
        if is_holiday:
            return BookingPrediction(
                advice=BookingAdvice.BOOK_SOON,
                headline=f"Book soon - {holiday_name} fills up fast",
                reasoning=f"For {holiday_name} travel, popular routes sell out early. "
                          f"While prices may dip slightly, availability is the bigger risk.",
                confidence=0.65,
                optimal_booking_window=f"{window['optimal']}-{window['min']} days before (you're at {days_until})",
                price_trend="Stable with occasional dips, but availability shrinking",
                savings_estimate="Might save 5-10% by waiting, but risk losing preferred flights",
                day_of_week_tip=day_tip,
            )
        return BookingPrediction(
            advice=BookingAdvice.WAIT,
            headline="You can wait - prices likely to drop",
            reasoning=f"For {route_type.value.replace('_', ' ')} flights, the sweet spot is typically "
                      f"{window['optimal']}-{window['min']} days before departure. "
                      f"You have {days_until} days - prices may still come down.",
            confidence=0.6,
            optimal_booking_window=f"Best prices expected in {days_until - window['optimal']}-{days_until - window['min']} days",
            price_trend="Likely to decrease before climbing again",
            savings_estimate="Waiting could save 10-15%",
            day_of_week_tip=day_tip,
        )

    # Very far out
    if is_business:
        return BookingPrediction(
            advice=BookingAdvice.FLEXIBLE,
            headline="Business route - prices are relatively stable",
            reasoning=f"Business routes like {origin}-{destination} have steadier pricing. "
                      f"Book when your schedule is confirmed.",
            confidence=0.55,
            optimal_booking_window=f"{window['optimal']}-{window['min']} days before",
            price_trend="Relatively flat pricing on business routes",
            day_of_week_tip=day_tip,
        )

    return BookingPrediction(
        advice=BookingAdvice.WAIT,
        headline="Too early - set a price alert instead",
        reasoning=f"With {days_until} days until departure, it's too early for the best prices. "
                  f"Airlines typically release optimal fares {window['max']}-{window['optimal']} days out. "
                  f"Set a price alert and check back in {days_until - window['max']} days.",
        confidence=0.5,
        optimal_booking_window=f"Check again in {days_until - window['max']}-{days_until - window['optimal']} days",
        price_trend="Will fluctuate but trend downward as optimal window approaches",
        savings_estimate="Waiting could save 15-25% vs booking now",
        day_of_week_tip=day_tip,
    )
