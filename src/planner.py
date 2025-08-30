"""
Family Trip Planner Agent - Main planning logic.
"""

import json
from typing import Dict, List, Optional
from openai import OpenAI
from .models import FamilyProfile, TripRequirements, TripPlan, DetailedItinerary
from .logger import logger, log_execution_time


class FamilyTripPlannerAgent:
    """AI-powered trip planner specifically designed for families."""

    def __init__(self, api_key: str):
        """Initialize the trip planner with OpenAI API key."""
        self.client = OpenAI(api_key=api_key)
        self.conversation_history = []
        logger.info("Family Trip Planner Agent initialized")

    @log_execution_time
    def create_detailed_itinerary(
        self, family_profile: FamilyProfile, trip_requirements: TripRequirements
    ) -> Dict:
        """Create a detailed itinerary based on hotel location and flight times."""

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
        
        IMPORTANT: You MUST create {trip_requirements.duration_days} days of itinerary, one for each day of the trip.
        
        Please provide a JSON response with the following structure:
        {{
            "destination": "{trip_requirements.destination}",
            "duration": {trip_requirements.duration_days},
            "detailed_itinerary": [
                {{
                    "day": 1,
                    "date": "2025-09-20",
                    "theme": "Arrival and Introduction",
                    "special_considerations": "First day - arrival and settling in",
                    "schedule": [
                        {{
                            "time": "10:00 AM",
                            "activity": "Arrival and Check-in",
                            "location": "Hotel location",
                            "distance_from_hotel": "N/A",
                            "duration": "1 hour",
                            "cost": "Included",
                            "age_range": "All ages",
                            "description": "Check-in and settle into the hotel",
                            "tips": ["Keep it light on first day", "Let kids explore hotel"],
                            "meal_suggestion": "Hotel restaurant",
                            "transportation": "N/A",
                            "backup_option": "N/A"
                        }}
                    ],
                    "meals": [
                        {{
                            "type": "dinner",
                            "time": "7:00 PM",
                            "restaurant": "Hotel restaurant",
                            "location": "Hotel",
                            "cuisine": "Local",
                            "family_friendly_features": ["high chairs", "kids menu"],
                            "distance_from_hotel": "0 minutes"
                        }}
                    ],
                    "transportation_summary": "Minimal travel on arrival day",
                    "total_cost_estimate": "£50-£80"
                }},
                {{
                    "day": 2,
                    "date": "2025-09-21",
                    "theme": "Cultural Exploration",
                    "special_considerations": "Full day of activities",
                    "schedule": [
                        {{
                            "time": "9:00 AM",
                            "activity": "Breakfast at hotel",
                            "location": "Hotel restaurant",
                            "distance_from_hotel": "0 minutes",
                            "duration": "1 hour",
                            "cost": "Included",
                            "age_range": "All ages",
                            "description": "Start the day with breakfast",
                            "tips": ["Fuel up for the day ahead"],
                            "meal_suggestion": "Hotel breakfast",
                            "transportation": "N/A",
                            "backup_option": "N/A"
                        }}
                    ],
                    "meals": [
                        {{
                            "type": "breakfast",
                            "time": "8:30 AM",
                            "restaurant": "Hotel restaurant",
                            "location": "Hotel",
                            "cuisine": "International",
                            "family_friendly_features": ["high chairs", "kids menu"],
                            "distance_from_hotel": "0 minutes"
                        }}
                    ],
                    "transportation_summary": "Mix of walking and public transport",
                    "total_cost_estimate": "£100-£150"
                }},
                {{
                    "day": 3,
                    "date": "2025-09-22",
                    "theme": "Final Day Adventures",
                    "special_considerations": "Last day - check-out considerations",
                    "schedule": [
                        {{
                            "time": "8:00 AM",
                            "activity": "Early breakfast and check-out",
                            "location": "Hotel",
                            "distance_from_hotel": "0 minutes",
                            "duration": "1 hour",
                            "cost": "Included",
                            "age_range": "All ages",
                            "description": "Check-out and store luggage",
                            "tips": ["Pack efficiently", "Leave luggage at hotel"],
                            "meal_suggestion": "Hotel breakfast",
                            "transportation": "N/A",
                            "backup_option": "N/A"
                        }}
                    ],
                    "meals": [
                        {{
                            "type": "breakfast",
                            "time": "8:00 AM",
                            "restaurant": "Hotel restaurant",
                            "location": "Hotel",
                            "cuisine": "International",
                            "family_friendly_features": ["high chairs", "kids menu"],
                            "distance_from_hotel": "0 minutes"
                        }}
                    ],
                    "transportation_summary": "Final day activities near hotel",
                    "total_cost_estimate": "£80-£120"
                }}
            ],
            "practical_tips": [
                "Pack a light stroller for walking around the city",
                "Bring a child carrier for the younger child",
                "Always carry water and snacks for the kids"
            ],
            "emergency_info": {{
                "local_hospital": "nearest family-friendly hospital",
                "pharmacy": "24-hour pharmacy location",
                "emergency_contacts": "local emergency numbers"
            }}
        }}
        
        CRITICAL: You must generate exactly {trip_requirements.duration_days} days in the detailed_itinerary array, with realistic activities for each day based on the family profile and trip requirements.
        """

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        response = self._make_openai_request(messages, max_tokens=4000)

        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return {"error": "Failed to create detailed itinerary"}

    @log_execution_time
    def create_trip_plan(
        self, family_profile: FamilyProfile, trip_requirements: TripRequirements
    ) -> TripPlan:
        """Create a comprehensive family trip plan."""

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
            {"role": "user", "content": user_prompt},
        ]

        response = self._make_openai_request(messages, max_tokens=3000)

        try:
            trip_data = json.loads(response)
            return TripPlan(**trip_data)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse trip plan JSON: {e}")
            return TripPlan(
                destination=trip_requirements.destination,
                duration=trip_requirements.duration_days,
                itinerary=[{"error": "Failed to parse trip plan"}],
                accommodations=[],
                transportation={},
                budget_breakdown={},
                family_tips=["Please try again with your request"],
                emergency_info={},
            )

    @log_execution_time
    def get_activity_recommendations(
        self, location: str, children_ages: List[int], activity_type: str = "any"
    ) -> Dict:
        """Get specific activity recommendations for a location."""

        ages_str = ", ".join(map(str, children_ages))

        messages = [
            {
                "role": "system",
                "content": f"""You are a family activity expert. Provide activity recommendations for families 
                with children aged {ages_str}. Focus on safety, age-appropriateness, and family fun.
                Always respond in JSON format.""",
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
                }}""",
            },
        ]

        response = self._make_openai_request(messages)

        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse activity recommendations JSON: {e}")
            return {"error": "Failed to get recommendations"}

    @log_execution_time
    def optimize_travel_day(
        self, activities: List[Dict], family_profile: FamilyProfile
    ) -> Dict:
        """Optimize a day's activities based on family needs."""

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
                
                Always respond in JSON format.""",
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
                }}""",
            },
        ]

        response = self._make_openai_request(messages)

        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse optimization JSON: {e}")
            return {"error": "Failed to optimize schedule"}

    @log_execution_time
    def chat_with_agent(self, family_profile: FamilyProfile, user_message: str) -> str:
        """Interactive chat interface for trip planning questions."""

        system_prompt = self._create_system_prompt(family_profile)

        # Add user message to conversation history
        self.conversation_history.append({"role": "user", "content": user_message})

        # Build messages with conversation history
        messages = [
            {"role": "system", "content": system_prompt}
        ] + self.conversation_history

        # Get response from OpenAI
        response = self._make_openai_request(messages, max_tokens=1500)

        # Add assistant response to conversation history
        self.conversation_history.append({"role": "assistant", "content": response})

        return response

    def _create_system_prompt(self, family_profile: FamilyProfile) -> str:
        """Create a comprehensive system prompt for family trip planning."""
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
        """Make a request to OpenAI API with error handling."""
        try:
            logger.debug(
                f"Making OpenAI request with {len(messages)} messages, max_tokens={max_tokens}"
            )

            response = self.client.chat.completions.create(
                model="gpt-4", messages=messages, max_tokens=max_tokens, temperature=0.7
            )

            content = response.choices[0].message.content
            logger.debug(f"OpenAI response received, length: {len(content)}")
            return content

        except Exception as e:
            error_msg = f"Error communicating with OpenAI: {str(e)}"
            logger.error(error_msg)
            return error_msg
