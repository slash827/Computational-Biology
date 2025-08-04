"""
Game module for backward compatibility.
This module provides the old Game interface while using the new World class internally.
"""

from world_manager import World
from config import DEFAULT_CONFIG


class Game:
    """
    Legacy Game class for backward compatibility.
    
    This class maintains the original interface while using the new
    refactored World class internally.
    """
    
    def __init__(self):
        """Initialize the game with default configuration."""
        self.world = World(DEFAULT_CONFIG)
    
    @property
    def board(self):
        """Get the current board (for backward compatibility)."""
        return self.world.board
    
    @property  
    def age(self):
        """Get the current age/generation of the simulation."""
        return self.world.age
    
    def next_generation(self):
        """Advance the simulation by one generation."""
        self.world.next_generation()
    
    def next_amount_of_generations(self, amount: int):
        """
        Advance the simulation by the specified number of generations.
        
        Args:
            amount: Number of generations to advance
        """
        self.world.next_generations(amount)
