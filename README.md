# 🏨 Family Trip Planner Agent

An AI-powered trip planner specifically designed for families with children. This tool creates detailed, practical itineraries based on hotel location, flight times, and family preferences.

## ✨ Features

### 🎯 Core Planning Features
- **🏨 Hotel-based planning** - All activities planned from your hotel location
- **✈️ Flight-aware scheduling** - Considers arrival/departure times
- **👨‍👩‍👧‍👦 Family-focused** - Age-appropriate activities and meal planning
- **🍽️ Restaurant recommendations** - Family-friendly dining options
- **💰 Budget considerations** - Cost estimates and budget-friendly options
- **🌦️ Weather backup plans** - Indoor alternatives for bad weather
- **🚨 Emergency information** - Local hospitals, pharmacies, and emergency contacts

### 🏗️ Professional Architecture
- **📦 Modular design** - Clean separation of concerns with dedicated modules
- **🔍 Data validation** - Comprehensive input validation with detailed error messages
- **📝 Professional logging** - Colored console output and detailed log files
- **🧪 Test coverage** - Unit tests with pytest and coverage reporting
- **⚙️ Configuration management** - Robust YAML configuration with validation
- **📊 Multiple export formats** - JSON, CSV, Markdown, and HTML exports
- **🖥️ CLI interface** - Professional command-line interface with subcommands

### 🛠️ Development Features
- **🔧 Type hints** - Full type annotation support
- **📚 Documentation** - Comprehensive docstrings and examples
- **🎨 Code formatting** - Black code formatter and flake8 linting
- **🔒 Error handling** - Graceful error handling with meaningful messages
- **⚡ Performance monitoring** - Execution time logging for optimization
- **🔄 Extensible design** - Easy to add new features and export formats

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd family-trip-agent

# Create and activate conda environment
conda create -n family-trip python=3.11
conda activate family-trip

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your-openai-api-key-here
```

### 3. Configure Your Trip

Copy the example configuration and edit it with your details:

```bash
cp trip_config.example.yaml trip_config.yaml
```

Edit `trip_config.yaml` with your:
- Family information (adults, children ages, interests)
- Trip details (destination, dates, type)
- Hotel information (name, address, amenities)
- Flight information (airports, times, airline)

### 4. Run the Planner

#### Simple Usage
```bash
python main.py
```

#### Advanced CLI Usage
```bash
# Create itinerary with default config
python -m src.cli plan

# Create itinerary with custom config
python -m src.cli plan --config my_trip.yaml

# Export to different formats
python -m src.cli plan --export json html markdown

# Validate configuration
python -m src.cli validate

# Show configuration info
python -m src.cli info

# Verbose logging
python -m src.cli plan --verbose
```

### 5. Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_models.py
```

### 2. Configure API Key

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your-openai-api-key-here
```

### 3. Configure Your Trip

Copy the example configuration and edit it with your details:

```bash
cp trip_config.example.yaml trip_config.yaml
```

Edit `trip_config.yaml` with your:
- Family information (adults, children ages, interests)
- Trip details (destination, dates, type)
- Hotel information (name, address, amenities)
- Flight information (airports, times, airline)

### 4. Run the Planner

```bash
python family_trip_planner_agent.py
```

## 📁 Configuration

The `trip_config.yaml` file contains all your trip information:

```yaml
# Family Information
family:
  adults: 2
  children: [4, 7]
  budget_range: "moderate"  # budget, moderate, luxury
  interests:
    - museums
    - outdoor activities
    - theme parks

# Trip Information
trip:
  destination: "Paris, France"
  duration_days: 4
  travel_dates: "June 15-19, 2025"
  trip_type: "cultural"  # adventure, relaxation, cultural, educational, mixed
  max_travel_time_per_day: 2  # Maximum hours of travel per day

# Hotel Information
hotel:
  name: "Hotel Example Paris"
  address: "123 Rue de la Paix, 75001 Paris, France"
  check_in_time: "15:00"
  check_out_time: "11:00"
  amenities:
    - pool
    - kids club
    - restaurant

# Flight Information
flights:
  arrival_airport: "Paris Charles de Gaulle (CDG)"
  arrival_time: "2025-06-15 14:30"
  departure_airport: "Paris Charles de Gaulle (CDG)"
  departure_time: "2025-06-19 16:45"
  airline: "Air France"
```

## 🎯 How It Works

1. **Loads your configuration** from `trip_config.yaml`
2. **Analyzes family needs** based on children's ages and interests
3. **Considers hotel location** as the base for all activities
4. **Factors in flight times** for arrival and departure days
5. **Creates detailed itinerary** with:
   - Daily schedules with timing
   - Restaurant recommendations
   - Transportation options
   - Cost estimates
   - Emergency information

## 📊 Example Output

```
📅 DAY 1: Arrival and Exploration
   📍 Arrival day, relaxed schedule to accommodate potential fatigue from flight.

   🕐 SCHEDULE:
      10:30 AM: Travel from Airport to Hotel
         📍 Hotel Address
         🚶 20 minutes walk
         ⏱️  1.5 hours
         💰 £55-65

      03:00 PM: Visit to Local Museum
         📍 Museum Address
         🚶 20 minutes walk
         ⏱️  2 hours
         💰 Free

   🍽️  MEALS:
      06:30 PM - Dinner
         🏪 Family Restaurant
         📍 Restaurant Address
         🚶 10 minutes walk

   💰 Daily Cost Estimate: £75-85
```

## 🔧 Customization

### Trip Types
- **adventure** - Outdoor activities, sports, exploration
- **relaxation** - Spas, parks, leisurely activities
- **cultural** - Museums, historical sites, local culture
- **educational** - Learning experiences, workshops
- **mixed** - Combination of different types

### Budget Levels
- **budget** - Free/low-cost activities, budget accommodations
- **moderate** - Balanced mix of paid and free activities
- **luxury** - Premium experiences, high-end restaurants

### Interests
Available interests include: museums, outdoor activities, theme parks, beaches, cultural sites, shopping, food, adventure, relaxation, educational

## 📊 Export Options

The planner supports multiple export formats for your itineraries:

### Available Formats
- **JSON** - Structured data for programmatic use
- **CSV** - Spreadsheet-friendly format for analysis
- **Markdown** - Readable format for documentation
- **HTML** - Beautiful web-ready format with styling

### Export Examples
```bash
# Export to single format
python -m src.cli plan --export json

# Export to multiple formats
python -m src.cli plan --export json html markdown

# Custom output directory
python -m src.cli plan --export json --output-dir my_exports
```

### Export Structure
All exports include:
- Complete daily itineraries
- Activity details and timing
- Restaurant recommendations
- Transportation information
- Cost estimates
- Practical tips
- Emergency information

## 🛠️ Development

### Project Structure
```
family-trip-agent/
├── src/                         # Source code
│   ├── __init__.py             # Package initialization
│   ├── models.py               # Data models and validation
│   ├── config.py               # Configuration management
│   ├── logger.py               # Logging system
│   ├── planner.py              # Main planning logic
│   ├── exporters.py            # Export functionality
│   └── cli.py                  # Command-line interface
├── tests/                       # Test suite
│   ├── __init__.py
│   ├── test_models.py          # Unit tests for models
│   └── test_*.py               # Other test files
├── main.py                      # Simple entry point
├── trip_config.example.yaml     # Example configuration
├── trip_config.yaml            # Your configuration (not in repo)
├── .env                        # API keys (not in repo)
├── requirements.txt            # Dependencies
├── pytest.ini                 # Test configuration
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

### Adding New Features

The agent is built with extensible classes:
- `FamilyProfile` - Family information and preferences
- `HotelInfo` - Hotel details and amenities
- `FlightInfo` - Flight schedules and airports
- `TripRequirements` - Trip constraints and preferences

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Important Notes

- **API Key Security**: Never commit your `.env` file or `trip_config.yaml` with real data
- **Data Privacy**: The tool uses OpenAI's API - review their privacy policy
- **Costs**: OpenAI API usage incurs costs based on token usage
- **Accuracy**: Recommendations are AI-generated and should be verified

## 🆘 Support

If you encounter issues:
1. Check that your API key is correctly set in `.env`
2. Verify your `trip_config.yaml` format is correct
3. Ensure all required dependencies are installed
4. Check the OpenAI API status and your account balance

## 🎉 Acknowledgments

- Built with OpenAI's GPT-4 API
- Designed specifically for family travel needs
- Inspired by the challenges of planning trips with children
