"""
AI-powered ancillary recommendation service using Anthropic Claude API
"""

import os
import json
import requests
from typing import List
from dotenv import load_dotenv
from datetime import datetime

from models.booking import BookingRequest
from models.ancillary import AncillaryRecommendation, AncillaryType
from services.destination import DestinationClassifier, DestinationType


# Load environment variables
load_dotenv()


class AncillaryRecommenderService:
    """
    Service that generates personalized ancillary recommendations

    Uses Anthropic Claude Messages API via raw HTTP requests
    """

    def __init__(self):
        """Initialize the recommender configuration"""

        # Load API key from environment
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY not found. Please set it in .env file"
            )

        # Configuration
        self.model_name = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
        self.api_url = "https://api.anthropic.com/v1/messages"


    def recommend(self, booking: BookingRequest) -> List[AncillaryRecommendation]:
        """
        Generate ancillary recommendations for a booking

        Args:
            booking: Booking request with traveller and trip details

        Returns:
            List of recommended ancillaries with priority scores
        """

        # Build the recommendation prompt
        prompt = self._build_recommendation_prompt(booking)

        try:
            # Call Anthropic Claude Messages API
            payload = {
                "model": self.model_name,
                "max_tokens": 2048,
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
                timeout=30,
            )

            response.raise_for_status()
            response_json = response.json()

            # Extract text from response
            # Structure: content[0].text
            try:
                response_text = response_json["content"][0]["text"]
            except (KeyError, IndexError) as e:
                print(f"Unexpected API response structure: {response_json}")
                raise ValueError("Invalid API response structure")

            # Parse recommendations
            recommendations = self._parse_recommendations(response_text)

            return recommendations

        except Exception as e:
            print(f"Error generating recommendations: {e}")
            # Return fallback recommendations
            return self._get_fallback_recommendations(booking)

    def _build_recommendation_prompt(self, booking: BookingRequest) -> str:
        """Build the AI prompt for recommendations"""

        # Calculate trip context
        duration = booking.trip_duration_days or 0
        season = self._get_season(booking.departure_date)

        # Determine traveller composition
        traveller_info = f"{booking.traveller_count} traveller(s)"
        if booking.is_family_trip:
            traveller_info += " (family with children)"
        elif booking.has_infants:
            traveller_info += " (with infant)"

        # Get destination intelligence
        dest_info = DestinationClassifier.get_destination_info(booking.destination)
        dest_context = ""

        if dest_info:
            dest_type = dest_info["type"]
            dest_name = dest_info["name"]
            dest_country = dest_info["country"]
            dest_context = f"- Destination Type: {dest_type.value.replace('_', ' ').title()} ({dest_name}, {dest_country})\n"

            # Get contextual hints for this destination type
            hints = DestinationClassifier.get_contextual_hints(dest_type)
            if hints:
                dest_context += f"- Key Recommendations for {dest_type.value}: {', '.join(hints.get('high_priority', []))}\n"
                dest_context += f"- Reasoning: {hints.get('reasoning', '')}\n"

        prompt = f"""You are an expert travel consultant recommending ancillary products for flight bookings.

BOOKING CONTEXT:
- Route: {booking.origin} → {booking.destination}
{dest_context}- Departure: {booking.departure_date.strftime('%B %d, %Y')} ({season})
- Trip Duration: {duration} days
- Travellers: {traveller_info}
- Traveller Ages: {', '.join(map(str, booking.traveller_ages))}
- Booking Class: {booking.booking_class}
- Trip Type: {booking.trip_type.value}

AVAILABLE ANCILLARY TYPES:
1. checked_baggage - Extra checked luggage allowance
2. seat_selection - Choose preferred seats (window, aisle, extra legroom)
3. travel_insurance - Trip cancellation and medical coverage
4. priority_boarding - Board aircraft before general boarding
5. car_rental - Rental car at destination
6. lounge_access - Airport lounge before flight
7. airport_transfer - Shuttle/taxi from airport to hotel
8. extra_legroom - Seats with additional legroom
9. meal_upgrade - Premium meal service
10. wifi - In-flight internet access
11. fast_track_security - Skip security queues
12. sports_equipment - Additional baggage for sports gear (ski, surf, golf)

TASK:
Recommend 5-7 ancillaries that are MOST RELEVANT for this specific booking.
Consider: destination type, trip duration, traveller composition, season, and trip purpose.

For each recommendation, provide:
- ancillary_type (from the list above)
- title (catchy name, max 50 chars)
- reason (why it's relevant for THIS booking, max 200 chars)
- priority_score (0-100, how essential is it)
- price_estimate (in EUR, approximate)
- benefits (3-4 key benefits as list)

FORMAT YOUR RESPONSE AS VALID JSON:
{{
  "recommendations": [
    {{
      "ancillary_type": "checked_baggage",
      "title": "Extra Checked Baggage",
      "reason": "7-day beach trip with family suggests need for beach gear and clothes",
      "priority_score": 85,
      "price_estimate": 45.00,
      "benefits": ["Pack all beach equipment", "No stress about weight limits", "Room for souvenirs"]
    }}
  ]
}}

Be specific and contextual. Consider:
- Beach destinations → baggage, sports equipment, car rental
- City breaks → lounge access, fast track, transfers
- Ski trips → sports equipment, baggage, insurance
- Families → seat selection, baggage, insurance
- Business trips → lounge, wifi, fast track, premium meals
- Long trips → baggage, seat selection, wifi
- Winter/summer seasons affect recommendations

Return ONLY valid JSON, no additional text.
"""

        return prompt

    def _parse_recommendations(self, response_text: str) -> List[AncillaryRecommendation]:
        """Parse Claude's JSON response into recommendation objects"""

        try:
            # Extract JSON from response (handle potential markdown code blocks)
            json_str = response_text.strip()

            # Remove markdown code block markers if present
            if json_str.startswith("```"):
                lines = json_str.split("\n")
                json_str = "\n".join(lines[1:-1])  # Remove first and last line

            # Parse JSON
            data = json.loads(json_str)

            # Convert to Pydantic models
            recommendations = [
                AncillaryRecommendation.from_ai_response(rec)
                for rec in data.get("recommendations", [])
            ]

            # Sort by priority score (highest first)
            recommendations.sort(key=lambda x: x.priority_score, reverse=True)

            return recommendations

        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON response: {e}")
            print(f"Response was: {response_text}")
            return []

    def _get_fallback_recommendations(self, booking: BookingRequest) -> List[AncillaryRecommendation]:
        """Fallback recommendations if AI call fails"""

        fallback = [
            AncillaryRecommendation(
                ancillary_type=AncillaryType.TRAVEL_INSURANCE,
                title="Travel Insurance",
                reason="Protect your trip investment",
                priority_score=75.0,
                priority_level="medium",
                price_estimate=25.00,
                benefits=["Trip cancellation coverage", "Medical emergencies", "Peace of mind"]
            ),
            AncillaryRecommendation(
                ancillary_type=AncillaryType.CHECKED_BAGGAGE,
                title="Checked Baggage",
                reason="Convenient for multi-day trips",
                priority_score=70.0,
                priority_level="medium",
                price_estimate=35.00,
                benefits=["Pack everything you need", "No cabin restrictions", "Comfortable travel"]
            ),
        ]

        return fallback

    def _get_season(self, date: datetime.date) -> str:
        """Determine season from date (Northern Hemisphere)"""

        month = date.month

        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        else:
            return "autumn"