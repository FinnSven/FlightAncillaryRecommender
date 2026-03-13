"""
Pluggable flight search client

Abstracts the flight search backend so we can swap between:
- Mock data (standalone development, demos)
- C# Flight Search API (CSharpIBE integration, later)
- Amadeus Self-Service API (production, later)

This is the Strategy pattern in action - same interface,
different implementations swapped via configuration.
"""

from abc import ABC, abstractmethod
from typing import Optional
import os
import httpx

from models.flight import FlightSearchRequest, FlightSearchResult
from services.mock_flights import search_flights as mock_search


class FlightSearchBackend(ABC):
    """Base class for flight search backends."""

    @abstractmethod
    def search(self, request: FlightSearchRequest) -> FlightSearchResult:
        """Search for flights."""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Backend name for logging/display."""
        pass


class MockFlightBackend(FlightSearchBackend):
    """Uses locally generated mock data. No external calls."""

    def search(self, request: FlightSearchRequest) -> FlightSearchResult:
        return mock_search(request)

    @property
    def name(self) -> str:
        return "mock"


class CSharpApiBackend(FlightSearchBackend):
    """
    Calls the C# Flight Search API (built during CSharpIBE walkthrough).

    Not implemented yet - placeholder for Phase 2 integration.
    Falls back to mock if the C# service is unavailable.
    """

    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.client = httpx.Client(timeout=10.0)

    def search(self, request: FlightSearchRequest) -> FlightSearchResult:
        try:
            response = self.client.get(
                f"{self.base_url}/api/flights/search",
                params={
                    "origin": request.origin,
                    "destination": request.destination,
                    "departureDate": request.departure_date.isoformat(),
                    "returnDate": request.return_date.isoformat() if request.return_date else None,
                    "adults": request.adults,
                    "children": request.children,
                    "cabinClass": request.cabin_class.value,
                },
            )
            response.raise_for_status()
            # TODO: Map C# API response to FlightSearchResult
            # For now, fall back to mock
            print(f"C# API returned {response.status_code}, but mapping not yet implemented")
            return mock_search(request)
        except Exception as e:
            print(f"C# API unavailable ({e}), falling back to mock data")
            return mock_search(request)

    @property
    def name(self) -> str:
        return "csharp_api"


class FlightSearchClient:
    """
    Main client used by the application.

    Selects backend based on configuration.
    """

    def __init__(self):
        backend_type = os.getenv("FLIGHT_SEARCH_BACKEND", "mock")
        csharp_url = os.getenv("CSHARP_API_URL", "http://localhost:5000")

        if backend_type == "csharp":
            self._backend = CSharpApiBackend(base_url=csharp_url)
        else:
            self._backend = MockFlightBackend()

        print(f"Flight search backend: {self._backend.name}")

    def search(self, request: FlightSearchRequest) -> FlightSearchResult:
        """Search for flights using the configured backend."""
        result = self._backend.search(request)
        return result

    @property
    def backend_name(self) -> str:
        return self._backend.name
