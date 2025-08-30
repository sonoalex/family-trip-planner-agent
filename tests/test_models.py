"""
Unit tests for the models module.
"""

import pytest
from src.models import (
    FamilyProfile, 
    HotelInfo, 
    FlightInfo, 
    TripRequirements,
    BudgetLevel,
    TripType
)


class TestFamilyProfile:
    """Test FamilyProfile class."""
    
    def test_valid_family_profile(self):
        """Test creating a valid family profile."""
        profile = FamilyProfile(
            adults=2,
            children=[3, 5],
            budget_range="moderate",
            interests=["museums", "outdoor activities"]
        )
        
        assert profile.adults == 2
        assert profile.children == [3, 5]
        assert profile.budget_range == "moderate"
        assert profile.interests == ["museums", "outdoor activities"]
    
    def test_invalid_adults(self):
        """Test that invalid number of adults raises error."""
        with pytest.raises(ValueError, match="At least one adult is required"):
            FamilyProfile(
                adults=0,
                children=[3, 5],
                budget_range="moderate",
                interests=["museums"]
            )
    
    def test_invalid_children_ages(self):
        """Test that invalid child ages raise error."""
        with pytest.raises(ValueError, match="Child age 25 must be between 0 and 18"):
            FamilyProfile(
                adults=2,
                children=[3, 25],
                budget_range="moderate",
                interests=["museums"]
            )
    
    def test_invalid_budget_range(self):
        """Test that invalid budget range raises error."""
        with pytest.raises(ValueError, match="Budget range must be one of"):
            FamilyProfile(
                adults=2,
                children=[3, 5],
                budget_range="invalid",
                interests=["museums"]
            )
    
    def test_empty_interests(self):
        """Test that empty interests raises error."""
        with pytest.raises(ValueError, match="At least one interest is required"):
            FamilyProfile(
                adults=2,
                children=[3, 5],
                budget_range="moderate",
                interests=[]
            )


class TestHotelInfo:
    """Test HotelInfo class."""
    
    def test_valid_hotel_info(self):
        """Test creating a valid hotel info."""
        hotel = HotelInfo(
            name="Test Hotel",
            address="123 Test St",
            check_in_time="15:00",
            check_out_time="11:00",
            amenities=["pool", "wifi"]
        )
        
        assert hotel.name == "Test Hotel"
        assert hotel.address == "123 Test St"
        assert hotel.check_in_time == "15:00"
        assert hotel.check_out_time == "11:00"
        assert hotel.amenities == ["pool", "wifi"]
    
    def test_empty_name(self):
        """Test that empty name raises error."""
        with pytest.raises(ValueError, match="Hotel name cannot be empty"):
            HotelInfo(
                name="",
                address="123 Test St"
            )
    
    def test_invalid_time_format(self):
        """Test that invalid time format raises error."""
        with pytest.raises(ValueError, match="check_in_time must be in format"):
            HotelInfo(
                name="Test Hotel",
                address="123 Test St",
                check_in_time="15:30:00"
            )


class TestFlightInfo:
    """Test FlightInfo class."""
    
    def test_valid_flight_info(self):
        """Test creating a valid flight info."""
        flight = FlightInfo(
            arrival_airport="LHR",
            arrival_time="2025-01-01 14:30",
            departure_airport="LHR",
            departure_time="2025-01-05 16:45",
            airline="British Airways"
        )
        
        assert flight.arrival_airport == "LHR"
        assert flight.arrival_time == "2025-01-01 14:30"
        assert flight.departure_airport == "LHR"
        assert flight.departure_time == "2025-01-05 16:45"
        assert flight.airline == "British Airways"
    
    def test_invalid_datetime_format(self):
        """Test that invalid datetime format raises error."""
        with pytest.raises(ValueError, match="arrival_time must be in format"):
            FlightInfo(
                arrival_airport="LHR",
                arrival_time="2025/01/01 14:30",
                departure_airport="LHR",
                departure_time="2025-01-05 16:45"
            )


class TestTripRequirements:
    """Test TripRequirements class."""
    
    def test_valid_trip_requirements(self):
        """Test creating valid trip requirements."""
        trip = TripRequirements(
            destination="London, UK",
            duration_days=3,
            travel_dates="January 1-5, 2025",
            trip_type="cultural"
        )
        
        assert trip.destination == "London, UK"
        assert trip.duration_days == 3
        assert trip.travel_dates == "January 1-5, 2025"
        assert trip.trip_type == "cultural"
    
    def test_invalid_duration(self):
        """Test that invalid duration raises error."""
        with pytest.raises(ValueError, match="Duration must be at least 1 day"):
            TripRequirements(
                destination="London, UK",
                duration_days=0,
                travel_dates="January 1-5, 2025",
                trip_type="cultural"
            )
    
    def test_invalid_trip_type(self):
        """Test that invalid trip type raises error."""
        with pytest.raises(ValueError, match="Trip type must be one of"):
            TripRequirements(
                destination="London, UK",
                duration_days=3,
                travel_dates="January 1-5, 2025",
                trip_type="invalid"
            )


class TestEnums:
    """Test enumeration classes."""
    
    def test_budget_level_enum(self):
        """Test BudgetLevel enum values."""
        assert BudgetLevel.BUDGET.value == "budget"
        assert BudgetLevel.MODERATE.value == "moderate"
        assert BudgetLevel.LUXURY.value == "luxury"
    
    def test_trip_type_enum(self):
        """Test TripType enum values."""
        assert TripType.ADVENTURE.value == "adventure"
        assert TripType.RELAXATION.value == "relaxation"
        assert TripType.CULTURAL.value == "cultural"
        assert TripType.EDUCATIONAL.value == "educational"
        assert TripType.MIXED.value == "mixed"
