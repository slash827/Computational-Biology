"""
Enhanced configuration management for the Genetic Algorithm project.
Provides centralized, validated parameter management with multiple presets.
"""

from dataclasses import dataclass
from typing import Dict
from enum import Enum


class SelectionMethod(Enum):
    """Available selection methods for the genetic algorithm."""
    ROULETTE = "roulette"
    TOURNAMENT = "tournament"
    RANK_BASED = "rank_based"
    ELITIST = "elitist"


class CrossoverMethod(Enum):
    """Available crossover methods for genetic operations."""
    DIAGONAL = "diagonal"
    SINGLE_POINT = "single_point"
    TWO_POINT = "two_point"
    UNIFORM = "uniform"


class MutationMethod(Enum):
    """Available mutation methods for genetic operations."""
    FLIP = "flip"
    SWAP = "swap"
    INVERSION = "inversion"
    ADAPTIVE = "adaptive"


@dataclass
class GeneticConfig:
    """
    Configuration class for genetic algorithm parameters.
    All parameters are validated and have sensible defaults.
    """
    
    # Population parameters
    population_size: int = 50
    max_generations: int = 100
    
    # Board parameters
    board_size: int = 10
    pattern_size: int = 5  # Size of methuselah patterns (5x5)
    
    # Genetic operation parameters
    crossover_probability: float = 0.7
    mutation_probability: float = 0.1
    elitism_rate: float = 0.1  # Percentage of best individuals to preserve
    
    # Selection parameters
    selection_method: SelectionMethod = SelectionMethod.ROULETTE
    tournament_size: int = 3  # For tournament selection
    
    # Crossover parameters
    crossover_method: CrossoverMethod = CrossoverMethod.DIAGONAL
    
    # Mutation parameters
    mutation_method: MutationMethod = MutationMethod.FLIP
    cells_to_mutate: int = 1
    adaptive_mutation_factor: float = 0.1
    
    # Fitness parameters
    min_required_fitness: int = 8  # Minimum fitness to consider as solution
    fitness_weights: Dict[str, float] = None
    
    # Game of Life parameters
    max_game_generations: int = 100  # Maximum generations to simulate for fitness
    
    # Convergence parameters
    convergence_threshold: float = 0.1  # Population diversity threshold
    stagnation_limit: int = 20  # Generations without improvement before stopping
    
    # Performance parameters
    enable_parallel_processing: bool = False
    enable_memoization: bool = True
    
    # Visualization parameters
    show_real_time_plots: bool = True
    save_best_patterns: bool = True
    plot_update_frequency: int = 5  # Update plots every N generations
    
    def __post_init__(self):
        """Validate configuration parameters after initialization."""
        self._validate_parameters()
        
        # Set default fitness weights if not provided
        if self.fitness_weights is None:
            self.fitness_weights = {
                'longevity': 0.6,
                'max_population': 0.3,
                'stability': 0.1
            }
    
    def _validate_parameters(self):
        """Validate all configuration parameters."""
        if self.population_size <= 0:
            raise ValueError("Population size must be positive")
        
        if self.max_generations <= 0:
            raise ValueError("Maximum generations must be positive")
        
        if self.board_size < self.pattern_size:
            raise ValueError("Board size must be at least as large as pattern size")
        
        if not 0 <= self.crossover_probability <= 1:
            raise ValueError("Crossover probability must be between 0 and 1")
        
        if not 0 <= self.mutation_probability <= 1:
            raise ValueError("Mutation probability must be between 0 and 1")
        
        if not 0 <= self.elitism_rate <= 1:
            raise ValueError("Elitism rate must be between 0 and 1")
        
        if self.tournament_size <= 0:
            raise ValueError("Tournament size must be positive")
        
        if self.cells_to_mutate <= 0:
            raise ValueError("Cells to mutate must be positive")
        
        if self.min_required_fitness < 0:
            raise ValueError("Minimum required fitness cannot be negative")
        
        if self.max_game_generations <= 0:
            raise ValueError("Maximum game generations must be positive")
        
        if self.convergence_threshold < 0:
            raise ValueError("Convergence threshold cannot be negative")
        
        if self.stagnation_limit <= 0:
            raise ValueError("Stagnation limit must be positive")
    
    def get_elitist_count(self) -> int:
        """Get the number of elite individuals to preserve."""
        return max(1, int(self.population_size * self.elitism_rate))
    
    def get_offspring_count(self) -> int:
        """Get the number of offspring to generate per generation."""
        return self.population_size - self.get_elitist_count()


# Predefined configuration presets
DEFAULT_CONFIG = GeneticConfig()

FAST_CONFIG = GeneticConfig(
    population_size=30,
    max_generations=50,
    crossover_probability=0.8,
    mutation_probability=0.15,
    max_game_generations=50,
    show_real_time_plots=False
)

THOROUGH_CONFIG = GeneticConfig(
    population_size=100,
    max_generations=200,
    crossover_probability=0.6,
    mutation_probability=0.05,
    elitism_rate=0.2,
    max_game_generations=150,
    stagnation_limit=30
)

DIVERSE_CONFIG = GeneticConfig(
    population_size=80,
    max_generations=150,
    mutation_probability=0.2,
    selection_method=SelectionMethod.TOURNAMENT,
    convergence_threshold=0.2,
    fitness_weights={
        'longevity': 0.4,
        'max_population': 0.4,
        'stability': 0.2
    }
)

# End condition dictionary for different board sizes
END_CONDITION_DICTIONARY = {
    5: 5,
    10: 8,
    15: 11,
    20: 13,
    25: 15,
    30: 18
}
