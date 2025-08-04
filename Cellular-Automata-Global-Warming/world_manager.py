"""
World module for managing the overall simulation state and evolution.
Contains the World class that orchestrates the cellular automata simulation.
"""

from typing import List, Dict, Any, Optional
from board import Board
from config import SimulationConfig, DEFAULT_CONFIG


class World:
    """
    Manages the overall simulation state and coordinates the evolution of the world.
    
    The World class is responsible for:
    - Managing the simulation timeline (generations/days)
    - Coordinating board state updates
    - Tracking simulation statistics over time
    - Providing interfaces for simulation control
    """
    
    def __init__(self, config: Optional[SimulationConfig] = None):
        """
        Initialize a new world simulation.
        
        Args:
            config: Optional SimulationConfig. Uses DEFAULT_CONFIG if None.
        """
        self.config = config or DEFAULT_CONFIG
        self.board = Board(self.config)
        self.age = 0
        self.statistics_history: List[Dict[str, Any]] = []
        
        # Record initial statistics
        self._record_statistics()
    
    def next_generation(self) -> None:
        """
        Advance the simulation by one generation/day with enhanced climate mechanics.
        
        This method:
        1. Advances the climate system (seasons, wind patterns)
        2. Creates a new board state
        3. Applies enhanced cellular automata rules to each cell
        4. Updates the world state
        5. Records comprehensive statistics
        """
        # Advance the climate system for seasonal and wind changes
        self.board.climate.advance_day()
        
        new_board = self.board.copy()
        new_board.climate = self.board.climate  # Share the same climate instance
        
        # Apply cellular automata rules to each cell
        for i in range(self.config.board_size):
            for j in range(self.config.board_size):
                terrain, temp, clouds, pollution = self.board.get_next_cell_state(i, j)
                new_board._init_cell(i, j, terrain, temp, clouds, pollution)
        
        # Update world state
        self.board = new_board
        self.age += 1
        
        # Record statistics for this generation
        self._record_statistics()
    
    def next_generations(self, count: int) -> None:
        """
        Advance the simulation by multiple generations.
        
        Args:
            count: Number of generations to advance
        """
        for _ in range(count):
            self.next_generation()
    
    def reset(self) -> None:
        """
        Reset the simulation to initial state.
        """
        self.board = Board(self.config)
        self.age = 0
        self.statistics_history.clear()
        self._record_statistics()
    
    def get_current_statistics(self) -> Dict[str, Any]:
        """
        Get statistics for the current generation.
        
        Returns:
            Dictionary containing current world statistics
        """
        stats = self.board.get_statistics()
        stats['age'] = self.age
        return stats
    
    def get_statistics_history(self) -> List[Dict[str, Any]]:
        """
        Get the complete history of world statistics.
        
        Returns:
            List of dictionaries, one for each generation
        """
        return self.statistics_history.copy()
    
    def get_statistic_series(self, stat_name: str) -> List[float]:
        """
        Get a time series for a specific statistic.
        
        Args:
            stat_name: Name of the statistic to extract
            
        Returns:
            List of values for the specified statistic over time
        """
        return [stats.get(stat_name, 0) for stats in self.statistics_history]
    
    def _record_statistics(self) -> None:
        """
        Record current world statistics to history.
        """
        current_stats = self.get_current_statistics()
        self.statistics_history.append(current_stats)
    
    def is_ice_extinct(self) -> bool:
        """
        Check if all ice has melted.
        
        Returns:
            True if no ice remains, False otherwise
        """
        current_stats = self.get_current_statistics()
        return current_stats['ice_count'] == 0
    
    def is_max_temperature_reached(self) -> bool:
        """
        Check if maximum temperature has been reached globally.
        Now uses more realistic criteria instead of just checking single hottest cell.
        
        Returns:
            True if world has reached critical temperature conditions, False otherwise
        """
        current_stats = self.get_current_statistics()
        
        # Check 1: Global average temperature is too high
        if current_stats['avg_temperature'] >= self.config.critical_avg_temperature:
            return True
        
        # Check 2: Too many cells are critically hot
        hot_cell_count = 0
        total_cells = self.config.board_size ** 2
        
        for i in range(self.config.board_size):
            for j in range(self.config.board_size):
                _, temp, _, _ = self.board.get_cell(i, j)
                if temp >= self.config.critical_hot_temperature:
                    hot_cell_count += 1
        
        hot_cell_percentage = hot_cell_count / total_cells
        if hot_cell_percentage >= self.config.critical_hot_cell_percentage:
            return True
        
        # Check 3: Single cell reaches absolute maximum (safety valve)
        if current_stats['max_temperature'] >= self.config.max_temperature:
            return True
            
        return False
    
    def is_world_uninhabitable(self) -> bool:
        """
        Check if the world has become largely uninhabitable.
        
        Returns:
            True if most land areas are too hot or polluted, False otherwise
        """
        current_stats = self.get_current_statistics()
        
        # World is uninhabitable if:
        # 1. Average temperature is very high AND
        # 2. Most ice has melted AND  
        # 3. Pollution is very high
        
        high_temp = current_stats['avg_temperature'] >= 30.0
        little_ice = current_stats['ice_percentage'] <= 5.0
        high_pollution = current_stats['avg_pollution'] >= 8.0
        
        return high_temp and little_ice and high_pollution
    
    def get_termination_status(self) -> Dict[str, bool]:
        """
        Get various termination condition statuses.
        
        Returns:
            Dictionary indicating various end conditions
        """
        return {
            # Ice extinction alone is not a termination condition anymore
            # 'ice_extinct': self.is_ice_extinct(),
            'critical_temperature': self.is_max_temperature_reached(),
            'world_uninhabitable': self.is_world_uninhabitable(),
            'age_limit': self.age >= 1000  # Increased from 500 to allow much longer simulations
        }
    
    def __str__(self) -> str:
        """
        String representation of the world state.
        
        Returns:
            Formatted string describing current world state
        """
        stats = self.get_current_statistics()
        return (f"World State (Day {self.age}):\n"
                f"  Average Temperature: {stats['avg_temperature']:.1f}°C\n"
                f"  Ice Coverage: {stats['ice_percentage']:.1f}%\n"
                f"  Average Pollution: {stats['avg_pollution']:.2f}\n"
                f"  Max Temperature: {stats['max_temperature']:.1f}°C")
