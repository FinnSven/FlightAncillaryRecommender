"""
Natural language query parser for flight search

Uses Anthropic Claude to extract structured search intent from free-text queries.
No custom NLP model needed - the LLM handles the variety of phrasings.

Examples:
  "cheapest weekend trip somewhere warm" -> budget, weekend, warm destination
  "business trip to Frankfurt next Monday" -> business, FRA, specific date
  "family holiday to Spain in July" -> family, Spain region, July
"""

import os
import json
import requests
from datetime import date, timedelta
from typing import Optional

from dotenv import load_dotenv

from models.search_query import (
    ParsedSearchIntent, TripPurpose, BudgetLevel, DateFlexibility
)
from models.flight import FlightSearchRequest, CabinClass
from services.destination import DestinationClassifier

load_dotenv()

# Default origin when user doesn't specify
DEFAULT_ORIGIN = "ARN"  # Stockholm Arlanda

# City name to IATA code mapping for common destinations
CITY_TO_IATA = {
    "stockholm": "ARN", "gothenburg": "GOT", "malmo": "MMX",
    "copenhagen": "CPH", "oslo": "OSL", "helsinki": "HEL",
    "london": "LHR", "paris": "CDG", "amsterdam": "AMS",
    "berlin": "BER", "frankfurt": "FRA", "munich": "MUC",
    "rome": "FCO", "milan": "MXP", "barcelona": "BCN",
    "madrid": "MAD", "lisbon": "LIS", "athens": "ATH",
    "istanbul": "IST", "dubai": "DXB", "new york": "JFK",
    "bangkok": "BKK", "singapore": "SIN", "tokyo": "NRT",
    "zurich": "ZRH", "geneva": "GVA", "vienna": "VIE",
    "prague": "PRG", "budapest": "BUD", "dublin": "DUB",
    "edinburgh": "EDI", "malaga": "AGP", "alicante": "ALC",
    "palma": "PMI", "ibiza": "IBZ", "faro": "FAO",
    "crete": "HER", "rhodes": "RHO", "cancun": "CUN",
    "bali": "DPS", "reykjavik": "KEF", "cape town": "CPT",
    "innsbruck": "INN", "salzburg": "SZG", "nice": "NCE",
    "bergen": "BGO", "tromso": "TRO", "san francisco": "SFO",
    # Swedish names
    "göteborg": "GOT", "malmö": "MMX", "köpenhamn": "CPH",
    "bryssel": "BRU", "barcelona": "BCN",
}

# Warm destination airports for "somewhere warm" queries
WARM_DESTINATIONS = ["BCN", "AGP", "PMI", "ALC", "FAO", "HER", "RHO",
                     "IBZ", "ATH", "IST", "DXB", "BKK", "CUN", "DPS"]

# Ski destination airports
SKI_DESTINATIONS = ["GVA", "ZRH", "INN", "SZG", "GRZ", "TRN", "GRO"]


def _resolve_city_to_iata(city_or_code: str) -> Optional[str]:
    """Convert a city name or IATA code to IATA code."""
    if not city_or_code:
        return None
    cleaned = city_or_code.strip().lower()
    # Already an IATA code?
    if len(cleaned) == 3 and cleaned.isalpha():
        return cleaned.upper()
    # Look up city name
    return CITY_TO_IATA.get(cleaned)


def _build_parse_prompt(query: str, today: date) -> str:
    """Build the Claude prompt for parsing a natural language query."""
    return f"""You are a flight search query parser. Extract structured search parameters from the user's natural language query.

TODAY'S DATE: {today.isoformat()} ({today.strftime('%A')})

USER QUERY: "{query}"

Extract these fields (use null for anything not mentioned or unclear):

{{
  "origin": "city name or IATA code (null if not specified)",
  "destination": "city name or IATA code (null if flexible/not specified)",
  "destination_flexible": true/false (true if user says 'somewhere', 'anywhere', or doesn't name a specific place),
  "preferred_climate": "warm/cold/mild/tropical or null",
  "preferred_region": "europe/scandinavia/asia/americas/africa or null",
  "departure_date": "YYYY-MM-DD or null",
  "return_date": "YYYY-MM-DD or null",
  "month": "month name if specified, null otherwise",
  "duration_type": "weekend/week/long_weekend/day_trip or null",
  "duration_days": number or null,
  "adults": number (default 1),
  "children": number (default 0),
  "infants": number (default 0),
  "purpose": "business/family/romantic/adventure/ski/beach/city_break/cultural/leisure or null",
  "budget": "budget/moderate/premium/any",
  "max_price": number in EUR or null,
  "cabin_class": "economy/premium_economy/business/first or null",
  "direct_only": true/false,
  "specific_airline": "airline name or null",
  "parse_confidence": 0.0 to 1.0 (how confident you are in the parse)
}}

RULES:
- "next Monday" means the coming Monday from today's date
- "weekend" means Friday departure, Sunday return
- "long weekend" means Thursday/Friday departure, Sunday/Monday return
- "week" means 7 days
- "cheap/cheapest/budget" -> budget: "budget"
- "luxury/premium/first class" -> budget: "premium"
- Family mentions (kids, children, family) -> purpose: "family"
- Business/work/meeting mentions -> purpose: "business"
- "somewhere warm/sunny" -> preferred_climate: "warm", destination_flexible: true
- "ski/skiing/slopes" -> purpose: "ski"
- 2 adults 2 kids = adults: 2, children: 2
- If origin not specified, leave as null (we'll default to Stockholm)

Return ONLY valid JSON, no additional text."""


class NLPQueryParser:
    """Parses natural language flight search queries using Anthropic Claude."""

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.model_name = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
        self.api_url = "https://api.anthropic.com/v1/messages"

    def parse(self, query: str) -> ParsedSearchIntent:
        """
        Parse a natural language query into structured search intent.

        Falls back to basic keyword extraction if Claude is unavailable.
        """
        if self.api_key:
            try:
                return self._parse_with_claude(query)
            except Exception as e:
                print(f"Claude parsing failed ({e}), using fallback parser")

        return self._parse_fallback(query)

    def _parse_with_claude(self, query: str) -> ParsedSearchIntent:
        """Use Claude to parse the query."""
        today = date.today()
        prompt = _build_parse_prompt(query, today)

        payload = {
            "model": self.model_name,
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}],
        }

        response = requests.post(
            self.api_url,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
            timeout=15,
        )
        response.raise_for_status()
        response_json = response.json()

        text = response_json["content"][0]["text"]

        # Strip markdown code blocks
        json_str = text.strip()
        if json_str.startswith("```"):
            lines = json_str.split("\n")
            json_str = "\n".join(lines[1:-1])

        data = json.loads(json_str)

        # Resolve IATA codes
        origin_iata = _resolve_city_to_iata(data.get("origin")) or DEFAULT_ORIGIN
        dest_iata = _resolve_city_to_iata(data.get("destination"))

        # Handle flexible destinations
        if data.get("destination_flexible") and not dest_iata:
            climate = data.get("preferred_climate")
            purpose_str = data.get("purpose")
            if climate == "warm" or purpose_str == "beach":
                dest_iata = WARM_DESTINATIONS[0]  # Default warm destination
            elif purpose_str == "ski":
                dest_iata = SKI_DESTINATIONS[0]

        # Parse dates
        dep_date = None
        ret_date = None
        if data.get("departure_date"):
            dep_date = date.fromisoformat(data["departure_date"])
        if data.get("return_date"):
            ret_date = date.fromisoformat(data["return_date"])

        # Map purpose
        purpose = None
        if data.get("purpose"):
            try:
                purpose = TripPurpose(data["purpose"])
            except ValueError:
                pass

        # Map budget
        budget = BudgetLevel.ANY
        if data.get("budget"):
            try:
                budget = BudgetLevel(data["budget"])
            except ValueError:
                pass

        return ParsedSearchIntent(
            origin=data.get("origin"),
            origin_iata=origin_iata,
            destination=data.get("destination"),
            destination_iata=dest_iata,
            destination_flexible=data.get("destination_flexible", False),
            preferred_climate=data.get("preferred_climate"),
            preferred_region=data.get("preferred_region"),
            departure_date=dep_date,
            return_date=ret_date,
            month=data.get("month"),
            duration_type=data.get("duration_type"),
            duration_days=data.get("duration_days"),
            adults=data.get("adults", 1),
            children=data.get("children", 0),
            infants=data.get("infants", 0),
            purpose=purpose,
            budget=budget,
            max_price=data.get("max_price"),
            cabin_class=data.get("cabin_class"),
            direct_only=data.get("direct_only", False),
            specific_airline=data.get("specific_airline"),
            raw_query=query,
            parse_confidence=data.get("parse_confidence", 0.5),
        )

    def _parse_fallback(self, query: str) -> ParsedSearchIntent:
        """
        Basic keyword-based parser when Gemini is unavailable.

        Not as smart, but ensures the service works without API keys.
        """
        q = query.lower()

        # Detect purpose
        purpose = None
        if any(w in q for w in ["business", "work", "meeting", "conference"]):
            purpose = TripPurpose.BUSINESS
        elif any(w in q for w in ["family", "kids", "children"]):
            purpose = TripPurpose.FAMILY
        elif any(w in q for w in ["ski", "skiing", "slopes", "snow"]):
            purpose = TripPurpose.SKI
        elif any(w in q for w in ["beach", "sun", "warm", "tropical"]):
            purpose = TripPurpose.BEACH
        elif any(w in q for w in ["romantic", "honeymoon", "anniversary", "couple"]):
            purpose = TripPurpose.ROMANTIC
        elif any(w in q for w in ["adventure", "hiking", "trek"]):
            purpose = TripPurpose.ADVENTURE

        # Detect budget
        budget = BudgetLevel.ANY
        if any(w in q for w in ["cheap", "cheapest", "budget", "affordable"]):
            budget = BudgetLevel.BUDGET
        elif any(w in q for w in ["luxury", "premium", "first class", "splurge"]):
            budget = BudgetLevel.PREMIUM

        # Detect destination from city names
        dest_iata = None
        destination = None
        destination_flexible = False
        for city, iata in CITY_TO_IATA.items():
            if city in q:
                dest_iata = iata
                destination = city
                break

        if not dest_iata:
            if any(w in q for w in ["somewhere", "anywhere", "suggest"]):
                destination_flexible = True

        # Detect climate preference
        preferred_climate = None
        if any(w in q for w in ["warm", "hot", "sunny", "tropical"]):
            preferred_climate = "warm"
            if not dest_iata and destination_flexible:
                dest_iata = WARM_DESTINATIONS[0]
        elif any(w in q for w in ["cold", "snow", "winter"]):
            preferred_climate = "cold"

        # Detect duration
        duration_type = None
        if "weekend" in q:
            duration_type = "weekend"
        elif "week" in q:
            duration_type = "week"

        # Detect origin
        origin_iata = DEFAULT_ORIGIN
        if "from " in q:
            from_idx = q.index("from ") + 5
            rest = q[from_idx:].split()[0] if q[from_idx:].split() else ""
            resolved = _resolve_city_to_iata(rest)
            if resolved:
                origin_iata = resolved

        # Detect passengers
        adults = 1
        children = 0
        import re
        adult_match = re.search(r'(\d+)\s*adult', q)
        child_match = re.search(r'(\d+)\s*(?:kid|child|children)', q)
        if adult_match:
            adults = int(adult_match.group(1))
        if child_match:
            children = int(child_match.group(1))

        return ParsedSearchIntent(
            origin=None,
            origin_iata=origin_iata,
            destination=destination,
            destination_iata=dest_iata,
            destination_flexible=destination_flexible,
            preferred_climate=preferred_climate,
            departure_date=None,
            return_date=None,
            duration_type=duration_type,
            adults=adults,
            children=children,
            purpose=purpose,
            budget=budget,
            raw_query=query,
            parse_confidence=0.3,  # Lower confidence for fallback
        )


def intent_to_search_request(
    intent: ParsedSearchIntent,
    default_origin: str = DEFAULT_ORIGIN,
) -> FlightSearchRequest:
    """
    Convert a parsed intent into a concrete FlightSearchRequest.

    Fills in defaults for anything the user didn't specify:
    - No origin? Use Stockholm (ARN)
    - No dates? Use next available weekend/week
    - No destination? Pick based on climate/purpose preferences
    """
    origin = intent.origin_iata or default_origin
    destination = intent.destination_iata

    # If still no destination, pick one based on preferences
    if not destination:
        if intent.preferred_climate == "warm" or intent.purpose == TripPurpose.BEACH:
            import random
            destination = random.choice(WARM_DESTINATIONS)
        elif intent.purpose == TripPurpose.SKI:
            import random
            destination = random.choice(SKI_DESTINATIONS)
        else:
            # Default to a popular city break
            import random
            destination = random.choice(["BCN", "LHR", "CDG", "AMS", "BER", "FCO"])

    # If no dates, generate sensible defaults
    dep_date = intent.departure_date
    ret_date = intent.return_date

    if not dep_date:
        today = date.today()
        if intent.duration_type == "weekend":
            # Next Friday
            days_until_friday = (4 - today.weekday()) % 7
            if days_until_friday == 0:
                days_until_friday = 7
            dep_date = today + timedelta(days=days_until_friday)
            ret_date = dep_date + timedelta(days=2)
        elif intent.duration_type == "long_weekend":
            days_until_thursday = (3 - today.weekday()) % 7
            if days_until_thursday == 0:
                days_until_thursday = 7
            dep_date = today + timedelta(days=days_until_thursday)
            ret_date = dep_date + timedelta(days=3)
        elif intent.duration_type == "week":
            days_until_saturday = (5 - today.weekday()) % 7
            if days_until_saturday == 0:
                days_until_saturday = 7
            dep_date = today + timedelta(days=days_until_saturday)
            ret_date = dep_date + timedelta(days=7)
        else:
            # Default: 2 weeks from now, 1 week trip
            dep_date = today + timedelta(days=14)
            ret_date = dep_date + timedelta(days=7)

    if not ret_date and intent.duration_days:
        ret_date = dep_date + timedelta(days=intent.duration_days)

    # Map cabin class
    cabin = CabinClass.ECONOMY
    if intent.cabin_class:
        try:
            cabin = CabinClass(intent.cabin_class)
        except ValueError:
            pass
    elif intent.purpose == TripPurpose.BUSINESS:
        cabin = CabinClass.BUSINESS
    elif intent.budget == BudgetLevel.PREMIUM:
        cabin = CabinClass.BUSINESS

    return FlightSearchRequest(
        origin=origin,
        destination=destination,
        departure_date=dep_date,
        return_date=ret_date,
        adults=intent.adults,
        children=intent.children,
        infants=intent.infants,
        cabin_class=cabin,
        max_stops=0 if intent.direct_only else None,
        max_price=intent.max_price,
        flexible_dates=intent.date_flexibility != DateFlexibility.EXACT,
    )
