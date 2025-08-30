import os
import json
import yaml
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import openai
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

@dataclass
class FamilyProfile:
    """Family profile with travel preferences and constraints"""
    adults: int
    children: List[int]  # Ages of children
    budget_range: str  # "budget", "moderate", "luxury"
    interests: List[str]
    dietary_restrictions: List[str] = None
    mobility_needs: List[str] = None
    preferred_accommodation: str = "family-friendly hotel"

@dataclass
class FlightInfo:
    """Flight information for arrival and departure"""
    arrival_airport: str
    arrival_time: str  # Format: "YYYY-MM-DD HH:MM"
    departure_airport: str
    departure_time: str  # Format: "YYYY-MM-DD HH:MM"
    airline: str = ""

@dataclass
class HotelInfo:
    """Hotel information and location"""
    name: str
    address: str
    check_in_time: str = "15:00"
    check_out_time: str = "11:00"
    amenities: List[str] = None

@dataclass
class TripRequirements:
    """Trip requirements and constraints"""
    destination: str
    duration_days: int
    travel_dates: str
    trip_type: str  # "adventure", "relaxation", "cultural", "educational"
    max_travel_time_per_day: int = 2  # hours
    nap_time_needed: bool = True
    child_friendly_only: bool = True
    hotel: HotelInfo = None
    flights: FlightInfo = None

@dataclass
class TripPlan:
    """Complete trip plan structure"""
    destination: str
    duration: int
    itinerary: List[Dict]
    accommodations: List[Dict]
    transportation: Dict
    budget_breakdown: Dict
    family_tips: List[str]
    emergency_info: Dict

class FamilyTripPlannerAgent:
    """AI-powered trip planner specifically designed for families"""
    
    def __init__(self, api_key: str):
        """Initialize the trip planner with OpenAI API key"""
        self.client = OpenAI(api_key=api_key)
        self.conversation_history = []
        
    def _create_system_prompt(self, family_profile: FamilyProfile) -> str:
        """Create a comprehensive system prompt for family trip planning"""
        return f"""You are a family travel expert specializing in planning trips for families with children. 
        
FAMILY PROFILE:
- Adults: {family_profile.adults}
- Children ages: {', '.join(map(str, family_profile.children))}
- Budget: {family_profile.budget_range}
- Interests: {', '.join(family_profile.interests)}
- Dietary restrictions: {family_profile.dietary_restrictions or 'None'}
- Mobility needs: {family_profile.mobility_needs or 'None'}
- Preferred accommodation: {family_profile.preferred_accommodation}

FAMILY TRAVEL EXPERTISE:
- Prioritize child-friendly activities and venues
- Consider nap times and meal schedules
- Include backup indoor activities for weather
- Suggest age-appropriate attractions
- Factor in travel time between activities
- Include rest periods in daily schedules
- Recommend family-friendly restaurants
- Consider safety and accessibility
- Provide practical tips for traveling with children

RESPONSE FORMAT:
Always respond in valid JSON format with detailed, practical recommendations.
Include specific venue names, addresses, operating hours, and age recommendations when possible.
Provide alternative options for different weather conditions or child moods.
"""

    def _make_openai_request(self, messages: List[Dict], max_tokens: int = 2000) -> str:
        """Make a request to OpenAI API with error handling"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error communicating with OpenAI: {str(e)}"

    def create_trip_plan(self, family_profile: FamilyProfile, trip_requirements: TripRequirements) -> TripPlan:
        """Create a comprehensive family trip plan"""
        
        system_prompt = self._create_system_prompt(family_profile)
        
        user_prompt = f"""
        Create a detailed family trip plan with the following requirements:
        
        TRIP DETAILS:
        - Destination: {trip_requirements.destination}
        - Duration: {trip_requirements.duration_days} days
        - Travel dates: {trip_requirements.travel_dates}
        - Trip type: {trip_requirements.trip_type}
        - Max travel time per day: {trip_requirements.max_travel_time_per_day} hours
        - Nap time needed: {trip_requirements.nap_time_needed}
        - Child-friendly only: {trip_requirements.child_friendly_only}
        
        Please provide a JSON response with the following structure:
        {{
            "destination": "destination name",
            "duration": number_of_days,
            "itinerary": [
                {{
                    "day": 1,
                    "theme": "day theme",
                    "activities": [
                        {{
                            "time": "09:00 AM",
                            "activity": "activity name",
                            "location": "specific address",
                            "duration": "2 hours",
                            "age_range": "3-12 years",
                            "description": "detailed description",
                            "tips": ["practical tip 1", "practical tip 2"],
                            "backup_option": "alternative if weather/mood issues"
                        }}
                    ]
                }}
            ],
            "accommodations": [
                {{
                    "name": "hotel name",
                    "type": "family hotel/vacation rental",
                    "location": "address",
                    "family_amenities": ["pool", "kids club", "kitchenette"],
                    "price_range": "budget estimate",
                    "booking_tips": ["tip 1", "tip 2"]
                }}
            ],
            "transportation": {{
                "arrival": "transportation method and tips",
                "local": "getting around with family",
                "car_rental_needed": true/false,
                "public_transport_tips": ["tip 1", "tip 2"]
            }},
            "budget_breakdown": {{
                "accommodation": "estimate",
                "activities": "estimate",
                "meals": "estimate",
                "transportation": "estimate",
                "total_estimate": "total range"
            }},
            "family_tips": [
                "packing tip 1",
                "travel day tip 2",
                "destination-specific tip 3"
            ],
            "emergency_info": {{
                "local_hospital": "nearest family-friendly hospital",
                "pharmacy": "24-hour pharmacy location",
                "emergency_contacts": "local emergency numbers",
                "family_resources": "local family support services"
            }}
        }}
        """
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = self._make_openai_request(messages, max_tokens=3000)
        
        try:
            trip_data = json.loads(response)
            return TripPlan(**trip_data)
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return TripPlan(
                destination=trip_requirements.destination,
                duration=trip_requirements.duration_days,
                itinerary=[{"error": "Failed to parse trip plan"}],
                accommodations=[],
                transportation={},
                budget_breakdown={},
                family_tips=["Please try again with your request"],
                emergency_info={}
            )

    def get_activity_recommendations(self, location: str, children_ages: List[int], activity_type: str = "any") -> Dict:
        """Get specific activity recommendations for a location"""
        
        ages_str = ", ".join(map(str, children_ages))
        
        messages = [
            {
                "role": "system", 
                "content": f"""You are a family activity expert. Provide activity recommendations for families 
                with children aged {ages_str}. Focus on safety, age-appropriateness, and family fun.
                Always respond in JSON format."""
            },
            {
                "role": "user", 
                "content": f"""Recommend {activity_type} activities in {location} for children aged {ages_str}. 
                
                Provide response in this JSON format:
                {{
                    "location": "{location}",
                    "activity_type": "{activity_type}",
                    "recommendations": [
                        {{
                            "name": "activity name",
                            "description": "detailed description",
                            "address": "full address",
                            "age_range": "recommended ages",
                            "duration": "typical visit duration",
                            "cost": "approximate cost",
                            "best_time": "best time to visit",
                            "tips": ["tip 1", "tip 2"],
                            "nearby_amenities": ["restroom", "food", "parking"]
                        }}
                    ]
                }}"""
            }
        ]
        
        response = self._make_openai_request(messages)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to get recommendations"}

    def create_detailed_itinerary(self, family_profile: FamilyProfile, trip_requirements: TripRequirements) -> Dict:
        """Create a detailed itinerary based on hotel location and flight times"""
        
        hotel_info = ""
        flight_info = ""
        
        if trip_requirements.hotel:
            hotel_info = f"""
            HOTEL INFORMATION:
            - Name: {trip_requirements.hotel.name}
            - Address: {trip_requirements.hotel.address}
            - Check-in: {trip_requirements.hotel.check_in_time}
            - Check-out: {trip_requirements.hotel.check_out_time}
            - Amenities: {', '.join(trip_requirements.hotel.amenities) if trip_requirements.hotel.amenities else 'Standard amenities'}
            """
        
        if trip_requirements.flights:
            flight_info = f"""
            FLIGHT INFORMATION:
            - Arrival: {trip_requirements.flights.arrival_airport} at {trip_requirements.flights.arrival_time}
            - Departure: {trip_requirements.flights.departure_airport} at {trip_requirements.flights.departure_time}
            - Airline: {trip_requirements.flights.airline}
            """
        
        system_prompt = f"""You are an expert family travel planner specializing in creating detailed, practical itineraries.

FAMILY PROFILE:
- Adults: {family_profile.adults}
- Children ages: {', '.join(map(str, family_profile.children))}
- Budget: {family_profile.budget_range}
- Interests: {', '.join(family_profile.interests)}
- Dietary restrictions: {family_profile.dietary_restrictions or 'None'}

PLANNING REQUIREMENTS:
- Consider hotel location as the base for all activities
- Factor in travel time from hotel to each activity
- Include meal times (breakfast 8-9am, lunch 12-1pm, dinner 6-7pm)
- Consider flight arrival/departure times for first/last day
- Include rest periods and nap times for children
- Suggest family-friendly restaurants near activities
- Provide transportation options between locations
- Include backup indoor activities for weather

{hotel_info}
{flight_info}

Always respond in valid JSON format with practical, detailed recommendations."""
        
        user_prompt = f"""
        Create a detailed daily itinerary for a family trip to {trip_requirements.destination} with the following requirements:
        
        TRIP DETAILS:
        - Duration: {trip_requirements.duration_days} days
        - Trip type: {trip_requirements.trip_type}
        - Max travel time per day: {trip_requirements.max_travel_time_per_day} hours
        - Child-friendly only: {trip_requirements.child_friendly_only}
        
        Please provide a JSON response with the following structure:
        {{
            "destination": "{trip_requirements.destination}",
            "duration": {trip_requirements.duration_days},
            "detailed_itinerary": [
                {{
                    "day": 1,
                    "date": "YYYY-MM-DD",
                    "theme": "day theme",
                    "special_considerations": "arrival day considerations",
                    "schedule": [
                        {{
                            "time": "09:00 AM",
                            "activity": "activity name",
                            "location": "specific address",
                            "distance_from_hotel": "10 minutes walk",
                            "duration": "2 hours",
                            "cost": "approximate cost",
                            "age_range": "3-12 years",
                            "description": "detailed description",
                            "tips": ["practical tip 1", "practical tip 2"],
                            "meal_suggestion": "restaurant name and type",
                            "transportation": "how to get there from hotel",
                            "backup_option": "alternative if weather/mood issues"
                        }}
                    ],
                    "meals": [
                        {{
                            "type": "breakfast/lunch/dinner",
                            "time": "08:30 AM",
                            "restaurant": "restaurant name",
                            "location": "address",
                            "cuisine": "type of food",
                            "family_friendly_features": ["high chairs", "kids menu"],
                            "distance_from_hotel": "5 minutes walk"
                        }}
                    ],
                    "transportation_summary": "summary of transportation for the day",
                    "total_cost_estimate": "daily cost estimate"
                }}
            ],
            "practical_tips": [
                "packing tip 1",
                "travel day tip 2",
                "destination-specific tip 3"
            ],
            "emergency_info": {{
                "local_hospital": "nearest family-friendly hospital",
                "pharmacy": "24-hour pharmacy location",
                "emergency_contacts": "local emergency numbers"
            }}
        }}
        """
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = self._make_openai_request(messages, max_tokens=4000)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to create detailed itinerary"}

    def optimize_travel_day(self, activities: List[Dict], family_profile: FamilyProfile) -> Dict:
        """Optimize a day's activities based on family needs"""
        
        activities_json = json.dumps(activities, indent=2)
        
        messages = [
            {
                "role": "system",
                "content": f"""You are a family travel optimizer. Consider these family needs:
                - Children ages: {', '.join(map(str, family_profile.children))}
                - Nap times needed for children under 5
                - Meal times (breakfast 8-9am, lunch 12-1pm, dinner 6-7pm)
                - Maximum 2 hours travel time per day
                - Rest periods between activities
                - Weather backup plans
                
                Always respond in JSON format."""
            },
            {
                "role": "user",
                "content": f"""Optimize this day's activities for a family:
                
                {activities_json}
                
                Provide an optimized schedule in this JSON format:
                {{
                    "optimized_schedule": [
                        {{
                            "time": "09:00 AM",
                            "activity": "activity name",
                            "duration": "1 hour",
                            "travel_time_to_next": "15 minutes",
                            "family_considerations": "why this timing works for families"
                        }}
                    ],
                    "optimization_notes": [
                        "note about schedule optimization",
                        "family-specific considerations"
                    ],
                    "backup_plans": [
                        "indoor alternative if weather is bad",
                        "shorter activity if kids are tired"
                    ]
                }}"""
            }
        ]
        
        response = self._make_openai_request(messages)
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to optimize schedule"}

    def chat_with_agent(self, family_profile: FamilyProfile, user_message: str) -> str:
        """Interactive chat interface for trip planning questions"""
        
        system_prompt = self._create_system_prompt(family_profile)
        
        # Add user message to conversation history
        self.conversation_history.append({"role": "user", "content": user_message})
        
        # Build messages with conversation history
        messages = [{"role": "system", "content": system_prompt}] + self.conversation_history
        
        # Get response from OpenAI
        response = self._make_openai_request(messages, max_tokens=1500)
        
        # Add assistant response to conversation history
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return response

def load_config_from_yaml(config_file: str = "trip_config.yaml"):
    """Load trip configuration from YAML file"""
    try:
        with open(config_file, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        
        # Create FamilyProfile
        family_data = config.get('family', {})
        family = FamilyProfile(
            adults=family_data.get('adults', 2),
            children=family_data.get('children', []),
            budget_range=family_data.get('budget_range', 'moderate'),
            interests=family_data.get('interests', []),
            dietary_restrictions=family_data.get('dietary_restrictions', []),
            mobility_needs=family_data.get('mobility_needs', []),
            preferred_accommodation=family_data.get('preferred_accommodation', 'family-friendly hotel')
        )
        
        # Create HotelInfo
        hotel_data = config.get('hotel', {})
        hotel = HotelInfo(
            name=hotel_data.get('name', ''),
            address=hotel_data.get('address', ''),
            check_in_time=hotel_data.get('check_in_time', '15:00'),
            check_out_time=hotel_data.get('check_out_time', '11:00'),
            amenities=hotel_data.get('amenities', [])
        )
        
        # Create FlightInfo
        flights_data = config.get('flights', {})
        flights = FlightInfo(
            arrival_airport=flights_data.get('arrival_airport', ''),
            arrival_time=flights_data.get('arrival_time', ''),
            departure_airport=flights_data.get('departure_airport', ''),
            departure_time=flights_data.get('departure_time', ''),
            airline=flights_data.get('airline', '')
        )
        
        # Create TripRequirements
        trip_data = config.get('trip', {})
        trip = TripRequirements(
            destination=trip_data.get('destination', ''),
            duration_days=trip_data.get('duration_days', 1),
            travel_dates=trip_data.get('travel_dates', ''),
            trip_type=trip_data.get('trip_type', 'cultural'),
            max_travel_time_per_day=trip_data.get('max_travel_time_per_day', 2),
            nap_time_needed=trip_data.get('nap_time_needed', True),
            child_friendly_only=trip_data.get('child_friendly_only', True),
            hotel=hotel,
            flights=flights
        )
        
        return {
            'family': family,
            'hotel': hotel,
            'flights': flights,
            'trip': trip,
            'preferences': config.get('preferences', {})
        }
        
    except FileNotFoundError:
        print(f"❌ Configuration file '{config_file}' not found!")
        print("Please create a 'trip_config.yaml' file with your trip details.")
        return None
    except yaml.YAMLError as e:
        print(f"❌ Error parsing YAML file: {e}")
        return None
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        return None



def main():
    """Family Trip Planner Agent - Loads configuration from YAML file"""
    
    # Initialize with your OpenAI API key
    API_KEY = os.getenv("OPENAI_API_KEY", "your-openai-api-key-here")
    
    if API_KEY == "your-openai-api-key-here":
        print("Please set your OPENAI_API_KEY environment variable or update the API_KEY variable")
        return
    
    # Create the trip planner agent
    planner = FamilyTripPlannerAgent(API_KEY)
    
    # Load configuration from YAML
    print("📁 Loading configuration from 'trip_config.yaml'...")
    config_data = load_config_from_yaml()
    
    if config_data is None:
        print("❌ Failed to load configuration. Please check your YAML file.")
        return
    
    family = config_data['family']
    hotel = config_data['hotel']
    flights = config_data['flights']
    trip = config_data['trip']
    preferences = config_data.get('preferences', {})
    
    print("✅ Configuration loaded successfully!")
    print(f"   Destination: {trip.destination}")
    print(f"   Family: {family.adults} adults, {len(family.children)} children")
    print(f"   Hotel: {hotel.name}")
    print(f"   Duration: {trip.duration_days} days")
    print(f"   Arrival: {flights.arrival_time} at {flights.arrival_airport}")
    print(f"   Departure: {flights.departure_time} from {flights.departure_airport}")
    print()
    
    print("Creating detailed family trip itinerary...")
    
    # Create detailed itinerary based on hotel location and flight times
    detailed_itinerary = planner.create_detailed_itinerary(family, trip)
    
    # Display the detailed itinerary
    print(f"\n=== DETALLED FAMILY TRIP ITINERARY FOR {detailed_itinerary.get('destination', 'LONDON').upper()} ===\n")
    
    if 'detailed_itinerary' in detailed_itinerary:
        for day_plan in detailed_itinerary['detailed_itinerary']:
            if isinstance(day_plan, dict):
                print(f"📅 DAY {day_plan.get('day', 'N/A')}: {day_plan.get('theme', 'Family Fun')}")
                print(f"   📍 {day_plan.get('special_considerations', '')}")
                print()
                
                # Show schedule
                if 'schedule' in day_plan:
                    print("   🕐 SCHEDULE:")
                    for activity in day_plan['schedule'][:4]:  # Show first 3 activities
                        if isinstance(activity, dict):
                            print(f"      {activity.get('time', 'TBD')}: {activity.get('activity', 'Activity')}")
                            print(f"         📍 {activity.get('location', 'TBD')}")
                            print(f"         🚶 {activity.get('distance_from_hotel', 'TBD')}")
                            print(f"         ⏱️  {activity.get('duration', 'TBD')}")
                            print(f"         💰 {activity.get('cost', 'TBD')}")
                            if activity.get('meal_suggestion'):
                                print(f"         🍽️  {activity.get('meal_suggestion', '')}")
                            print()
                
                # Show meals
                if 'meals' in day_plan:
                    print("   🍽️  MEALS:")
                    for meal in day_plan['meals']:
                        if isinstance(meal, dict):
                            print(f"      {meal.get('time', 'TBD')} - {meal.get('type', 'Meal').title()}")
                            print(f"         🏪 {meal.get('restaurant', 'TBD')}")
                            print(f"         📍 {meal.get('location', 'TBD')}")
                            print(f"         🚶 {meal.get('distance_from_hotel', 'TBD')}")
                            print()
                
                print(f"   💰 Daily Cost Estimate: {day_plan.get('total_cost_estimate', 'TBD')}")
                print("   " + "="*50)
                print()
    
    # Show practical tips
    if 'practical_tips' in detailed_itinerary:
        print("💡 PRACTICAL TIPS:")
        for tip in detailed_itinerary['practical_tips'][:3]:
            print(f"   • {tip}")
        print()
    
    # Show emergency info
    if 'emergency_info' in detailed_itinerary:
        print("🚨 EMERGENCY INFORMATION:")
        emergency = detailed_itinerary['emergency_info']
        print(f"   🏥 Hospital: {emergency.get('local_hospital', 'TBD')}")
        print(f"   💊 Pharmacy: {emergency.get('pharmacy', 'TBD')}")
        print(f"   📞 Emergency: {emergency.get('emergency_contacts', 'TBD')}")
        print()
    
    # Example of getting specific activity recommendations
    print("\n=== GETTING SPECIFIC RECOMMENDATIONS ===\n")
    museum_activities = planner.get_activity_recommendations(
        location="London city museums", 
        children_ages=[3, 5], 
        activity_type="museum"
    )
    
    if isinstance(museum_activities, dict) and 'recommendations' in museum_activities:
        print("Museum Activities:")
        for activity in museum_activities['recommendations'][:2]:
            if isinstance(activity, dict):
                print(f"- {activity.get('name', 'Museum Activity')}")
                print(f"  {activity.get('description', 'Museum activity for families')}")
                print()
    
    # Example of interactive chat
    print("\n=== INTERACTIVE CHAT ===\n")
    chat_response = planner.chat_with_agent(
        family, 
        "What are some good restaurants in London old city for families with young children?"
    )
    print(f"Agent: {chat_response}")

if __name__ == "__main__":
    main()