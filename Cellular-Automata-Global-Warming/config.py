"""
Configuration settings for the Cellular Automata Global Warming Simulation.
This module contains all configurable parameters for the simulation.
"""

from typing import Dict, Tuple
from dataclasses import dataclass
import math


@dataclass
class SimulationConfig:
    """Configuration class for simulation parameters."""
    
    # Board settings
    board_size: int = 35
    max_temperature: float = 80.0  # Increased from 70°C - allows even hotter local spots
    critical_avg_temperature: float = 45.0  # Increased from 35°C - world must be much hotter globally
    critical_hot_cell_percentage: float = 0.5  # 50% of cells above critical temp (was 30%)
    critical_hot_temperature: float = 60.0  # Increased from 55°C
    initial_ice_temperature: float = -20.0
    initial_sea_temperature: float = 15.0
    initial_land_temperature: float = 25.0
    
    # Pollution settings
    city_pollution_level: int = 3
    pollution_spread_threshold: int = 1
    pollution_temperature_multiplier: float = 1.0
    
    # Enhanced pollution types
    pollution_types: Dict[str, Dict] = None
    
    # Wind system settings
    enable_wind_system: bool = True
    wind_strength: float = 1.0
    wind_direction: Tuple[float, float] = (1.0, 0.0)  # (x, y) direction vector
    wind_variability: float = 0.3  # How much wind can vary (0-1)
    
    # Seasonal variation settings
    enable_seasons: bool = True
    season_length: int = 90  # Days per season
    seasonal_temp_variation: float = 10.0  # Max temperature swing
    seasonal_wind_variation: float = 0.5  # How much wind changes with seasons
    
    # Renewable energy settings
    enable_renewables: bool = True
    renewable_efficiency: float = 0.1  # Pollution reduction per renewable cell
    renewable_spread_rate: float = 0.02  # Chance of renewable adoption per generation
    
    # Forest carbon absorption
    forest_carbon_absorption: float = 0.05  # Pollution reduction per forest cell
    
    # Simulation settings
    generation_interval_ms: int = 1500
    enable_auto_termination: bool = True  # Set to False to disable automatic termination
    melting_point: float = 0.0
    
    # Terrain distribution (for initial world generation)
    ice_layers: int = 2  # Number of layers at top and bottom
    forest_region: Dict[str, int] = None
    city_region: Dict[str, int] = None
    land_region: Dict[str, int] = None
    
    def __post_init__(self):
        """Initialize default regions and pollution types if not provided."""
        if self.forest_region is None:
            self.forest_region = {'x_start': 10, 'x_end': 20, 'y_start': 10, 'y_end': 20}
        if self.city_region is None:
            self.city_region = {'x_start': 10, 'x_end': 20, 'y_start': 21, 'y_end': 30}
        if self.land_region is None:
            self.land_region = {'x_start': 21, 'x_end': 30, 'y_start': 10, 'y_end': 30}
        
        if self.pollution_types is None:
            self.pollution_types = {
                'industrial': {
                    'level': 3,
                    'temp_multiplier': 1.0,
                    'spread_rate': 0.8,
                    'decay_rate': 0.95
                },
                'vehicular': {
                    'level': 2,
                    'temp_multiplier': 0.7,
                    'spread_rate': 1.2,
                    'decay_rate': 0.9
                },
                'coal': {
                    'level': 4,
                    'temp_multiplier': 1.5,
                    'spread_rate': 0.6,
                    'decay_rate': 0.98
                }
            }
    
    def get_seasonal_modifier(self, day: int) -> Dict[str, float]:
        """
        Calculate seasonal modifiers for temperature and wind.
        
        Args:
            day: Current simulation day
            
        Returns:
            Dictionary with seasonal modifiers
        """
        if not self.enable_seasons:
            return {'temp': 0.0, 'wind': 1.0}
        
        # Calculate which season we're in (0-3: Spring, Summer, Fall, Winter)
        season_progress = (day % (self.season_length * 4)) / (self.season_length * 4)
        
        # Temperature variation follows sine wave (summer peak, winter trough)
        temp_modifier = self.seasonal_temp_variation * math.sin(2 * math.pi * season_progress)
        
        # Wind variation follows cosine wave (peak in fall/winter)
        wind_modifier = 1.0 + (self.seasonal_wind_variation * 
                              math.cos(2 * math.pi * season_progress + math.pi))
        
        return {'temp': temp_modifier, 'wind': wind_modifier}
    
    def get_wind_vector(self, day: int) -> Tuple[float, float]:
        """
        Calculate current wind direction with seasonal and random variation.
        
        Args:
            day: Current simulation day
            
        Returns:
            Normalized wind direction vector (x, y)
        """
        if not self.enable_wind_system:
            return (0.0, 0.0)
        
        base_x, base_y = self.wind_direction
        seasonal = self.get_seasonal_modifier(day)
        
        # Add seasonal rotation
        seasonal_angle = (day % (self.season_length * 4)) * 2 * math.pi / (self.season_length * 4)
        seasonal_x = base_x * math.cos(seasonal_angle) - base_y * math.sin(seasonal_angle)
        seasonal_y = base_x * math.sin(seasonal_angle) + base_y * math.cos(seasonal_angle)
        
        # Add random variation
        import random
        random_angle = (random.random() - 0.5) * 2 * math.pi * self.wind_variability
        
        final_x = seasonal_x * math.cos(random_angle) - seasonal_y * math.sin(random_angle)
        final_y = seasonal_x * math.sin(random_angle) + seasonal_y * math.cos(random_angle)
        
        # Normalize and apply strength
        magnitude = math.sqrt(final_x**2 + final_y**2)
        if magnitude > 0:
            final_x = (final_x / magnitude) * self.wind_strength * seasonal['wind']
            final_y = (final_y / magnitude) * self.wind_strength * seasonal['wind']
        
        return (final_x, final_y)
    
    def validate(self) -> bool:
        """Validate configuration parameters."""
        if self.board_size <= 0:
            raise ValueError("Board size must be positive")
        if self.max_temperature <= self.melting_point:
            raise ValueError("Max temperature must be greater than melting point")
        if self.generation_interval_ms <= 0:
            raise ValueError("Generation interval must be positive")
        return True


# Terrain type constants
class TerrainType:
    """Constants for different terrain types."""
    SEA = 0
    ICE = 1
    FOREST = 2
    CITY = 3
    LAND = 4
    RENEWABLE_CITY = 5  # City with renewable energy
    SOLAR_FARM = 6      # Solar energy installation
    WIND_FARM = 7       # Wind energy installation


# Color mapping for visualization
TERRAIN_COLORS = {
    TerrainType.SEA: 'blue',
    TerrainType.ICE: 'white', 
    TerrainType.FOREST: 'green',
    TerrainType.CITY: 'yellow',
    TerrainType.LAND: 'brown',
    TerrainType.RENEWABLE_CITY: 'lightgreen',
    TerrainType.SOLAR_FARM: 'gold',
    TerrainType.WIND_FARM: 'lightblue'
}

TERRAIN_NAMES = {
    TerrainType.SEA: 'sea',
    TerrainType.ICE: 'ice',
    TerrainType.FOREST: 'forest',
    TerrainType.CITY: 'city',
    TerrainType.LAND: 'land',
    TerrainType.RENEWABLE_CITY: 'renewable_city',
    TerrainType.SOLAR_FARM: 'solar_farm',
    TerrainType.WIND_FARM: 'wind_farm'
}

# Default configuration instance
DEFAULT_CONFIG = SimulationConfig()

# Configuration for long-running simulations without early termination
INFINITE_CONFIG = SimulationConfig(
    enable_auto_termination=False,
    max_temperature=100.0,  # Very high limit
    critical_avg_temperature=50.0,  # Very high average limit
    critical_hot_cell_percentage=0.8,  # 80% of cells must be hot
    board_size=35,
    generation_interval_ms=1000  # Slightly faster for long runs
)
