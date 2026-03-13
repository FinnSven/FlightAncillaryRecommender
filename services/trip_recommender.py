"""
Context-aware trip recommender

The key differentiator: recommends hotels, restaurants, attractions,
and activities based on WHO is traveling and WHY.

- Lone businessman -> hotels near business district, car hire, restaurants with WiFi
- Family holiday -> family-friendly hotels, attractions, beaches, playgrounds
- Ski trip -> ski resorts, equipment hire, transfers, insurance
- Romantic getaway -> boutique hotels, fine dining, spa, sunset spots
- City break -> central hotels, museums, walking tours, local food
"""

import os
import json
import requests
from typing import List, Optional
from datetime import date
from dotenv import load_dotenv

from models.travel_recommendation import (
    TravelRecommendation, TripRecommendationResponse, RecommendationCategory
)
from models.search_query import TripPurpose
from services.destination import DestinationClassifier, DestinationType

load_dotenv()


# Curated recommendation profiles per trip purpose
# Used as fallback when Claude is unavailable, and as prompt context when it is
TRAVELER_PROFILES = {
    TripPurpose.BUSINESS: {
        "label": "Business Traveler",
        "needs": ["efficient transport", "workspace", "professional dining", "connectivity"],
        "recommendations": [
            {"category": "hotel", "title": "Business Hotel near City Center",
             "description": "4-star hotel with meeting rooms, fast WiFi, and early breakfast. Close to business district.",
             "relevance_reason": "Proximity to meetings and reliable work facilities",
             "priority_score": 95, "price_range": "120-250 EUR/night", "tags": ["wifi", "meeting-rooms", "central"]},
            {"category": "transport", "title": "Car Rental with GPS",
             "description": "Compact or sedan with built-in navigation for getting between meetings efficiently.",
             "relevance_reason": "Flexible schedule between multiple locations",
             "priority_score": 85, "price_range": "40-80 EUR/day", "tags": ["flexibility", "gps"]},
            {"category": "restaurant", "title": "Business Lunch Restaurants",
             "description": "Upscale casual restaurants with quiet atmosphere, good for client meetings or solo working lunch.",
             "relevance_reason": "Professional setting for business meals",
             "priority_score": 80, "price_range": "25-50 EUR/meal", "tags": ["quiet", "professional", "wifi"]},
            {"category": "practical_tip", "title": "Airport Express / Fast Track",
             "description": "Use express train or taxi to minimize travel time from airport to hotel.",
             "relevance_reason": "Maximize productive time, minimize transit",
             "priority_score": 75, "tags": ["time-saving"]},
            {"category": "activity", "title": "Co-working Space Day Pass",
             "description": "Drop-in co-working space if you need a change of environment or your hotel WiFi is slow.",
             "relevance_reason": "Backup workspace option",
             "priority_score": 60, "price_range": "15-30 EUR/day", "tags": ["wifi", "workspace"]},
        ],
        "tips": [
            "Check if your hotel offers airport shuttle",
            "Download offline maps for navigation between meetings",
            "Many European cities have excellent public transport - consider a day pass",
        ],
    },
    TripPurpose.FAMILY: {
        "label": "Family Holiday",
        "needs": ["child-friendly", "space", "entertainment", "safety", "value"],
        "recommendations": [
            {"category": "hotel", "title": "Family-Friendly Hotel or Apartment",
             "description": "Spacious rooms or apartment with kitchen, pool, and kids' activities. Family rooms or connecting rooms.",
             "relevance_reason": "Space for the whole family plus cooking options for picky eaters",
             "priority_score": 95, "price_range": "80-200 EUR/night", "tags": ["pool", "kitchen", "kids-club"]},
            {"category": "attraction", "title": "Theme Parks & Water Parks",
             "description": "Major family attractions within easy reach. Check for family combo tickets.",
             "relevance_reason": "All-day entertainment for kids and adults alike",
             "priority_score": 90, "price_range": "30-60 EUR/person", "tags": ["kids", "full-day"]},
            {"category": "attraction", "title": "Beaches & Playgrounds",
             "description": "Safe, supervised beaches with shallow water and nearby playgrounds.",
             "relevance_reason": "Free entertainment and essential for family beach holidays",
             "priority_score": 88, "price_range": "Free", "tags": ["free", "kids", "outdoor"]},
            {"category": "restaurant", "title": "Family-Friendly Restaurants",
             "description": "Restaurants with kids' menus, high chairs, and relaxed atmosphere. Local cuisine adapted for children.",
             "relevance_reason": "Stress-free dining with children",
             "priority_score": 82, "price_range": "15-35 EUR/meal", "tags": ["kids-menu", "casual"]},
            {"category": "transport", "title": "Car Rental with Child Seats",
             "description": "Spacious car with pre-installed child seats. Essential for beach trips and day excursions.",
             "relevance_reason": "Freedom to explore at your own pace with children",
             "priority_score": 80, "price_range": "35-70 EUR/day", "tags": ["child-seats", "spacious"]},
            {"category": "practical_tip", "title": "Pack a Small First Aid Kit",
             "description": "Include children's pain relief, plasters, sunscreen SPF50, and any regular medications.",
             "relevance_reason": "Pharmacies abroad may not stock familiar brands",
             "priority_score": 70, "tags": ["preparation", "health"]},
        ],
        "tips": [
            "Book accommodation with a pool - it's a lifesaver on hot days",
            "Check local supermarket locations for snacks and essentials",
            "Many attractions offer free entry for under-5s",
            "Pack a small bag of toys/activities for the flight",
        ],
    },
    TripPurpose.SKI: {
        "label": "Ski Trip",
        "needs": ["ski access", "equipment", "warm accommodation", "apres-ski"],
        "recommendations": [
            {"category": "hotel", "title": "Ski-In/Ski-Out Hotel or Chalet",
             "description": "Accommodation with direct piste access, ski storage, and drying room. Hot tub is a bonus.",
             "relevance_reason": "Maximize ski time, minimize carrying equipment",
             "priority_score": 95, "price_range": "100-300 EUR/night", "tags": ["ski-access", "ski-storage"]},
            {"category": "activity", "title": "Ski Equipment Rental",
             "description": "Pre-book skis, boots, and poles. Modern rental shops offer fitting and delivery to accommodation.",
             "relevance_reason": "Avoid queues on first morning, guaranteed availability",
             "priority_score": 90, "price_range": "25-50 EUR/day", "tags": ["pre-book", "delivery"]},
            {"category": "transport", "title": "Airport to Resort Transfer",
             "description": "Shared shuttle or private transfer from airport to ski resort. Book in advance for best prices.",
             "relevance_reason": "Mountain roads can be challenging - leave driving to the experts",
             "priority_score": 88, "price_range": "30-80 EUR/person", "tags": ["pre-book", "reliable"]},
            {"category": "activity", "title": "Ski Pass / Lift Tickets",
             "description": "Multi-day ski passes often offer significant discounts vs daily tickets.",
             "relevance_reason": "Save money and avoid daily queues",
             "priority_score": 85, "price_range": "40-70 EUR/day", "tags": ["multi-day", "savings"]},
            {"category": "restaurant", "title": "Mountain Restaurants & Apres-Ski",
             "description": "On-piste restaurants for lunch, vibrant apres-ski bars for end of day.",
             "relevance_reason": "Part of the ski experience",
             "priority_score": 70, "price_range": "15-40 EUR/meal", "tags": ["atmosphere", "social"]},
        ],
        "tips": [
            "Book equipment rental online in advance for 10-20% discount",
            "Check if your travel insurance covers winter sports",
            "Arrive a day early to acclimatize and avoid first-day fatigue",
            "Helmets are mandatory in many European resorts",
        ],
    },
    TripPurpose.ROMANTIC: {
        "label": "Romantic Getaway",
        "needs": ["privacy", "atmosphere", "experiences", "fine dining"],
        "recommendations": [
            {"category": "hotel", "title": "Boutique Hotel or Luxury B&B",
             "description": "Charming boutique hotel with character, perhaps a rooftop terrace or spa. Location over size.",
             "relevance_reason": "Atmosphere and romance - the hotel is part of the experience",
             "priority_score": 95, "price_range": "100-350 EUR/night", "tags": ["boutique", "romantic", "spa"]},
            {"category": "restaurant", "title": "Fine Dining Experience",
             "description": "Book a special restaurant for at least one evening. Look for terrace seating or waterfront views.",
             "relevance_reason": "A memorable meal is a highlight of any romantic trip",
             "priority_score": 90, "price_range": "50-120 EUR/couple", "tags": ["fine-dining", "views", "reserve"]},
            {"category": "activity", "title": "Sunset Cruise or Wine Tasting",
             "description": "Book a sunset activity - boat trip, wine tour, or scenic walk. Shared experiences bond couples.",
             "relevance_reason": "Creates lasting memories together",
             "priority_score": 85, "price_range": "30-80 EUR/person", "tags": ["experience", "sunset"]},
            {"category": "activity", "title": "Couples Spa Treatment",
             "description": "Many hotels and standalone spas offer couples packages with massage, sauna, and relaxation.",
             "relevance_reason": "Relaxation and quality time together",
             "priority_score": 80, "price_range": "60-150 EUR/couple", "tags": ["relaxation", "together"]},
            {"category": "practical_tip", "title": "Book a Late Checkout",
             "description": "Ask for late checkout or an extra hour. Romantic trips shouldn't feel rushed.",
             "relevance_reason": "No stress on departure day",
             "priority_score": 65, "tags": ["comfort", "no-rush"]},
        ],
        "tips": [
            "Book restaurants in advance - popular romantic spots fill up fast",
            "Ask your hotel concierge for local hidden gems",
            "Consider a surprise element - flowers at the hotel or a special activity",
        ],
    },
    TripPurpose.ADVENTURE: {
        "label": "Adventure Trip",
        "needs": ["outdoor access", "gear", "flexibility", "insurance"],
        "recommendations": [
            {"category": "hotel", "title": "Hostel, Guesthouse or Eco-Lodge",
             "description": "Budget-friendly accommodation near outdoor activities. Hostels are great for meeting fellow travelers.",
             "relevance_reason": "Save budget for activities, social atmosphere",
             "priority_score": 85, "price_range": "20-80 EUR/night", "tags": ["budget", "social", "central"]},
            {"category": "activity", "title": "Guided Outdoor Activities",
             "description": "Hiking tours, kayaking, diving, climbing, or zip-lining. Local guides know the best spots and conditions.",
             "relevance_reason": "Safety and local knowledge for unfamiliar terrain",
             "priority_score": 90, "price_range": "30-100 EUR/activity", "tags": ["guided", "outdoor"]},
            {"category": "transport", "title": "4WD or Campervan Rental",
             "description": "For remote areas, a capable vehicle gives freedom to explore off the beaten path.",
             "relevance_reason": "Access to remote adventure locations",
             "priority_score": 80, "price_range": "50-120 EUR/day", "tags": ["freedom", "off-road"]},
            {"category": "practical_tip", "title": "Comprehensive Travel Insurance",
             "description": "Ensure your policy covers adventure activities, helicopter evacuation, and equipment.",
             "relevance_reason": "Adventure activities carry higher risk - be prepared",
             "priority_score": 95, "tags": ["essential", "safety"]},
        ],
        "tips": [
            "Check weather conditions and seasonal activity availability",
            "Pack layers - mountain weather changes fast",
            "Download offline maps and emergency contacts",
            "Tell someone your itinerary if going to remote areas",
        ],
    },
    TripPurpose.CITY_BREAK: {
        "label": "City Break",
        "needs": ["central location", "culture", "local food", "walkability"],
        "recommendations": [
            {"category": "hotel", "title": "Central Hotel or Airbnb",
             "description": "Location is everything for a city break. Stay within walking distance of main attractions.",
             "relevance_reason": "Maximize sightseeing time, minimize commuting",
             "priority_score": 95, "price_range": "70-180 EUR/night", "tags": ["central", "walkable"]},
            {"category": "activity", "title": "Walking Tour (Free or Guided)",
             "description": "Free walking tours cover the highlights in 2-3 hours. Tip-based, great orientation for day one.",
             "relevance_reason": "Best way to get oriented and discover hidden gems",
             "priority_score": 88, "price_range": "Free-20 EUR", "tags": ["culture", "orientation"]},
            {"category": "attraction", "title": "Museums & Galleries",
             "description": "Check for city museum passes - often cover 3-5 museums for a fixed price with skip-the-line.",
             "relevance_reason": "Cultural enrichment and rainy-day backup plan",
             "priority_score": 82, "price_range": "10-30 EUR", "tags": ["culture", "pass"]},
            {"category": "restaurant", "title": "Local Food Markets & Street Food",
             "description": "Visit the central market for authentic local cuisine. Better value and more authentic than tourist restaurants.",
             "relevance_reason": "Experience local food culture at fair prices",
             "priority_score": 80, "price_range": "5-15 EUR/meal", "tags": ["authentic", "budget"]},
            {"category": "transport", "title": "Public Transport Day Pass",
             "description": "Most European cities have excellent metro/bus networks. Day passes are great value.",
             "relevance_reason": "Cheap and efficient way to cover more ground",
             "priority_score": 75, "price_range": "5-12 EUR/day", "tags": ["budget", "efficient"]},
        ],
        "tips": [
            "Many museums have free entry on first Sunday of the month",
            "Book popular attractions online to skip queues",
            "Ask locals for restaurant recommendations - avoid tourist traps near landmarks",
            "Walking is often the best way to discover a city",
        ],
    },
    TripPurpose.CULTURAL: {
        "label": "Cultural Exploration",
        "needs": ["historical sites", "local guides", "authentic experiences"],
        "recommendations": [
            {"category": "hotel", "title": "Heritage Hotel or Local Guesthouse",
             "description": "Stay somewhere with character - a converted building or locally-run guesthouse.",
             "relevance_reason": "Immerse yourself in local culture from the moment you arrive",
             "priority_score": 85, "price_range": "40-150 EUR/night", "tags": ["authentic", "character"]},
            {"category": "activity", "title": "Guided Historical Tours",
             "description": "Expert-led tours of ancient sites, temples, or historical districts. Audio guides as backup.",
             "relevance_reason": "Context transforms sightseeing into understanding",
             "priority_score": 92, "price_range": "15-50 EUR", "tags": ["guide", "history"]},
            {"category": "restaurant", "title": "Traditional Local Cuisine",
             "description": "Seek out restaurants serving authentic regional dishes. Cooking classes are a great way to learn culture through food.",
             "relevance_reason": "Food is culture - taste the real destination",
             "priority_score": 80, "price_range": "10-30 EUR/meal", "tags": ["authentic", "traditional"]},
            {"category": "practical_tip", "title": "Research Local Customs",
             "description": "Learn basic greetings, tipping customs, dress codes for religious sites, and local etiquette.",
             "relevance_reason": "Respectful travelers have better experiences",
             "priority_score": 75, "tags": ["preparation", "respect"]},
        ],
        "tips": [
            "Visit major sites early morning or late afternoon to avoid crowds",
            "Learn 5-10 words in the local language - locals appreciate the effort",
            "Bring a good camera and a journal",
        ],
    },
    TripPurpose.BEACH: {
        "label": "Beach Holiday",
        "needs": ["sun", "sea", "relaxation", "water activities"],
        "recommendations": [
            {"category": "hotel", "title": "Beachfront Hotel or Resort",
             "description": "Hotel with direct beach access or short walk. Pool as backup for rough sea days.",
             "relevance_reason": "The closer to the beach, the more you'll use it",
             "priority_score": 95, "price_range": "60-200 EUR/night", "tags": ["beachfront", "pool"]},
            {"category": "activity", "title": "Water Sports & Snorkeling",
             "description": "Kayaking, paddleboarding, snorkeling, or jet skiing. Most beach resorts have rental shops.",
             "relevance_reason": "Active fun in the water beyond swimming",
             "priority_score": 82, "price_range": "15-50 EUR/activity", "tags": ["water", "active"]},
            {"category": "restaurant", "title": "Beachside Restaurants & Chiringuitos",
             "description": "Seafood restaurants with ocean views. Lunch at a beach bar, dinner at a local seafood place.",
             "relevance_reason": "Fresh seafood with a view - the beach holiday experience",
             "priority_score": 80, "price_range": "15-40 EUR/meal", "tags": ["seafood", "views"]},
            {"category": "transport", "title": "Scooter or Car Rental",
             "description": "Explore nearby beaches and coves. Scooters are fun for couples, cars better for families.",
             "relevance_reason": "The best beaches are often a short drive from the hotel",
             "priority_score": 75, "price_range": "15-60 EUR/day", "tags": ["explore", "freedom"]},
            {"category": "practical_tip", "title": "Sun Protection Essentials",
             "description": "SPF50 sunscreen, hat, sunglasses, and a beach umbrella or tent for shade.",
             "relevance_reason": "Sunburn ruins holidays - protect yourself especially days 1-2",
             "priority_score": 85, "tags": ["health", "essential"]},
        ],
        "tips": [
            "Apply sunscreen 30 minutes before sun exposure",
            "Beach bars often rent sun loungers and umbrellas",
            "Check local beach flags - red means no swimming",
            "Bring reef-safe sunscreen to protect marine life",
        ],
    },
}


def _determine_purpose(
    explicit_purpose: Optional[TripPurpose],
    destination_code: str,
    has_children: bool,
    is_solo: bool,
) -> TripPurpose:
    """Determine trip purpose from available context."""
    if explicit_purpose:
        return explicit_purpose

    # Infer from destination type
    dest_type = DestinationClassifier.classify(destination_code)
    if dest_type:
        type_to_purpose = {
            DestinationType.BEACH: TripPurpose.BEACH,
            DestinationType.SKI: TripPurpose.SKI,
            DestinationType.CITY_BREAK: TripPurpose.CITY_BREAK,
            DestinationType.BUSINESS_HUB: TripPurpose.BUSINESS if is_solo else TripPurpose.CITY_BREAK,
            DestinationType.CULTURAL: TripPurpose.CULTURAL,
            DestinationType.ADVENTURE: TripPurpose.ADVENTURE,
            DestinationType.NATURE: TripPurpose.ADVENTURE,
        }
        inferred = type_to_purpose.get(dest_type)
        # Override with family if children are present
        if has_children and inferred not in [TripPurpose.SKI]:
            return TripPurpose.FAMILY
        if inferred:
            return inferred

    if has_children:
        return TripPurpose.FAMILY
    return TripPurpose.LEISURE


class TripRecommender:
    """Generates context-aware travel recommendations."""

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.model_name = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
        self.api_url = "https://api.anthropic.com/v1/messages"

    def recommend(
        self,
        destination_code: str,
        purpose: Optional[TripPurpose] = None,
        adults: int = 1,
        children: int = 0,
        departure_date: Optional[date] = None,
        duration_days: Optional[int] = None,
    ) -> TripRecommendationResponse:
        """
        Generate travel recommendations for a destination and trip type.

        Uses AI when available, falls back to curated profiles.
        """
        has_children = children > 0
        is_solo = adults == 1 and children == 0
        resolved_purpose = _determine_purpose(purpose, destination_code, has_children, is_solo)

        dest_info = DestinationClassifier.get_destination_info(destination_code)
        dest_name = dest_info["name"] if dest_info else destination_code
        dest_country = dest_info["country"] if dest_info else "Unknown"

        # Build traveler summary
        parts = []
        if adults > 1:
            parts.append(f"{adults} adults")
        elif adults == 1:
            parts.append("1 adult")
        if children > 0:
            parts.append(f"{children} {'child' if children == 1 else 'children'}")
        traveler_summary = ", ".join(parts)

        if self.api_key and dest_info:
            try:
                return self._recommend_with_ai(
                    destination_code, dest_name, dest_country,
                    resolved_purpose, traveler_summary,
                    departure_date, duration_days,
                )
            except Exception as e:
                print(f"AI recommendation failed ({e}), using curated profiles")

        return self._recommend_from_profiles(
            destination_code, dest_name, resolved_purpose, traveler_summary
        )

    def _recommend_from_profiles(
        self,
        destination_code: str,
        destination_name: str,
        purpose: TripPurpose,
        traveler_summary: str,
    ) -> TripRecommendationResponse:
        """Use curated profiles enriched with destination-specific data."""
        profile = TRAVELER_PROFILES.get(purpose, TRAVELER_PROFILES[TripPurpose.CITY_BREAK])
        dest_info = DestinationClassifier.get_destination_info(destination_code)

        # Build recommendations, enriching with destination data where available
        recommendations = []
        for rec in profile["recommendations"]:
            title = rec["title"]
            description = rec["description"]

            # Enrich hotel recommendations with destination neighborhoods
            if rec["category"] == "hotel" and dest_info and dest_info.get("best_areas"):
                areas = dest_info["best_areas"][:3]
                area_str = ", ".join(areas[:2]) + (f" or {areas[2]}" if len(areas) > 2 else "")
                title = f"{rec['title']} - {area_str}"

            # Enrich restaurant recommendations with local cuisine
            if rec["category"] == "restaurant" and dest_info and dest_info.get("local_cuisine"):
                dishes = dest_info["local_cuisine"][:3]
                description = f"{rec['description']} Try local specialties: {', '.join(dishes)}."

            recommendations.append(TravelRecommendation(
                category=RecommendationCategory(rec["category"]),
                title=title[:100],  # Respect max_length
                description=description[:300],
                relevance_reason=rec["relevance_reason"],
                priority_score=rec["priority_score"],
                price_range=rec.get("price_range"),
                tags=rec.get("tags", []),
            ))

        # Merge tips: destination-specific first, then generic
        tips = []
        if dest_info and dest_info.get("tips"):
            tips.extend(dest_info["tips"])
        tips.extend(profile.get("tips", []))

        # Extract best_areas and weather from destination profile
        best_areas = dest_info.get("best_areas", []) if dest_info else []
        weather_note = None
        if dest_info and dest_info.get("weather"):
            weather = dest_info["weather"]
            # Pick most relevant season note
            parts = [f"{season.capitalize()}: {desc}" for season, desc in weather.items()]
            weather_note = " | ".join(parts)

        return TripRecommendationResponse(
            destination=destination_code,
            destination_name=destination_name,
            trip_purpose=profile["label"],
            traveler_summary=traveler_summary,
            recommendations=recommendations,
            local_tips=tips,
            best_areas=best_areas,
            weather_note=weather_note,
        )

    def _recommend_with_ai(
        self,
        destination_code: str,
        destination_name: str,
        destination_country: str,
        purpose: TripPurpose,
        traveler_summary: str,
        departure_date: Optional[date],
        duration_days: Optional[int],
    ) -> TripRecommendationResponse:
        """Use Claude for destination-specific recommendations."""
        profile = TRAVELER_PROFILES.get(purpose, TRAVELER_PROFILES[TripPurpose.CITY_BREAK])

        season = ""
        if departure_date:
            month = departure_date.month
            if month in [12, 1, 2]:
                season = "winter"
            elif month in [3, 4, 5]:
                season = "spring"
            elif month in [6, 7, 8]:
                season = "summer"
            else:
                season = "autumn"

        prompt = f"""You are a travel expert recommending activities and services for a trip.

TRIP DETAILS:
- Destination: {destination_name}, {destination_country} ({destination_code})
- Travelers: {traveler_summary}
- Trip Purpose: {profile['label']}
- Traveler Needs: {', '.join(profile['needs'])}
{f'- Season: {season}' if season else ''}
{f'- Duration: {duration_days} days' if duration_days else ''}

Generate 5-7 specific recommendations for this destination. Include:
- 1-2 hotel suggestions (with area/neighborhood names specific to {destination_name})
- 1-2 restaurant recommendations (with cuisine type specific to {destination_country})
- 2-3 activities/attractions (specific to {destination_name})
- 1 practical tip

For each, provide:
- category: hotel/restaurant/attraction/activity/transport/practical_tip
- title: specific name or type (max 60 chars)
- description: what it is and why it's good (max 200 chars)
- relevance_reason: why it suits THIS traveler (max 150 chars)
- priority_score: 0-100
- price_range: approximate in EUR
- tags: 2-3 keywords

Also provide:
- local_tips: 3-4 specific tips for {destination_name}
- best_areas: 2-3 neighborhoods/areas to stay in
- weather_note: brief note about weather during travel dates

Return as JSON:
{{
  "recommendations": [...],
  "local_tips": [...],
  "best_areas": [...],
  "weather_note": "..."
}}

Return ONLY valid JSON."""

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
            timeout=20,
        )
        response.raise_for_status()
        response_json = response.json()
        text = response_json["content"][0]["text"]

        json_str = text.strip()
        if json_str.startswith("```"):
            lines = json_str.split("\n")
            json_str = "\n".join(lines[1:-1])

        data = json.loads(json_str)

        recommendations = [
            TravelRecommendation(
                category=RecommendationCategory(rec["category"]),
                title=rec["title"],
                description=rec["description"],
                relevance_reason=rec["relevance_reason"],
                priority_score=rec.get("priority_score", 75),
                price_range=rec.get("price_range"),
                tags=rec.get("tags", []),
            )
            for rec in data.get("recommendations", [])
        ]

        return TripRecommendationResponse(
            destination=destination_code,
            destination_name=destination_name,
            trip_purpose=profile["label"],
            traveler_summary=traveler_summary,
            recommendations=recommendations,
            local_tips=data.get("local_tips", profile.get("tips", [])),
            best_areas=data.get("best_areas", []),
            weather_note=data.get("weather_note"),
        )
