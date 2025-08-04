"""
Board module for the Cellular Automata Global Warming Simulation.
Contains the Board class that represents the world state and manages cellular automata rules.
"""

import numpy as np
from typing import Tuple, Optional
from config import SimulationConfig, TerrainType, DEFAULT_CONFIG
from climate import AdvancedClimate


class Board:
    """
    Represents the simulation board containing terrain, temperature, pollution, and cloud data.
    
    The board is a 2D grid where each cell contains:
    - Terrain type (sea, ice, forest, city, land)
    - Temperature value
    - Pollution level  
    - Cloud coverage status
    
    This class manages the cellular automata rules for climate simulation.
    """
    
    def __init__(self, config: Optional[SimulationConfig] = None):
        """
        Initialize the board with default world configuration.
        
        Args:
            config: Optional SimulationConfig object. Uses DEFAULT_CONFIG if None.
        """
        self.config = config or DEFAULT_CONFIG
        self.config.validate()
        
        self.climate = AdvancedClimate(self.config)
        
        # Initialize the 4 layers representing different aspects of each cell
        board_size = self.config.board_size
        self.terrain = np.zeros((board_size, board_size), dtype=int)
        self.temperature = np.zeros((board_size, board_size), dtype=float)
        self.pollution = np.zeros((board_size, board_size), dtype=int)
        self.clouds = np.zeros((board_size, board_size), dtype=int)
        
        self._initialize_world()
    
    def _initialize_world(self) -> None:
        """
        Initialize the world with the default terrain and climate configuration.
        
        Creates:
        - Ice layers at the top and bottom (polar regions)
        - Sea in the middle areas
        - Forest, city, and land regions as specified in config
        """
        board_size = self.config.board_size
        
        for i in range(board_size):
            for j in range(board_size):
                # Ice layers at top and bottom (polar regions)
                if i < self.config.ice_layers or i >= board_size - self.config.ice_layers:
                    self._init_cell(i, j, TerrainType.ICE, 
                                  self.config.initial_ice_temperature, 0, 1)
                    
                # Forest region
                elif (self.config.forest_region['x_start'] <= i <= self.config.forest_region['x_end'] and
                      self.config.forest_region['y_start'] <= j <= self.config.forest_region['y_end']):
                    self._init_cell(i, j, TerrainType.FOREST, 
                                  self.config.initial_land_temperature, 0, 0)
                    
                # City region  
                elif (self.config.city_region['x_start'] <= i <= self.config.city_region['x_end'] and
                      self.config.city_region['y_start'] <= j <= self.config.city_region['y_end']):
                    self._init_cell(i, j, TerrainType.CITY, 
                                  self.config.initial_land_temperature, 0, 
                                  self.config.city_pollution_level)
                    
                # Land region
                elif (self.config.land_region['x_start'] <= i <= self.config.land_region['x_end'] and
                      self.config.land_region['y_start'] <= j <= self.config.land_region['y_end']):
                    self._init_cell(i, j, TerrainType.LAND, 
                                  self.config.initial_land_temperature, 0, 0)
                    
                # Default to sea
                else:
                    self._init_cell(i, j, TerrainType.SEA, 
                                  self.config.initial_sea_temperature, 1, 0)
    
    def _init_cell(self, x: int, y: int, terrain: int, temperature: float, 
                   clouds: int, pollution: int) -> None:
        """
        Initialize a single cell with the given values.
        
        Args:
            x, y: Cell coordinates
            terrain: Terrain type (see TerrainType constants)
            temperature: Initial temperature
            clouds: Cloud coverage (0 or 1)
            pollution: Pollution level
        """
        self.terrain[x, y] = terrain
        self.temperature[x, y] = temperature
        self.clouds[x, y] = clouds
        self.pollution[x, y] = pollution
    
    def get_cell(self, x: int, y: int) -> Tuple[int, float, int, int]:
        """
        Get all properties of a cell as a tuple.
        
        Args:
            x, y: Cell coordinates
            
        Returns:
            Tuple containing (terrain_type, temperature, clouds, pollution)
        """
        return (
            int(self.terrain[x, y]),
            float(self.temperature[x, y]), 
            int(self.clouds[x, y]),
            int(self.pollution[x, y])
        )
    
    def get_next_cell_state(self, x: int, y: int) -> Tuple[int, float, int, int]:
        """
        Calculate the next state of a cell using enhanced climate mechanics.
        
        This method implements advanced climate simulation logic:
        1. Wind-driven pollution spread with multiple pollution types
        2. Seasonal temperature variations
        3. Renewable energy adoption and effects
        4. Forest carbon absorption
        5. Enhanced cloud movement patterns
        6. Ice melting with improved physics
        
        Args:
            x, y: Cell coordinates
            
        Returns:
            Tuple containing the new (terrain_type, temperature, clouds, pollution)
        """
        current_terrain, current_temp, current_clouds, current_pollution = self.get_cell(x, y)
        
        # Simulate renewable energy adoption
        new_terrain = self.climate.simulate_renewable_adoption(
            self.terrain, self.pollution, x, y
        )
        
        # Calculate enhanced pollution spread with wind patterns
        new_pollution = self.climate.calculate_wind_driven_pollution_spread(
            self.pollution, self.terrain, x, y
        )
        
        # Calculate cloud movement with wind patterns
        new_clouds = 1 if self.climate.calculate_cloud_movement(
            self.clouds, self.temperature, x, y
        ) else 0
        
        # Calculate temperature with seasonal variations and enhanced effects
        new_temperature = self.climate.calculate_seasonal_temperature(
            current_temp, new_pollution, new_terrain
        )
        
        # Check if ice should melt
        if self.climate.should_ice_melt(new_terrain, new_temperature):
            new_terrain = TerrainType.SEA
        
        return new_terrain, new_temperature, new_clouds, new_pollution
    
    def get_statistics(self) -> dict:
        """
        Get comprehensive statistics about the current board state.
        
        Returns:
            Dictionary containing various climate and terrain statistics
        """
        return self.climate.get_enhanced_statistics(self.temperature, self.pollution, self.terrain)
    
    def copy(self) -> 'Board':
        """
        Create a deep copy of the board.
        
        Returns:
            New Board instance with copied state
        """
        new_board = Board(self.config)
        new_board.terrain = np.copy(self.terrain)
        new_board.temperature = np.copy(self.temperature)
        new_board.pollution = np.copy(self.pollution) 
        new_board.clouds = np.copy(self.clouds)
        return new_board

