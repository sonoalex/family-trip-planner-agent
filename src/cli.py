"""
Command-line interface for the Family Trip Planner Agent.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional
from .config import ConfigManager, get_api_key
from .logger import setup_logger, get_log_file_path
from .exporters import ExporterFactory
from .planner import FamilyTripPlannerAgent


def create_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="AI-powered family trip planner with hotel-based itineraries",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create itinerary with default config
  python -m src.cli plan

  # Create itinerary with custom config
  python -m src.cli plan --config my_trip.yaml

  # Export to different formats
  python -m src.cli plan --export json,html,md

  # Verbose logging
  python -m src.cli plan --verbose

  # Show version
  python -m src.cli --version
        """,
    )

    # Global options
    parser.add_argument(
        "--version", action="version", version="Family Trip Planner Agent v1.0.0"
    )

    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Enable verbose logging"
    )

    parser.add_argument("--log-file", help="Log file path (default: auto-generated)")

    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Plan command
    plan_parser = subparsers.add_parser("plan", help="Create a family trip itinerary")

    plan_parser.add_argument(
        "--config",
        "-c",
        default="trip_config.yaml",
        help="Configuration file path (default: trip_config.yaml)",
    )

    plan_parser.add_argument(
        "--export",
        "-e",
        nargs="+",
        choices=["json", "csv", "markdown", "html"],
        help="Export formats (can specify multiple)",
    )

    plan_parser.add_argument(
        "--output-dir",
        default="exports",
        help="Output directory for exports (default: exports)",
    )

    plan_parser.add_argument(
        "--no-display",
        action="store_true",
        help="Skip displaying the itinerary (only export)",
    )

    # Validate command
    validate_parser = subparsers.add_parser(
        "validate", help="Validate configuration file"
    )

    validate_parser.add_argument(
        "--config",
        "-c",
        default="trip_config.yaml",
        help="Configuration file path (default: trip_config.yaml)",
    )

    # Info command
    info_parser = subparsers.add_parser("info", help="Show configuration information")

    info_parser.add_argument(
        "--config",
        "-c",
        default="trip_config.yaml",
        help="Configuration file path (default: trip_config.yaml)",
    )

    return parser


def setup_logging(args) -> None:
    """Set up logging based on command-line arguments."""
    log_level = "DEBUG" if args.verbose else "INFO"
    log_file = args.log_file or get_log_file_path()

    setup_logger(level=log_level, log_file=log_file, console_output=True)


def validate_config(config_file: str) -> bool:
    """Validate configuration file."""
    try:
        config_manager = ConfigManager(config_file)
        config_manager.load_config()
        config_manager.validate_config()
        print("✅ Configuration is valid!")
        return True
    except Exception as e:
        print(f"❌ Configuration validation failed: {e}")
        return False


def show_config_info(config_file: str) -> None:
    """Show configuration information."""
    try:
        config_manager = ConfigManager(config_file)
        config_manager.load_config()

        family = config_manager.create_family_profile()
        hotel = config_manager.create_hotel_info()
        flights = config_manager.create_flight_info()
        trip = config_manager.create_trip_requirements()

        print("📋 Configuration Information")
        print("=" * 50)
        print(f"Destination: {trip.destination}")
        print(f"Duration: {trip.duration_days} days")
        print(f"Travel Dates: {trip.travel_dates}")
        print(f"Trip Type: {trip.trip_type}")
        print()

        print("👨‍👩‍👧‍👦 Family Information")
        print(f"Adults: {family.adults}")
        print(f"Children: {', '.join(map(str, family.children))} years old")
        print(f"Budget: {family.budget_range}")
        print(f"Interests: {', '.join(family.interests)}")
        print()

        print("🏨 Hotel Information")
        print(f"Name: {hotel.name}")
        print(f"Address: {hotel.address}")
        print(f"Check-in: {hotel.check_in_time}")
        print(f"Check-out: {hotel.check_out_time}")
        print(f"Amenities: {', '.join(hotel.amenities)}")
        print()

        print("✈️ Flight Information")
        print(f"Arrival: {flights.arrival_time} at {flights.arrival_airport}")
        print(f"Departure: {flights.departure_time} from {flights.departure_airport}")
        if flights.airline:
            print(f"Airline: {flights.airline}")

    except Exception as e:
        print(f"❌ Error loading configuration: {e}")


def create_itinerary(args) -> None:
    """Create and optionally export itinerary."""
    from .logger import logger

    try:
        # Load configuration
        logger.info(f"Loading configuration from {args.config}")
        config_manager = ConfigManager(args.config)
        config_manager.load_config()
        config_manager.validate_config()

        # Get API key
        api_key = get_api_key()

        # Create planner
        planner = FamilyTripPlannerAgent(api_key)

        # Get trip data
        family = config_manager.create_family_profile()
        trip = config_manager.create_trip_requirements()
        preferences = config_manager.get_preferences()

        # Create itinerary
        logger.info("Creating detailed itinerary...")
        detailed_itinerary = planner.create_detailed_itinerary(family, trip)

        # Display itinerary if requested
        if not args.no_display:
            display_itinerary(detailed_itinerary)

        # Export if requested
        if args.export:
            export_itinerary(detailed_itinerary, args.export, args.output_dir)

        logger.info("Itinerary creation completed successfully!")

    except Exception as e:
        logger.error(f"Failed to create itinerary: {e}")
        sys.exit(1)


def display_itinerary(itinerary_data: dict) -> None:
    """Display the itinerary in a formatted way."""
    print(
        f"\n=== DETALLED FAMILY TRIP ITINERARY FOR {itinerary_data.get('destination', 'DESTINATION').upper()} ===\n"
    )

    if "detailed_itinerary" in itinerary_data:
        for day_plan in itinerary_data["detailed_itinerary"]:
            if isinstance(day_plan, dict):
                print(
                    f"📅 DAY {day_plan.get('day', 'N/A')}: {day_plan.get('theme', 'Family Fun')}"
                )
                print(f"   📍 {day_plan.get('special_considerations', '')}")
                print()

                # Show schedule
                if "schedule" in day_plan:
                    print("   🕐 SCHEDULE:")
                    for activity in day_plan["schedule"][:4]:
                        if isinstance(activity, dict):
                            print(
                                f"      {activity.get('time', 'TBD')}: {activity.get('activity', 'Activity')}"
                            )
                            print(f"         📍 {activity.get('location', 'TBD')}")
                            print(
                                f"         🚶 {activity.get('distance_from_hotel', 'TBD')}"
                            )
                            print(f"         ⏱️  {activity.get('duration', 'TBD')}")
                            print(f"         💰 {activity.get('cost', 'TBD')}")
                            if activity.get("meal_suggestion"):
                                print(
                                    f"         🍽️  {activity.get('meal_suggestion', '')}"
                                )
                            print()

                # Show meals
                if "meals" in day_plan:
                    print("   🍽️  MEALS:")
                    for meal in day_plan["meals"]:
                        if isinstance(meal, dict):
                            print(
                                f"      {meal.get('time', 'TBD')} - {meal.get('type', 'Meal').title()}"
                            )
                            print(f"         🏪 {meal.get('restaurant', 'TBD')}")
                            print(f"         📍 {meal.get('location', 'TBD')}")
                            print(
                                f"         🚶 {meal.get('distance_from_hotel', 'TBD')}"
                            )
                            print()

                print(
                    f"   💰 Daily Cost Estimate: {day_plan.get('total_cost_estimate', 'TBD')}"
                )
                print("   " + "=" * 50)
                print()

    # Show practical tips
    if "practical_tips" in itinerary_data:
        print("💡 PRACTICAL TIPS:")
        for tip in itinerary_data["practical_tips"][:3]:
            print(f"   • {tip}")
        print()

    # Show emergency info
    if "emergency_info" in itinerary_data:
        print("🚨 EMERGENCY INFORMATION:")
        emergency = itinerary_data["emergency_info"]
        print(f"   🏥 Hospital: {emergency.get('local_hospital', 'TBD')}")
        print(f"   💊 Pharmacy: {emergency.get('pharmacy', 'TBD')}")
        print(f"   📞 Emergency: {emergency.get('emergency_contacts', 'TBD')}")
        print()


def export_itinerary(itinerary_data: dict, formats: list, output_dir: str) -> None:
    """Export itinerary to specified formats."""
    from .models import DetailedItinerary
    from .logger import logger

    # Create DetailedItinerary object
    itinerary = DetailedItinerary(
        destination=itinerary_data.get("destination", ""),
        duration=itinerary_data.get("duration", 0),
        detailed_itinerary=itinerary_data.get("detailed_itinerary", []),
        practical_tips=itinerary_data.get("practical_tips", []),
        emergency_info=itinerary_data.get("emergency_info", {}),
    )

    exported_files = []

    for format_type in formats:
        try:
            exporter = ExporterFactory.create_exporter(format_type, output_dir)
            filename = exporter.export_itinerary(itinerary)
            exported_files.append(filename)
            print(f"✅ Exported to {filename}")
        except Exception as e:
            logger.error(f"Failed to export to {format_type}: {e}")

    if exported_files:
        print(
            f"\n📁 Exported {len(exported_files)} file(s) to '{output_dir}' directory"
        )


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Show help if no command provided
    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Set up logging
    setup_logging(args)

    # Execute command
    if args.command == "plan":
        create_itinerary(args)
    elif args.command == "validate":
        success = validate_config(args.config)
        sys.exit(0 if success else 1)
    elif args.command == "info":
        show_config_info(args.config)
    else:
        print(f"Unknown command: {args.command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
