# 🌍 Cellular Automata Global Warming Simulation

An enhanced cellular automata model that simulates the devastating effects of global warming on our planet. This project demonstrates how air pollution from cities spreads and increases global temperatures, ultimately leading to ice cap melting and catastrophic climate change.

## ✨ Features

### Enhanced Architecture
- **Modular Design**: Clean separation between simulation logic, GUI, and data analysis
- **Configurable Parameters**: Easily adjust simulation settings through configuration files
- **Type Safety**: Full type hints and comprehensive documentation
- **Multiple Interfaces**: GUI, CLI, and programmatic interfaces available

### Simulation Capabilities
- **Real-time Visualization**: Interactive GUI with play/pause/reset controls
- **Dynamic Climate Model**: Pollution spread, wind patterns, and temperature changes
- **Ice Melting Simulation**: Realistic ice-to-sea conversion based on temperature
- **Statistical Analysis**: Comprehensive data collection and analysis tools

### Visualization & Analysis
- **Enhanced Statistics**: Temperature trends, ice coverage, pollution analysis
- **Interactive GUI**: Modern interface with control panels and real-time updates
- **Data Export**: Save simulation data and generate comprehensive reports
- **Multiple Plot Types**: Time series, correlation plots, and trend analysis

## 🚀 Quick Start

### Installation
```bash
# Clone the repository
cd Cellular-Automata-Global-Warming

# Install dependencies
pip install -r requirements.txt
```

### Running the Simulation

#### Enhanced GUI Version (Recommended)
```bash
python world.py
```

#### Command Line Interface
```bash
# Run basic simulation
python cli.py --days 30

# Run with statistical analysis
python cli.py --mode analysis --days 61

# Run quietly
python cli.py --days 20 --quiet
```

#### Legacy GUI (Original Interface)
```bash
python world_legacy.py
```

## 🏗️ Architecture

### Core Components

#### `config.py`
Configuration management with validation:
- Simulation parameters (board size, temperatures, pollution levels)
- Terrain distribution settings
- Visualization preferences

#### `climate.py`
Climate system handling:
- Pollution spread calculations
- Temperature change modeling
- Wind pattern simulation
- Ice melting logic

#### `board.py`
Board representation and cellular automata rules:
- Multi-layer board (terrain, temperature, pollution, clouds)
- Cell state management
- Neighbor calculations

#### `world_manager.py`
High-level simulation orchestration:
- Generation advancement
- Statistics collection
- Termination condition checking

#### `gui.py`
Enhanced graphical interface:
- Modern tkinter-based GUI
- Real-time controls and visualization
- Interactive cell tooltips
- Statistics display

#### `statistics_enhanced.py`
Comprehensive data analysis:
- Time series analysis
- Statistical reporting
- Advanced plotting capabilities
- Data export functionality

### Key Improvements Over Original

1. **Modular Architecture**: Separated concerns for better maintainability
2. **Configuration Management**: Centralized, validated configuration system
3. **Enhanced GUI**: Modern interface with improved controls
4. **Type Safety**: Full type hints and documentation
5. **Statistical Analysis**: Comprehensive data analysis capabilities
6. **Error Handling**: Proper validation and error reporting
7. **Performance**: Optimized calculations and memory usage

## 🔬 Scientific Model

### Cellular Automata Rules

The simulation implements the following rules each generation:

1. **Pollution Spread**: Cities generate pollution that spreads to neighboring cells based on wind patterns (temperature gradients)
2. **Temperature Changes**: Pollution increases local temperature according to configurable multipliers
3. **Ice Melting**: Ice converts to sea when temperature exceeds the melting point (0°C by default)
4. **Cloud Movement**: Clouds follow wind patterns from hotter to cooler regions
5. **Maximum Temperature**: Global temperature is capped at a maximum value (50°C by default)

### Default World Setup

- **Board Size**: 35×35 cells
- **Polar Ice**: 2 layers at top and bottom of the world
- **Cities**: Central-right region (pollution sources)
- **Forests**: Central region (neutral terrain)
- **Land**: Extended central region
- **Ocean**: Remaining areas

## 📊 Usage Examples

### Basic Simulation
```python
from world_manager import World
from config import DEFAULT_CONFIG

# Create and run simulation
world = World(DEFAULT_CONFIG)
for day in range(30):
    world.next_generation()
    print(f"Day {day}: {world.get_current_statistics()}")
```

### Statistical Analysis
```python
from statistics_enhanced import StatisticsAnalyzer

# Run comprehensive analysis
analyzer = StatisticsAnalyzer()
analyzer.run_simulation(days=61)
analyzer.print_summary()

# Generate plots
analyzer.plot_temperature_evolution()
analyzer.plot_ice_coverage()
analyzer.plot_pollution_analysis()
```

### Custom Configuration
```python
from config import SimulationConfig
from world_manager import World

# Create custom configuration
config = SimulationConfig(
    board_size=50,
    max_temperature=60.0,
    city_pollution_level=5,
    generation_interval_ms=1000
)

world = World(config)
```

## 📈 Sample Results

### Key Findings
- **Ice Extinction**: Complete ice melt typically occurs within 30-40 days
- **Temperature Rise**: Average global temperature can increase by 20-30°C
- **Pollution Impact**: City pollution spreads rapidly through wind patterns
- **Tipping Points**: Rapid acceleration in warming once ice melting begins

### Visualization Examples
- **Temperature Evolution**: Shows exponential warming patterns
- **Ice Coverage**: Demonstrates rapid ice loss over time
- **Pollution Correlation**: Strong correlation between pollution and temperature

## 🛠️ Development

### Project Structure
```
Cellular-Automata-Global-Warming/
├── config.py              # Configuration management
├── climate.py             # Climate simulation logic
├── board.py               # Board representation
├── world_manager.py       # World simulation management
├── gui.py                 # Enhanced GUI interface
├── game.py                # Legacy compatibility layer
├── world.py               # Main entry point (enhanced)
├── world_legacy.py        # Legacy entry point
├── cli.py                 # Command-line interface
├── statistics_enhanced.py # Statistical analysis
├── statistics.py          # Legacy statistics (preserved)
├── requirements.txt       # Dependencies
└── README.md             # This file
```

### Running Tests
```bash
# Test basic functionality
python cli.py --days 5

# Test statistical analysis
python cli.py --mode analysis --days 20

# Test GUI (visual inspection)
python world.py
```

## 🎯 Future Enhancements

See `../tasks.md` for a comprehensive list of planned improvements, including:

- **Performance Optimizations**: Vectorized operations, parallel processing
- **Advanced GUI Features**: Interactive world editing, real-time plotting
- **Machine Learning Integration**: Pattern recognition, policy optimization
- **Enhanced Climate Model**: Seasonal variations, renewable energy sources
- **Data Export**: CSV/JSON export, video generation, Excel reports

## 📚 Educational Value

This simulation serves as an excellent educational tool for:
- **Cellular Automata Theory**: Understanding emergent behavior from simple rules
- **Climate Science**: Modeling environmental systems and feedback loops
- **Computer Science**: Software architecture, design patterns, data visualization
- **Systems Thinking**: Complex interactions and unintended consequences

## 🤝 Contributing

Feel free to contribute improvements, bug fixes, or new features. The modular architecture makes it easy to extend functionality.

## 📄 License

This project is available for educational and research purposes.

---

**Enhanced Global Warming Cellular Automata Simulation**  
*Demonstrating the power of computational modeling in understanding climate change*
