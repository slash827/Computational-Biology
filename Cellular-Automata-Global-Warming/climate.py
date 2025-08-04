"""
Enhanced Climate module for handling advanced temperature, pollution, and environmental calculations.
This module contains sophisticated climate simulation logic with wind patterns, seasons, and renewable energy.
"""

import numpy as np
import random
import math
from typing import Tuple, List, Dict, Any
from config import SimulationConfig, TerrainType


class AdvancedClimate:
    """
    Handles advanced climate-related calculations including:
    - Wind-driven pollution spread
    - Seasonal temperature variations
    - Multiple pollution types
    - Renewable energy effects
    - Forest carbon absorption
    """
    
    def __init__(self, config: SimulationConfig):
        """
        Initialize the Advanced Climate system.
        
        Args:
            config: SimulationConfig object containing simulation parameters
        """
        self.config = config
        self.current_day = 0
        
        # Initialize wind and seasonal state
        self.current_wind = self.config.get_wind_vector(0)
        self.seasonal_modifiers = self.config.get_seasonal_modifier(0)
    
    def advance_day(self):
        """Advance to the next day and update climate conditions."""
        self.current_day += 1
        self.current_wind = self.config.get_wind_vector(self.current_day)
        self.seasonal_modifiers = self.config.get_seasonal_modifier(self.current_day)
    
    def calculate_wind_driven_pollution_spread(self, 
                                             pollution_grid: np.ndarray,
                                             terrain_grid: np.ndarray,
                                             x: int, y: int) -> float:
        """
        Calculate pollution spread using wind patterns and pollution types.
        
        Args:
            pollution_grid: Current pollution levels across the board
            terrain_grid: Current terrain types
            x, y: Coordinates of the cell to calculate for
            
        Returns:
            New pollution level for the cell
        """
        current_pollution = pollution_grid[x, y]
        board_size = pollution_grid.shape[0]
        
        if not self.config.enable_wind_system:
            return self._simple_pollution_spread(pollution_grid, x, y, board_size)
        
        # Get wind direction
        wind_x, wind_y = self.current_wind
        
        # Calculate pollution contribution from upwind neighbors
        new_pollution = current_pollution
        neighbors = self._get_neighbors(x, y, board_size)
        
        for nx, ny in neighbors:
            # Calculate if this neighbor is upwind
            dx, dy = x - nx, y - ny
            wind_alignment = (dx * wind_x + dy * wind_y)
            
            if wind_alignment > 0:  # Neighbor is upwind
                neighbor_pollution = pollution_grid[nx, ny]
                neighbor_terrain = terrain_grid[nx, ny]
                
                # Get pollution characteristics based on terrain
                pollution_props = self._get_pollution_properties(neighbor_terrain)
                
                if neighbor_pollution > 0:
                    # Calculate spread based on wind strength and pollution type
                    spread_amount = (neighbor_pollution * pollution_props['spread_rate'] * 
                                   wind_alignment * 0.1)
                    new_pollution += spread_amount
        
        # Apply pollution decay
        current_terrain = terrain_grid[x, y]
        if current_terrain == TerrainType.FOREST:
            # Forests absorb some pollution
            new_pollution *= (1.0 - self.config.forest_carbon_absorption)
        elif current_terrain in [TerrainType.RENEWABLE_CITY, TerrainType.SOLAR_FARM, TerrainType.WIND_FARM]:
            # Renewable energy areas reduce pollution
            new_pollution *= (1.0 - self.config.renewable_efficiency)
        
        return max(0, new_pollution)
    
    def calculate_seasonal_temperature(self, 
                                     base_temperature: float,
                                     pollution_level: float,
                                     terrain_type: int) -> float:
        """
        Calculate temperature with seasonal variations and enhanced pollution effects.
        
        Args:
            base_temperature: Base temperature of the cell
            pollution_level: Current pollution level
            terrain_type: Type of terrain
            
        Returns:
            New temperature after all effects
        """
        # Start with base temperature
        new_temp = base_temperature
        
        # Apply seasonal variation
        if self.config.enable_seasons:
            new_temp += self.seasonal_modifiers['temp']
        
        # Apply pollution heating based on terrain type
        pollution_props = self._get_pollution_properties(terrain_type)
        temp_increase = pollution_level * pollution_props['temp_multiplier']
        new_temp += temp_increase
        
        # Renewable energy areas have cooling effect
        if terrain_type in [TerrainType.RENEWABLE_CITY, TerrainType.SOLAR_FARM, TerrainType.WIND_FARM]:
            new_temp -= 2.0  # Cooling effect from clean energy
        
        # Apply maximum temperature limit
        return min(new_temp, self.config.max_temperature)
    
    def simulate_renewable_adoption(self, 
                                  terrain_grid: np.ndarray,
                                  pollution_grid: np.ndarray,
                                  x: int, y: int) -> int:
        """
        Simulate the adoption of renewable energy in cities and land areas.
        
        Args:
            terrain_grid: Current terrain distribution
            pollution_grid: Current pollution levels
            x, y: Coordinates of the cell
            
        Returns:
            New terrain type (may change to renewable)
        """
        if not self.config.enable_renewables:
            return terrain_grid[x, y]
        
        current_terrain = terrain_grid[x, y]
        current_pollution = pollution_grid[x, y]
        
        # Only cities and land can adopt renewables
        if current_terrain not in [TerrainType.CITY, TerrainType.LAND]:
            return current_terrain
        
        # Higher pollution increases adoption probability
        pollution_factor = min(current_pollution / 10.0, 1.0)
        adoption_chance = self.config.renewable_spread_rate * (1.0 + pollution_factor)
        
        # Check for nearby renewable installations (social influence)
        neighbors = self._get_neighbors(x, y, terrain_grid.shape[0])
        renewable_neighbors = sum(1 for nx, ny in neighbors 
                                if terrain_grid[nx, ny] in [TerrainType.RENEWABLE_CITY, 
                                                           TerrainType.SOLAR_FARM, 
                                                           TerrainType.WIND_FARM])
        
        # Increase adoption chance based on renewable neighbors
        social_factor = renewable_neighbors * 0.1
        final_chance = adoption_chance + social_factor
        
        if random.random() < final_chance:
            if current_terrain == TerrainType.CITY:
                return TerrainType.RENEWABLE_CITY
            elif current_terrain == TerrainType.LAND:
                # Randomly choose between solar and wind farm
                return TerrainType.SOLAR_FARM if random.random() < 0.6 else TerrainType.WIND_FARM
        
        return current_terrain
    
    def _get_pollution_properties(self, terrain_type: int) -> Dict[str, float]:
        """Get pollution properties based on terrain type."""
        if terrain_type == TerrainType.CITY:
            return self.config.pollution_types['industrial']
        elif terrain_type in [TerrainType.RENEWABLE_CITY, TerrainType.SOLAR_FARM, TerrainType.WIND_FARM]:
            return {
                'level': 0,
                'temp_multiplier': 0.0,
                'spread_rate': 0.0,
                'decay_rate': 1.0
            }
        else:
            return {
                'level': 0,
                'temp_multiplier': self.config.pollution_temperature_multiplier,
                'spread_rate': 0.5,
                'decay_rate': 0.9
            }
    
    def _simple_pollution_spread(self, pollution_grid: np.ndarray, x: int, y: int, board_size: int) -> float:
        """Fallback simple pollution spread for when wind is disabled."""
        current_pollution = pollution_grid[x, y]
        
        if current_pollution == 0:
            neighbors = self._get_neighbors(x, y, board_size)
            for nx, ny in neighbors:
                if pollution_grid[nx, ny] == self.config.city_pollution_level:
                    return self.config.pollution_spread_threshold
        
        return current_pollution
    
    
    def calculate_cloud_movement(self, 
                               cloud_grid: np.ndarray,
                               temperature_grid: np.ndarray,
                               x: int, y: int) -> bool:
        """
        Calculate cloud movement based on wind patterns and temperature differences.
        
        Args:
            cloud_grid: Current cloud coverage across the board
            temperature_grid: Current temperature levels
            x, y: Coordinates of the cell
            
        Returns:
            True if cell should have clouds, False otherwise
        """
        current_clouds = cloud_grid[x, y]
        
        if not self.config.enable_wind_system:
            return self._simple_cloud_movement(cloud_grid, temperature_grid, x, y)
        
        # Use wind direction for cloud movement
        wind_x, wind_y = self.current_wind
        board_size = cloud_grid.shape[0]
        neighbors = self._get_neighbors(x, y, board_size)
        
        # Check if clouds are blown in from upwind direction
        for nx, ny in neighbors:
            dx, dy = x - nx, y - ny
            wind_alignment = (dx * wind_x + dy * wind_y)
            
            if wind_alignment > 0.5 and cloud_grid[nx, ny] == 1:
                return True
        
        return current_clouds == 1
    
    def _simple_cloud_movement(self, cloud_grid: np.ndarray, temperature_grid: np.ndarray, x: int, y: int) -> bool:
        """Fallback simple cloud movement for when wind is disabled."""
        current_clouds = cloud_grid[x, y]
        
        # Find hottest neighbor for wind direction
        neighbors = self._get_neighbors(x, y, cloud_grid.shape[0])
        hottest_temp = float('-inf')
        hottest_has_clouds = False
        
        for nx, ny in neighbors:
            if temperature_grid[nx, ny] > hottest_temp:
                hottest_temp = temperature_grid[nx, ny]
                hottest_has_clouds = cloud_grid[nx, ny] == 1
        
        # Clouds move from hottest neighbor
        if hottest_has_clouds and current_clouds == 0:
            return True
        
        return current_clouds == 1
    
    def _get_neighbors(self, x: int, y: int, board_size: int) -> List[Tuple[int, int]]:
        """
        Get all valid neighboring coordinates for a given cell.
        
        Args:
            x, y: Coordinates of the cell
            board_size: Size of the board
            
        Returns:
            List of (x, y) tuples representing neighbor coordinates
        """
        neighbors = []
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < board_size and 0 <= ny < board_size:
                    neighbors.append((nx, ny))
        return neighbors
    
    def get_enhanced_statistics(self, 
                              temperature_grid: np.ndarray,
                              pollution_grid: np.ndarray,
                              terrain_grid: np.ndarray) -> Dict[str, Any]:
        """
        Calculate enhanced climate statistics including renewable energy metrics.
        
        Args:
            temperature_grid: Current temperature distribution
            pollution_grid: Current pollution distribution  
            terrain_grid: Current terrain distribution
            
        Returns:
            Dictionary containing comprehensive climate statistics
        """
        total_cells = terrain_grid.size
        
        # Basic stats
        stats = {
            'day': self.current_day,
            'avg_temperature': np.mean(temperature_grid),
            'max_temperature': np.max(temperature_grid),
            'min_temperature': np.min(temperature_grid),
            'avg_pollution': np.mean(pollution_grid),
            'total_pollution': np.sum(pollution_grid),
            'total_cells': total_cells
        }
        
        # Terrain counts
        for terrain_type in range(8):  # 0-7 for all terrain types
            count = np.sum(terrain_grid == terrain_type)
            terrain_name = {
                0: 'sea', 1: 'ice', 2: 'forest', 3: 'city', 4: 'land',
                5: 'renewable_city', 6: 'solar_farm', 7: 'wind_farm'
            }.get(terrain_type, f'terrain_{terrain_type}')
            
            stats[f'{terrain_name}_count'] = count
            stats[f'{terrain_name}_percentage'] = (count / total_cells) * 100
        
        # Enhanced metrics
        renewable_cells = (stats['renewable_city_count'] + 
                          stats['solar_farm_count'] + 
                          stats['wind_farm_count'])
        stats['renewable_percentage'] = (renewable_cells / total_cells) * 100
        
        polluting_cells = stats['city_count']
        stats['clean_energy_ratio'] = (renewable_cells / max(1, polluting_cells + renewable_cells))
        
        # Seasonal information
        stats['seasonal_temp_modifier'] = self.seasonal_modifiers['temp']
        stats['wind_strength'] = math.sqrt(self.current_wind[0]**2 + self.current_wind[1]**2)
        stats['wind_direction_degrees'] = math.degrees(math.atan2(self.current_wind[1], self.current_wind[0]))
        
        return stats
    
    def should_ice_melt(self, terrain_type: int, temperature: float) -> bool:
        """
        Determine if ice should melt based on temperature.
        
        Args:
            terrain_type: Type of terrain (ice, sea, etc.)
            temperature: Current temperature
            
        Returns:
            True if ice should melt, False otherwise
        """
        return (terrain_type == TerrainType.ICE and 
                temperature >= self.config.melting_point)
    
    def calculate_temperature_change(self, current_temp: float, pollution_level: float) -> float:
        """Calculate temperature change based on pollution and other factors."""
        return self.calculate_seasonal_temperature(current_temp, pollution_level, TerrainType.LAND)
    
    def calculate_pollution_spread(self, pollution_grid: np.ndarray, temperature_grid: np.ndarray, x: int, y: int) -> float:
        """Calculate pollution spread for legacy compatibility."""
        board_size = pollution_grid.shape[0]
        terrain_grid = np.zeros_like(pollution_grid, dtype=int)  # Dummy terrain grid
        return self.calculate_wind_driven_pollution_spread(pollution_grid, terrain_grid, x, y)
    
    def get_statistics(self, temperature_grid: np.ndarray, pollution_grid: np.ndarray, terrain_grid: np.ndarray) -> Dict[str, Any]:
        """Get statistics - delegates to enhanced version."""
        return self.get_enhanced_statistics(temperature_grid, pollution_grid, terrain_grid)


# Legacy Climate class for backward compatibility
class Climate(AdvancedClimate):
    """Legacy Climate class that extends AdvancedClimate for backward compatibility."""
    
    def calculate_pollution_spread(self, pollution_grid: np.ndarray, temperature_grid: np.ndarray, x: int, y: int) -> float:
        """Legacy method that calls the new wind-driven pollution spread."""
        # Create a dummy terrain grid for legacy compatibility
        terrain_grid = np.full_like(pollution_grid, TerrainType.LAND, dtype=int)
        # Set high pollution areas as cities
        terrain_grid[pollution_grid >= self.config.city_pollution_level] = TerrainType.CITY
        
        return self.calculate_wind_driven_pollution_spread(pollution_grid, terrain_grid, x, y)
    
    def calculate_temperature_change(self, current_temp: float, pollution_level: float) -> float:
        """Legacy method for temperature calculation."""
        return self.calculate_seasonal_temperature(current_temp, pollution_level, TerrainType.LAND)
    
    def should_ice_melt(self, terrain_type: int, temperature: float) -> bool:
        """
        Determine if ice should melt based on temperature.
        
        Args:
            terrain_type: Type of terrain (ice, sea, etc.)
            temperature: Current temperature
            
        Returns:
            True if ice should melt, False otherwise
        """
        return (terrain_type == TerrainType.ICE and 
                temperature >= self.config.melting_point)
    
    def get_statistics(self, temperature_grid: np.ndarray, pollution_grid: np.ndarray, terrain_grid: np.ndarray) -> Dict[str, Any]:
        """Legacy statistics method."""
        return self.get_enhanced_statistics(temperature_grid, pollution_grid, terrain_grid)
