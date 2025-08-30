"""
Export functionality for trip plans and itineraries.
"""

import json
import csv
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
from .models import DetailedItinerary, TripPlan
from .logger import logger


class BaseExporter:
    """Base class for exporters."""

    def __init__(self, output_dir: str = "exports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def _get_filename(self, prefix: str, extension: str) -> str:
        """Generate filename with timestamp."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return str(self.output_dir / f"{prefix}_{timestamp}.{extension}")


class JSONExporter(BaseExporter):
    """Export trip data to JSON format."""

    def export_itinerary(self, itinerary: DetailedItinerary) -> str:
        """Export detailed itinerary to JSON."""
        filename = self._get_filename("itinerary", "json")

        data = {
            "destination": itinerary.destination,
            "duration": itinerary.duration,
            "detailed_itinerary": itinerary.detailed_itinerary,
            "practical_tips": itinerary.practical_tips,
            "emergency_info": itinerary.emergency_info,
            "total_cost_estimate": itinerary.total_cost_estimate,
            "created_at": itinerary.created_at.isoformat(),
            "export_info": {
                "exported_at": datetime.now().isoformat(),
                "format": "json",
                "version": "1.0",
            },
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Exported itinerary to {filename}")
        return filename

    def export_trip_plan(self, trip_plan: TripPlan) -> str:
        """Export trip plan to JSON."""
        filename = self._get_filename("trip_plan", "json")

        data = {
            "destination": trip_plan.destination,
            "duration": trip_plan.duration,
            "itinerary": trip_plan.itinerary,
            "accommodations": trip_plan.accommodations,
            "transportation": trip_plan.transportation,
            "budget_breakdown": trip_plan.budget_breakdown,
            "family_tips": trip_plan.family_tips,
            "emergency_info": trip_plan.emergency_info,
            "export_info": {
                "exported_at": datetime.now().isoformat(),
                "format": "json",
                "version": "1.0",
            },
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Exported trip plan to {filename}")
        return filename


class CSVExporter(BaseExporter):
    """Export trip data to CSV format."""

    def export_itinerary(self, itinerary: DetailedItinerary) -> str:
        """Export detailed itinerary to CSV."""
        filename = self._get_filename("itinerary", "csv")

        with open(filename, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)

            # Write header
            writer.writerow(
                [
                    "Day",
                    "Date",
                    "Theme",
                    "Time",
                    "Activity",
                    "Location",
                    "Distance from Hotel",
                    "Duration",
                    "Cost",
                    "Meal Suggestion",
                ]
            )

            # Write data
            for day_plan in itinerary.detailed_itinerary:
                day = day_plan.get("day", "")
                date = day_plan.get("date", "")
                theme = day_plan.get("theme", "")

                for activity in day_plan.get("schedule", []):
                    writer.writerow(
                        [
                            day,
                            date,
                            theme,
                            activity.get("time", ""),
                            activity.get("activity", ""),
                            activity.get("location", ""),
                            activity.get("distance_from_hotel", ""),
                            activity.get("duration", ""),
                            activity.get("cost", ""),
                            activity.get("meal_suggestion", ""),
                        ]
                    )

        logger.info(f"Exported itinerary to {filename}")
        return filename


class MarkdownExporter(BaseExporter):
    """Export trip data to Markdown format."""

    def export_itinerary(self, itinerary: DetailedItinerary) -> str:
        """Export detailed itinerary to Markdown."""
        filename = self._get_filename("itinerary", "md")

        with open(filename, "w", encoding="utf-8") as f:
            # Write header
            f.write(f"# Family Trip Itinerary: {itinerary.destination}\n\n")
            f.write(f"**Duration:** {itinerary.duration} days\n")
            f.write(
                f"**Created:** {itinerary.created_at.strftime('%B %d, %Y at %H:%M')}\n\n"
            )

            # Write itinerary
            for day_plan in itinerary.detailed_itinerary:
                f.write(
                    f"## Day {day_plan.get('day', '')}: {day_plan.get('theme', '')}\n\n"
                )

                if day_plan.get("special_considerations"):
                    f.write(f"*{day_plan['special_considerations']}*\n\n")

                # Write schedule
                f.write("### Schedule\n\n")
                for activity in day_plan.get("schedule", []):
                    f.write(
                        f"- **{activity.get('time', '')}**: {activity.get('activity', '')}\n"
                    )
                    f.write(f"  - Location: {activity.get('location', '')}\n")
                    f.write(
                        f"  - Distance: {activity.get('distance_from_hotel', '')}\n"
                    )
                    f.write(f"  - Duration: {activity.get('duration', '')}\n")
                    f.write(f"  - Cost: {activity.get('cost', '')}\n")
                    if activity.get("meal_suggestion"):
                        f.write(f"  - Meal: {activity.get('meal_suggestion', '')}\n")
                    f.write("\n")

                # Write meals
                if day_plan.get("meals"):
                    f.write("### Meals\n\n")
                    for meal in day_plan["meals"]:
                        f.write(
                            f"- **{meal.get('time', '')} - {meal.get('type', '').title()}**\n"
                        )
                        f.write(f"  - Restaurant: {meal.get('restaurant', '')}\n")
                        f.write(f"  - Location: {meal.get('location', '')}\n")
                        f.write(
                            f"  - Distance: {meal.get('distance_from_hotel', '')}\n\n"
                        )

                f.write("---\n\n")

            # Write tips
            if itinerary.practical_tips:
                f.write("## Practical Tips\n\n")
                for tip in itinerary.practical_tips:
                    f.write(f"- {tip}\n")
                f.write("\n")

            # Write emergency info
            if itinerary.emergency_info:
                f.write("## Emergency Information\n\n")
                for key, value in itinerary.emergency_info.items():
                    f.write(f"- **{key.replace('_', ' ').title()}**: {value}\n")

        logger.info(f"Exported itinerary to {filename}")
        return filename


class HTMLExporter(BaseExporter):
    """Export trip data to HTML format."""

    def export_itinerary(self, itinerary: DetailedItinerary) -> str:
        """Export detailed itinerary to HTML."""
        filename = self._get_filename("itinerary", "html")

        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Family Trip Itinerary - {itinerary.destination}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .header {{ background-color: #f0f8ff; padding: 20px; border-radius: 10px; }}
        .day {{ margin: 30px 0; border: 1px solid #ddd; border-radius: 10px; padding: 20px; }}
        .activity {{ margin: 15px 0; padding: 10px; background-color: #f9f9f9; border-radius: 5px; }}
        .meal {{ margin: 10px 0; padding: 10px; background-color: #fff3cd; border-radius: 5px; }}
        .tips {{ background-color: #d1ecf1; padding: 20px; border-radius: 10px; margin: 20px 0; }}
        .emergency {{ background-color: #f8d7da; padding: 20px; border-radius: 10px; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🏨 Family Trip Itinerary</h1>
        <h2>{itinerary.destination}</h2>
        <p><strong>Duration:</strong> {itinerary.duration} days</p>
        <p><strong>Created:</strong> {itinerary.created_at.strftime('%B %d, %Y at %H:%M')}</p>
    </div>
"""

        # Add itinerary days
        for day_plan in itinerary.detailed_itinerary:
            html_content += f"""
    <div class="day">
        <h3>📅 Day {day_plan.get('day', '')}: {day_plan.get('theme', '')}</h3>
"""

            if day_plan.get("special_considerations"):
                html_content += f"<p><em>{day_plan['special_considerations']}</em></p>"

            # Add activities
            for activity in day_plan.get("schedule", []):
                html_content += f"""
        <div class="activity">
            <h4>🕐 {activity.get('time', '')}: {activity.get('activity', '')}</h4>
            <p><strong>📍 Location:</strong> {activity.get('location', '')}</p>
            <p><strong>🚶 Distance:</strong> {activity.get('distance_from_hotel', '')}</p>
            <p><strong>⏱️ Duration:</strong> {activity.get('duration', '')}</p>
            <p><strong>💰 Cost:</strong> {activity.get('cost', '')}</p>
"""
                if activity.get("meal_suggestion"):
                    html_content += f"<p><strong>🍽️ Meal:</strong> {activity.get('meal_suggestion', '')}</p>"
                html_content += "</div>"

            # Add meals
            if day_plan.get("meals"):
                html_content += "<h4>🍽️ Meals</h4>"
                for meal in day_plan["meals"]:
                    html_content += f"""
        <div class="meal">
            <p><strong>{meal.get('time', '')} - {meal.get('type', '').title()}</strong></p>
            <p>🏪 {meal.get('restaurant', '')}</p>
            <p>📍 {meal.get('location', '')}</p>
            <p>🚶 {meal.get('distance_from_hotel', '')}</p>
        </div>
"""

            html_content += "</div>"

        # Add tips
        if itinerary.practical_tips:
            html_content += '<div class="tips"><h3>💡 Practical Tips</h3><ul>'
            for tip in itinerary.practical_tips:
                html_content += f"<li>{tip}</li>"
            html_content += "</ul></div>"

        # Add emergency info
        if itinerary.emergency_info:
            html_content += (
                '<div class="emergency"><h3>🚨 Emergency Information</h3><ul>'
            )
            for key, value in itinerary.emergency_info.items():
                html_content += f"<li><strong>{key.replace('_', ' ').title()}:</strong> {value}</li>"
            html_content += "</ul></div>"

        html_content += """
</body>
</html>
"""

        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)

        logger.info(f"Exported itinerary to {filename}")
        return filename


class ExporterFactory:
    """Factory for creating exporters."""

    @staticmethod
    def create_exporter(format_type: str, output_dir: str = "exports") -> BaseExporter:
        """Create an exporter based on format type."""
        exporters = {
            "json": JSONExporter,
            "csv": CSVExporter,
            "markdown": MarkdownExporter,
            "md": MarkdownExporter,
            "html": HTMLExporter,
        }

        if format_type.lower() not in exporters:
            raise ValueError(
                f"Unsupported format: {format_type}. Supported formats: {list(exporters.keys())}"
            )

        return exporters[format_type.lower()](output_dir)
