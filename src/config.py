"""
Configuration management for the Family Trip Planner Agent.
"""

import os
import yaml
from typing import Dict, Optional
from pathlib import Path
from .models import FamilyProfile, HotelInfo, FlightInfo, TripRequirements

from dotenv import load_dotenv




class ConfigManager:
    """Manages configuration loading and validation."""

    def __init__(self, config_file: str = "trip_config.yaml"):
        self.config_file = config_file
        self.config_data = None

    def load_config(self) -> Optional[Dict]:
        """Load configuration from YAML file."""
        try:
            config_path = Path(self.config_file)
            if not config_path.exists():
                raise FileNotFoundError(
                    f"Configuration file '{self.config_file}' not found!"
                )

            with open(config_path, "r", encoding="utf-8") as file:
                self.config_data = yaml.safe_load(file)

            return self.config_data

        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML file: {e}")
        except Exception as e:
            raise RuntimeError(f"Error loading configuration: {e}")

    def create_family_profile(self) -> FamilyProfile:
        """Create FamilyProfile from configuration."""
        if not self.config_data:
            raise RuntimeError("Configuration not loaded. Call load_config() first.")

        family_data = self.config_data.get("family", {})

        return FamilyProfile(
            adults=family_data.get("adults", 2),
            children=family_data.get("children", []),
            budget_range=family_data.get("budget_range", "moderate"),
            interests=family_data.get("interests", []),
            dietary_restrictions=family_data.get("dietary_restrictions", []),
            mobility_needs=family_data.get("mobility_needs", []),
            preferred_accommodation=family_data.get(
                "preferred_accommodation", "family-friendly hotel"
            ),
        )

    def create_hotel_info(self) -> HotelInfo:
        """Create HotelInfo from configuration."""
        if not self.config_data:
            raise RuntimeError("Configuration not loaded. Call load_config() first.")

        hotel_data = self.config_data.get("hotel", {})

        return HotelInfo(
            name=hotel_data.get("name", ""),
            address=hotel_data.get("address", ""),
            check_in_time=hotel_data.get("check_in_time", "15:00"),
            check_out_time=hotel_data.get("check_out_time", "11:00"),
            amenities=hotel_data.get("amenities", []),
        )

    def create_flight_info(self) -> FlightInfo:
        """Create FlightInfo from configuration."""
        if not self.config_data:
            raise RuntimeError("Configuration not loaded. Call load_config() first.")

        flights_data = self.config_data.get("flights", {})

        return FlightInfo(
            arrival_airport=flights_data.get("arrival_airport", ""),
            arrival_time=flights_data.get("arrival_time", ""),
            departure_airport=flights_data.get("departure_airport", ""),
            departure_time=flights_data.get("departure_time", ""),
            airline=flights_data.get("airline", ""),
        )

    def create_trip_requirements(self) -> TripRequirements:
        """Create TripRequirements from configuration."""
        if not self.config_data:
            raise RuntimeError("Configuration not loaded. Call load_config() first.")

        trip_data = self.config_data.get("trip", {})

        return TripRequirements(
            destination=trip_data.get("destination", ""),
            duration_days=trip_data.get("duration_days", 1),
            travel_dates=trip_data.get("travel_dates", ""),
            trip_type=trip_data.get("trip_type", "cultural"),
            max_travel_time_per_day=trip_data.get("max_travel_time_per_day", 2),
            nap_time_needed=trip_data.get("nap_time_needed", True),
            child_friendly_only=trip_data.get("child_friendly_only", True),
            hotel=self.create_hotel_info(),
            flights=self.create_flight_info(),
        )

    def get_preferences(self) -> Dict:
        """Get additional preferences from configuration."""
        if not self.config_data:
            raise RuntimeError("Configuration not loaded. Call load_config() first.")

        return self.config_data.get("preferences", {})

    def validate_config(self) -> bool:
        """Validate the entire configuration."""
        try:
            # This will raise exceptions if validation fails
            self.create_family_profile()
            self.create_hotel_info()
            self.create_flight_info()
            self.create_trip_requirements()
            return True
        except Exception as e:
            raise ValueError(f"Configuration validation failed: {e}")


def get_api_key() -> str:
    load_dotenv()
    """Get OpenAI API key from environment."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your-openai-api-key-here":
        raise ValueError(
            "OpenAI API key not found. Please set the OPENAI_API_KEY environment variable "
            "or update your .env file."
        )
    return api_key
