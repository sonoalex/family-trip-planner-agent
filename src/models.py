"""
Data models for the Family Trip Planner Agent.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime
import re
from enum import Enum


class BudgetLevel(Enum):
    """Budget level enumeration."""

    BUDGET = "budget"
    MODERATE = "moderate"
    LUXURY = "luxury"


class TripType(Enum):
    """Trip type enumeration."""

    ADVENTURE = "adventure"
    RELAXATION = "relaxation"
    CULTURAL = "cultural"
    EDUCATIONAL = "educational"
    MIXED = "mixed"


@dataclass
class FamilyProfile:
    """Family profile with travel preferences and constraints."""

    adults: int
    children: List[int]  # Ages of children
    budget_range: str  # "budget", "moderate", "luxury"
    interests: List[str]
    dietary_restrictions: List[str] = field(default_factory=list)
    mobility_needs: List[str] = field(default_factory=list)
    preferred_accommodation: str = "family-friendly hotel"

    def __post_init__(self):
        """Validate family profile data."""
        if self.adults < 1:
            raise ValueError("At least one adult is required")

        if not self.children:
            raise ValueError("At least one child is required")

        for age in self.children:
            if not 0 <= age <= 18:
                raise ValueError(f"Child age {age} must be between 0 and 18")

        if self.budget_range not in [b.value for b in BudgetLevel]:
            raise ValueError(
                f"Budget range must be one of: {[b.value for b in BudgetLevel]}"
            )

        if not self.interests:
            raise ValueError("At least one interest is required")


@dataclass
class FlightInfo:
    """Flight information for arrival and departure."""

    arrival_airport: str
    arrival_time: str  # Format: "YYYY-MM-DD HH:MM"
    departure_airport: str
    departure_time: str  # Format: "YYYY-MM-DD HH:MM"
    airline: str = ""

    def __post_init__(self):
        """Validate flight information."""
        self._validate_datetime_format(self.arrival_time, "arrival_time")
        self._validate_datetime_format(self.departure_time, "departure_time")

        if not self.arrival_airport.strip():
            raise ValueError("Arrival airport cannot be empty")

        if not self.departure_airport.strip():
            raise ValueError("Departure airport cannot be empty")

    def _validate_datetime_format(self, dt_str: str, field_name: str):
        """Validate datetime string format."""
        pattern = r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$"
        if not re.match(pattern, dt_str):
            raise ValueError(f"{field_name} must be in format 'YYYY-MM-DD HH:MM'")

        try:
            datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
        except ValueError as e:
            raise ValueError(f"Invalid {field_name}: {e}")


@dataclass
class HotelInfo:
    """Hotel information and location."""

    name: str
    address: str
    check_in_time: str = "15:00"
    check_out_time: str = "11:00"
    amenities: List[str] = field(default_factory=list)

    def __post_init__(self):
        """Validate hotel information."""
        if not self.name.strip():
            raise ValueError("Hotel name cannot be empty")

        if not self.address.strip():
            raise ValueError("Hotel address cannot be empty")

        self._validate_time_format(self.check_in_time, "check_in_time")
        self._validate_time_format(self.check_out_time, "check_out_time")

    def _validate_time_format(self, time_str: str, field_name: str):
        """Validate time string format."""
        pattern = r"^\d{2}:\d{2}$"
        if not re.match(pattern, time_str):
            raise ValueError(f"{field_name} must be in format 'HH:MM'")

        try:
            hour, minute = map(int, time_str.split(":"))
            if not (0 <= hour <= 23 and 0 <= minute <= 59):
                raise ValueError()
        except ValueError:
            raise ValueError(f"Invalid {field_name}: must be valid time")


@dataclass
class TripRequirements:
    """Trip requirements and constraints."""

    destination: str
    duration_days: int
    travel_dates: str
    trip_type: str  # "adventure", "relaxation", "cultural", "educational"
    max_travel_time_per_day: int = 2  # hours
    nap_time_needed: bool = True
    child_friendly_only: bool = True
    hotel: Optional[HotelInfo] = None
    flights: Optional[FlightInfo] = None

    def __post_init__(self):
        """Validate trip requirements."""
        if not self.destination.strip():
            raise ValueError("Destination cannot be empty")

        if self.duration_days < 1:
            raise ValueError("Duration must be at least 1 day")

        if not self.travel_dates.strip():
            raise ValueError("Travel dates cannot be empty")

        if self.trip_type not in [t.value for t in TripType]:
            raise ValueError(f"Trip type must be one of: {[t.value for t in TripType]}")

        if self.max_travel_time_per_day < 0:
            raise ValueError("Max travel time per day cannot be negative")


@dataclass
class TripPlan:
    """Complete trip plan structure."""

    destination: str
    duration: int
    itinerary: List[Dict]
    accommodations: List[Dict]
    transportation: Dict
    budget_breakdown: Dict
    family_tips: List[str]
    emergency_info: Dict


@dataclass
class DetailedItinerary:
    """Detailed itinerary with day-by-day planning."""

    destination: str
    duration: int
    detailed_itinerary: List[Dict]
    practical_tips: List[str]
    emergency_info: Dict
    total_cost_estimate: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
