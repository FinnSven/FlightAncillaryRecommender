"""
Mock flight data generator

Produces realistic-looking flight offers without calling any external API.
Used for standalone development and portfolio demos.

When real APIs are connected (Amadeus/C# service), this becomes the fallback.
"""

import random
import hashlib
from datetime import datetime, timedelta, date, time
from typing import List, Optional

from models.flight import (
    FlightOffer, FlightSegment, FlightSearchRequest,
    FlightSearchResult, CabinClass
)


# Real airline data for realism
AIRLINES = {
    "SK": "SAS Scandinavian Airlines",
    "DY": "Norwegian Air",
    "FR": "Ryanair",
    "W6": "Wizz Air",
    "LH": "Lufthansa",
    "BA": "British Airways",
    "AF": "Air France",
    "KL": "KLM Royal Dutch Airlines",
    "AY": "Finnair",
    "IB": "Iberia",
    "VY": "Vueling",
    "EW": "Eurowings",
    "U2": "easyJet",
    "TK": "Turkish Airlines",
    "LX": "Swiss International",
    "OS": "Austrian Airlines",
    "EK": "Emirates",
    "QR": "Qatar Airways",
    "SQ": "Singapore Airlines",
}

# Route data: (origin, destination) -> typical airlines, base price, flight time minutes
ROUTE_DATA = {
    # Scandinavian hubs to Europe
    ("ARN", "BCN"): {"airlines": ["SK", "VY", "FR", "DY"], "base_price": 120, "duration": 195},
    ("ARN", "LHR"): {"airlines": ["SK", "BA", "DY", "U2"], "base_price": 110, "duration": 150},
    ("ARN", "CDG"): {"airlines": ["SK", "AF", "DY"], "base_price": 115, "duration": 165},
    ("ARN", "FRA"): {"airlines": ["SK", "LH", "DY"], "base_price": 105, "duration": 135},
    ("ARN", "AMS"): {"airlines": ["SK", "KL", "DY"], "base_price": 100, "duration": 130},
    ("ARN", "FCO"): {"airlines": ["SK", "DY", "FR"], "base_price": 130, "duration": 180},
    ("ARN", "AGP"): {"airlines": ["SK", "DY", "FR"], "base_price": 140, "duration": 235},
    ("ARN", "ATH"): {"airlines": ["SK", "DY"], "base_price": 150, "duration": 210},
    ("ARN", "IST"): {"airlines": ["SK", "TK"], "base_price": 160, "duration": 195},
    ("ARN", "CPH"): {"airlines": ["SK", "DY"], "base_price": 55, "duration": 70},
    ("ARN", "OSL"): {"airlines": ["SK", "DY"], "base_price": 60, "duration": 65},
    ("ARN", "HEL"): {"airlines": ["SK", "AY"], "base_price": 65, "duration": 55},
    ("ARN", "BER"): {"airlines": ["SK", "EW", "DY"], "base_price": 85, "duration": 110},
    ("ARN", "MUC"): {"airlines": ["SK", "LH", "DY"], "base_price": 110, "duration": 140},
    ("ARN", "GVA"): {"airlines": ["SK", "LX"], "base_price": 135, "duration": 160},
    ("ARN", "DXB"): {"airlines": ["SK", "EK"], "base_price": 350, "duration": 370},
    ("ARN", "JFK"): {"airlines": ["SK", "DY"], "base_price": 380, "duration": 510},
    ("ARN", "PMI"): {"airlines": ["SK", "DY", "FR"], "base_price": 125, "duration": 210},
    ("ARN", "INN"): {"airlines": ["SK", "OS"], "base_price": 130, "duration": 145},

    # Copenhagen hub
    ("CPH", "BCN"): {"airlines": ["SK", "VY", "DY"], "base_price": 110, "duration": 175},
    ("CPH", "LHR"): {"airlines": ["SK", "BA", "DY"], "base_price": 95, "duration": 115},
    ("CPH", "FRA"): {"airlines": ["SK", "LH"], "base_price": 90, "duration": 95},

    # Oslo hub
    ("OSL", "BCN"): {"airlines": ["SK", "DY", "VY"], "base_price": 125, "duration": 210},
    ("OSL", "LHR"): {"airlines": ["SK", "BA", "DY"], "base_price": 100, "duration": 140},

    # GOT (Gothenburg) - Jamie's home
    ("GOT", "BCN"): {"airlines": ["SK", "DY", "FR"], "base_price": 115, "duration": 185},
    ("GOT", "LHR"): {"airlines": ["SK", "BA"], "base_price": 100, "duration": 130},
    ("GOT", "CPH"): {"airlines": ["SK"], "base_price": 50, "duration": 45},
    ("GOT", "ARN"): {"airlines": ["SK", "DY"], "base_price": 55, "duration": 55},
    ("GOT", "FRA"): {"airlines": ["SK", "LH"], "base_price": 95, "duration": 120},
}

# Cabin class price multipliers
CABIN_MULTIPLIERS = {
    CabinClass.ECONOMY: 1.0,
    CabinClass.PREMIUM_ECONOMY: 1.8,
    CabinClass.BUSINESS: 3.5,
    CabinClass.FIRST: 6.0,
}

# Season multipliers (Northern Hemisphere)
SEASON_MULTIPLIERS = {
    "winter_holiday": 1.6,   # Dec 20 - Jan 5
    "summer_peak": 1.4,      # Jul 1 - Aug 15
    "easter": 1.3,           # Apr 10-25 (approximate)
    "shoulder": 1.0,         # May-Jun, Sep-Oct
    "low": 0.85,             # Nov, Jan 10 - Mar
}

# Day-of-week price adjustments
DOW_ADJUSTMENTS = {
    0: 1.05,   # Monday
    1: 0.95,   # Tuesday (cheapest)
    2: 0.95,   # Wednesday (cheapest)
    3: 1.0,    # Thursday
    4: 1.15,   # Friday (most expensive)
    5: 1.1,    # Saturday
    6: 1.1,    # Sunday
}

# Departure time slots
TIME_SLOTS = [
    time(6, 15), time(7, 30), time(8, 45), time(9, 20),
    time(10, 50), time(12, 15), time(13, 40), time(14, 55),
    time(16, 10), time(17, 30), time(18, 45), time(20, 10),
    time(21, 30),
]

# Connection airports for indirect flights
CONNECTION_HUBS = ["CPH", "FRA", "AMS", "LHR", "MUC", "HEL", "OSL"]


def _get_season_multiplier(dep_date: date) -> float:
    """Determine price multiplier based on travel date."""
    month, day = dep_date.month, dep_date.day

    if (month == 12 and day >= 20) or (month == 1 and day <= 5):
        return SEASON_MULTIPLIERS["winter_holiday"]
    if month == 7 or (month == 8 and day <= 15):
        return SEASON_MULTIPLIERS["summer_peak"]
    if month == 4 and 10 <= day <= 25:
        return SEASON_MULTIPLIERS["easter"]
    if month in [5, 6, 9, 10]:
        return SEASON_MULTIPLIERS["shoulder"]
    return SEASON_MULTIPLIERS["low"]


def _get_advance_multiplier(dep_date: date) -> float:
    """Earlier booking = cheaper. Last minute = expensive."""
    days_ahead = (dep_date - date.today()).days
    if days_ahead <= 3:
        return 2.0
    elif days_ahead <= 7:
        return 1.5
    elif days_ahead <= 14:
        return 1.2
    elif days_ahead <= 30:
        return 1.0
    elif days_ahead <= 90:
        return 0.9
    elif days_ahead <= 180:
        return 0.85
    else:
        return 0.95  # Very far out, slightly higher


def _generate_offer_id(route_key: str, index: int) -> str:
    """Generate a deterministic but realistic-looking offer ID."""
    raw = f"{route_key}-{index}"
    return hashlib.md5(raw.encode()).hexdigest()[:12].upper()


def _build_segment(
    origin: str,
    destination: str,
    dep_date: date,
    dep_time: time,
    duration_minutes: int,
    airline_code: str,
) -> FlightSegment:
    """Build a single flight segment."""
    departure = datetime.combine(dep_date, dep_time)
    arrival = departure + timedelta(minutes=duration_minutes)

    airline_name = AIRLINES.get(airline_code, airline_code)
    flight_num = f"{airline_code}{random.randint(100, 9999)}"

    return FlightSegment(
        departure_airport=origin,
        arrival_airport=destination,
        departure_time=departure,
        arrival_time=arrival,
        airline_code=airline_code,
        airline_name=airline_name,
        flight_number=flight_num,
        duration_minutes=duration_minutes,
    )


def _generate_direct_offer(
    request: FlightSearchRequest,
    route_info: dict,
    index: int,
) -> FlightOffer:
    """Generate a single direct flight offer."""
    airline = random.choice(route_info["airlines"])
    dep_time = random.choice(TIME_SLOTS)
    duration = route_info["duration"] + random.randint(-10, 15)

    # Calculate price
    base = route_info["base_price"]
    season = _get_season_multiplier(request.departure_date)
    advance = _get_advance_multiplier(request.departure_date)
    dow = DOW_ADJUSTMENTS.get(request.departure_date.weekday(), 1.0)
    cabin = CABIN_MULTIPLIERS.get(request.cabin_class, 1.0)
    noise = random.uniform(0.85, 1.15)

    price_per_pax = base * season * advance * dow * cabin * noise
    total_price = price_per_pax * request.total_passengers

    # Build outbound
    outbound = _build_segment(
        request.origin, request.destination,
        request.departure_date, dep_time, duration, airline
    )
    outbound_segments = [outbound]

    # Build return if round trip
    return_segments = []
    return_duration = None
    if request.return_date:
        ret_time = random.choice(TIME_SLOTS)
        ret_duration = duration + random.randint(-10, 10)
        return_seg = _build_segment(
            request.destination, request.origin,
            request.return_date, ret_time, ret_duration, airline
        )
        return_segments = [return_seg]
        return_duration = ret_duration

    route_key = f"{request.origin}-{request.destination}-{request.departure_date}"
    offer_id = _generate_offer_id(route_key, index)

    return FlightOffer(
        offer_id=offer_id,
        outbound_segments=outbound_segments,
        return_segments=return_segments,
        cabin_class=request.cabin_class,
        price_total=round(total_price, 2),
        price_currency="EUR",
        seats_remaining=random.choice([None, 2, 3, 5, 7, 9]),
        is_direct=True,
        total_duration_outbound=duration,
        total_duration_return=return_duration,
    )


def _generate_connecting_offer(
    request: FlightSearchRequest,
    route_info: dict,
    index: int,
) -> FlightOffer:
    """Generate a flight offer with 1 stop (cheaper but slower)."""
    hub = random.choice([h for h in CONNECTION_HUBS
                         if h != request.origin and h != request.destination])

    airline = random.choice(route_info["airlines"])
    dep_time = random.choice(TIME_SLOTS[:8])  # Earlier departures for connections

    # First leg: origin -> hub (roughly half the direct duration)
    leg1_duration = route_info["duration"] // 2 + random.randint(10, 40)
    # Layover: 1-3 hours
    layover = random.randint(60, 180)
    # Second leg: hub -> destination
    leg2_duration = route_info["duration"] // 2 + random.randint(10, 40)

    total_duration = leg1_duration + layover + leg2_duration

    # Connections are 15-30% cheaper than direct
    base = route_info["base_price"] * random.uniform(0.7, 0.85)
    season = _get_season_multiplier(request.departure_date)
    advance = _get_advance_multiplier(request.departure_date)
    cabin = CABIN_MULTIPLIERS.get(request.cabin_class, 1.0)
    noise = random.uniform(0.9, 1.1)

    price_per_pax = base * season * advance * cabin * noise
    total_price = price_per_pax * request.total_passengers

    # Outbound: 2 segments
    seg1_departure = datetime.combine(request.departure_date, dep_time)
    seg1 = _build_segment(
        request.origin, hub, request.departure_date, dep_time, leg1_duration, airline
    )
    seg2_dep_time = (seg1_departure + timedelta(minutes=leg1_duration + layover)).time()
    seg2_date = (seg1_departure + timedelta(minutes=leg1_duration + layover)).date()
    seg2 = _build_segment(
        hub, request.destination, seg2_date, seg2_dep_time, leg2_duration, airline
    )

    outbound_segments = [seg1, seg2]

    # Return segments if round trip
    return_segments = []
    return_duration = None
    if request.return_date:
        ret_time = random.choice(TIME_SLOTS[:8])
        ret_leg1 = leg2_duration + random.randint(-10, 10)
        ret_layover = random.randint(60, 150)
        ret_leg2 = leg1_duration + random.randint(-10, 10)
        return_duration = ret_leg1 + ret_layover + ret_leg2

        ret_seg1 = _build_segment(
            request.destination, hub, request.return_date, ret_time, ret_leg1, airline
        )
        ret_seg2_time = (datetime.combine(request.return_date, ret_time)
                         + timedelta(minutes=ret_leg1 + ret_layover)).time()
        ret_seg2_date = (datetime.combine(request.return_date, ret_time)
                         + timedelta(minutes=ret_leg1 + ret_layover)).date()
        ret_seg2 = _build_segment(
            hub, request.origin, ret_seg2_date, ret_seg2_time, ret_leg2, airline
        )
        return_segments = [ret_seg1, ret_seg2]

    route_key = f"{request.origin}-{request.destination}-{request.departure_date}-conn"
    offer_id = _generate_offer_id(route_key, index)

    return FlightOffer(
        offer_id=offer_id,
        outbound_segments=outbound_segments,
        return_segments=return_segments,
        cabin_class=request.cabin_class,
        price_total=round(total_price, 2),
        price_currency="EUR",
        seats_remaining=random.choice([None, 3, 5, 8]),
        is_direct=False,
        total_duration_outbound=total_duration,
        total_duration_return=return_duration,
    )


def search_flights(request: FlightSearchRequest) -> FlightSearchResult:
    """
    Generate mock flight search results.

    Produces 5-8 offers: mix of direct and connecting flights.
    If the route isn't in ROUTE_DATA, generates generic offers
    so any airport pair returns results (good for demos).
    """
    route_key = (request.origin.upper(), request.destination.upper())
    reverse_key = (request.destination.upper(), request.origin.upper())

    # Look up route data, or generate sensible defaults
    if route_key in ROUTE_DATA:
        route_info = ROUTE_DATA[route_key]
    elif reverse_key in ROUTE_DATA:
        # Use reverse route with slight adjustments
        rev = ROUTE_DATA[reverse_key]
        route_info = {
            "airlines": rev["airlines"],
            "base_price": int(rev["base_price"] * random.uniform(0.9, 1.1)),
            "duration": rev["duration"] + random.randint(-10, 10),
        }
    else:
        # Unknown route: estimate based on generic European flight
        route_info = {
            "airlines": random.sample(list(AIRLINES.keys()), 3),
            "base_price": random.randint(80, 200),
            "duration": random.randint(90, 300),
        }

    # Generate 5-8 offers: mostly direct, some connecting
    offers = []
    num_direct = random.randint(3, 5)
    num_connecting = random.randint(1, 3)

    for i in range(num_direct):
        offers.append(_generate_direct_offer(request, route_info, i))

    for i in range(num_connecting):
        offers.append(_generate_connecting_offer(request, route_info, num_direct + i))

    # Apply max_price filter if set
    if request.max_price:
        offers = [o for o in offers if o.price_total <= request.max_price]

    # Apply max_stops filter if set
    if request.max_stops is not None:
        offers = [o for o in offers if o.stops_outbound <= request.max_stops]

    # Sort by price (cheapest first)
    offers.sort(key=lambda o: o.price_total)

    cheapest = offers[0].price_total if offers else None
    fastest = min((o.total_duration_outbound for o in offers), default=None)

    return FlightSearchResult(
        search_request=request,
        offers=offers,
        total_offers=len(offers),
        cheapest_price=cheapest,
        fastest_duration=fastest,
        data_source="mock",
    )
