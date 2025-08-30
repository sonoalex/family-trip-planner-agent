#!/usr/bin/env python3
"""
Family Trip Planner Agent - Main entry point.

This is the main entry point for the Family Trip Planner Agent.
It provides a simple interface to the modular architecture.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config import ConfigManager, get_api_key
from src.logger import setup_logger, get_log_file_path
from src.planner import FamilyTripPlannerAgent


def main():
    """Main entry point for the Family Trip Planner Agent."""
    
    # Set up logging
    logger = setup_logger(
        level='INFO',
        log_file=get_log_file_path(),
        console_output=True
    )
    
    try:
        # Get API key
        api_key = get_api_key()
        
        # Load configuration
        logger.info("Loading configuration...")
        config_manager = ConfigManager()
        config_manager.load_config()
        config_manager.validate_config()
        
        # Create planner
        planner = FamilyTripPlannerAgent(api_key)
        
        # Get trip data
        family = config_manager.create_family_profile()
        trip = config_manager.create_trip_requirements()
        preferences = config_manager.get_preferences()
        
        # Display configuration summary
        print("✅ Configuration loaded successfully!")
        print(f"   Destination: {trip.destination}")
        print(f"   Family: {family.adults} adults, {len(family.children)} children")
        print(f"   Hotel: {trip.hotel.name if trip.hotel else 'Not specified'}")
        print(f"   Duration: {trip.duration_days} days")
        if trip.flights:
            print(f"   Arrival: {trip.flights.arrival_time} at {trip.flights.arrival_airport}")
            print(f"   Departure: {trip.flights.departure_time} from {trip.flights.departure_airport}")
        print()
        
        # Create detailed itinerary
        logger.info("Creating detailed family trip itinerary...")
        detailed_itinerary = planner.create_detailed_itinerary(family, trip)
        
        # Display the detailed itinerary
        display_itinerary(detailed_itinerary)
        
        # Example of getting specific activity recommendations
        print("\n=== GETTING SPECIFIC RECOMMENDATIONS ===\n")
        museum_activities = planner.get_activity_recommendations(
            location=f"{trip.destination} museums", 
            children_ages=family.children, 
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
            f"What are some good restaurants in {trip.destination} for families with young children?"
        )
        print(f"Agent: {chat_response}")
        
        logger.info("Trip planning completed successfully!")
        
    except Exception as e:
        logger.error(f"Failed to create trip plan: {e}")
        print(f"❌ Error: {e}")
        sys.exit(1)


def display_itinerary(detailed_itinerary: dict) -> None:
    """Display the detailed itinerary in a formatted way."""
    print(f"\n=== DETALLED FAMILY TRIP ITINERARY FOR {detailed_itinerary.get('destination', 'DESTINATION').upper()} ===\n")
    
    if 'detailed_itinerary' in detailed_itinerary:
        for day_plan in detailed_itinerary['detailed_itinerary']:
            if isinstance(day_plan, dict):
                print(f"📅 DAY {day_plan.get('day', 'N/A')}: {day_plan.get('theme', 'Family Fun')}")
                print(f"   📍 {day_plan.get('special_considerations', '')}")
                print()
                
                # Show schedule
                if 'schedule' in day_plan:
                    print("   🕐 SCHEDULE:")
                    for activity in day_plan['schedule'][:4]:  # Show first 4 activities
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


if __name__ == "__main__":
    main()
