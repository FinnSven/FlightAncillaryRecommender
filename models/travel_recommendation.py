"""
Travel recommendation models

Represents the context-aware recommendations beyond ancillaries:
hotels, restaurants, attractions, activities, and practical tips.
"""

from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field


class RecommendationCategory(str, Enum):
    HOTEL = "hotel"
    RESTAURANT = "restaurant"
    ATTRACTION = "attraction"
    ACTIVITY = "activity"
    TRANSPORT = "transport"
    PRACTICAL_TIP = "practical_tip"


class TravelRecommendation(BaseModel):
    """A single travel recommendation for the destination."""
    category: RecommendationCategory
    title: str = Field(..., max_length=100)
    description: str = Field(..., max_length=300)
    relevance_reason: str = Field(..., max_length=200)
    priority_score: float = Field(..., ge=0.0, le=100.0)
    price_range: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class TripRecommendationResponse(BaseModel):
    """Full set of recommendations for a trip."""
    destination: str
    destination_name: str
    trip_purpose: str
    traveler_summary: str
    recommendations: List[TravelRecommendation] = Field(default_factory=list)
    local_tips: List[str] = Field(default_factory=list)
    best_areas: List[str] = Field(default_factory=list)
    weather_note: Optional[str] = None
