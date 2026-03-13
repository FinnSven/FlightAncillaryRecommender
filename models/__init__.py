"""
Data models for Flight Ancillary Recommender
"""

from .booking import BookingRequest
from .ancillary import AncillaryRecommendation, AncillaryType

__all__ = [
    "BookingRequest",
    "AncillaryRecommendation",
    "AncillaryType",
]