"""
Booking request data model
"""

from datetime import date
from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class TripType(str, Enum):
    """Type of trip"""
    ROUND_TRIP = "round_trip"
    ONE_WAY = "one_way"
    MULTI_CITY = "multi_city"


class TravellerType(str, Enum):
    """Type of traveller"""
    ADULT = "adult"
    CHILD = "child"
    INFANT = "infant"


class BookingRequest(BaseModel):
    """
    Represents a flight booking request

    Used to gather context for personalized ancillary recommendations
    """

    # Flight details
    origin: str = Field(
        ...,
        description="Origin airport code (e.g., ARN, CPH, GOT)",
        min_length=3,
        max_length=3
    )

    destination: str = Field(
        ...,
        description="Destination airport code (e.g., BCN, LHR, JFK)",
        min_length=3,
        max_length=3
    )

    departure_date: date = Field(
        ...,
        description="Departure date"
    )

    return_date: Optional[date] = Field(
        None,
        description="Return date (for round trips)"
    )

    trip_type: TripType = Field(
        default=TripType.ROUND_TRIP,
        description="Type of trip"
    )

    # Traveller details
    traveller_count: int = Field(
        ...,
        description="Total number of travellers",
        ge=1,
        le=9
    )

    traveller_ages: List[int] = Field(
        ...,
        description="Ages of all travellers",
        min_length=1,
        max_length=9
    )

    # Optional context
    booking_class: Optional[str] = Field(
        default="economy",
        description="Booking class (economy, premium_economy, business, first)"
    )

    purpose: Optional[str] = Field(
        default=None,
        description="Trip purpose (leisure, business, family, adventure)"
    )

    @field_validator('traveller_ages')
    @classmethod
    def validate_traveller_ages(cls, v, info):
        """Validate that traveller count matches age list length"""
        traveller_count = info.data.get('traveller_count')
        if traveller_count and len(v) != traveller_count:
            raise ValueError(
                f"Number of ages ({len(v)}) must match traveller_count ({traveller_count})"
            )
        return v

    @field_validator('return_date')
    @classmethod
    def validate_return_date(cls, v, info):
        """Validate return date is after departure date"""
        departure_date = info.data.get('departure_date')
        if v and departure_date and v < departure_date:
            raise ValueError("Return date must be after departure date")
        return v

    @property
    def has_children(self) -> bool:
        """Check if booking includes children"""
        return any(age < 18 for age in self.traveller_ages)

    @property
    def has_infants(self) -> bool:
        """Check if booking includes infants"""
        return any(age < 2 for age in self.traveller_ages)

    @property
    def is_family_trip(self) -> bool:
        """Determine if this is likely a family trip"""
        return self.traveller_count >= 3 and self.has_children

    @property
    def trip_duration_days(self) -> Optional[int]:
        """Calculate trip duration in days"""
        if self.return_date and self.departure_date:
            return (self.return_date - self.departure_date).days
        return None

    class Config:
        json_schema_extra = {
            "example": {
                "origin": "ARN",
                "destination": "BCN",
                "departure_date": "2025-07-15",
                "return_date": "2025-07-22",
                "trip_type": "round_trip",
                "traveller_count": 4,
                "traveller_ages": [35, 33, 8, 5],
                "booking_class": "economy",
                "purpose": "family_vacation"
            }
        }