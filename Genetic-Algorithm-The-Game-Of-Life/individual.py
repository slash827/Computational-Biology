"""
Enhanced Individual class for the Genetic Algorithm.
Represents a single individual (methuselah pattern) in the population.
"""

import numpy as np
from typing import Optional, Dict
from board_functions import Board
from config import MutationMethod


class Individual:
    """
    Represents a single individual in the genetic algorithm population.
    Each individual contains a Game of Life pattern and its fitness metrics.
    """
    
    def __init__(self, pattern: np.ndarray, config):
        """
        Initialize an individual with a given pattern.
        
        Args:
            pattern: 2D numpy array representing the Game of Life pattern
            config: GeneticConfig object with algorithm parameters
        """
        self.pattern = np.copy(pattern)
        self.config = config
        self.fitness_score: Optional[float] = None
        self.fitness_components: Dict[str, float] = {}
        self.age = 0
        self.generation_born = 0
        self.evaluation_count = 0
        
        # Game of Life statistics
        self.max_population = 0
        self.longevity = 0
        self.final_population = 0
        self.stability_score = 0.0
        
        # Performance tracking
        self._fitness_cache = {}
        self.last_modified_generation = 0
    
    def evaluate_fitness(self, board_size: int = None, force_reevaluation: bool = False) -> float:
        """
        Evaluate the fitness of this individual's pattern.
        
        Args:
            board_size: Size of the Game of Life board (uses config default if None)
            force_reevaluation: Force re-evaluation even if cached
            
        Returns:
            Fitness score for this individual
        """
        if board_size is None:
            board_size = self.config.board_size
        
        # Check cache unless forced re-evaluation
        cache_key = (board_size, tuple(self.pattern.flatten()))
        if not force_reevaluation and cache_key in self._fitness_cache:
            cached_result = self._fitness_cache[cache_key]
            self.fitness_score = cached_result['fitness']
            self.fitness_components = cached_result['components']
            return self.fitness_score
        
        # Run the Game of Life simulation
        self._simulate_game_of_life(board_size)
        
        # Calculate composite fitness score
        self._calculate_fitness_components()
        self.fitness_score = self._calculate_weighted_fitness()
        
        # Cache the result
        self._fitness_cache[cache_key] = {
            'fitness': self.fitness_score,
            'components': self.fitness_components.copy()
        }
        
        self.evaluation_count += 1
        return self.fitness_score
    
    def _simulate_game_of_life(self, board_size: int):
        """
        Simulate the Game of Life for this pattern and collect statistics.
        
        Args:
            board_size: Size of the board to simulate on
        """
        # Create board and place pattern in center
        board = Board(board_size)
        pattern_size = self.pattern.shape[0]
        start_x = (board_size - pattern_size) // 2
        start_y = (board_size - pattern_size) // 2
        
        # Initialize the pattern on the board
        initial_population = 0
        for i in range(pattern_size):
            for j in range(pattern_size):
                if self.pattern[i, j] == 1:
                    board.init_cell(start_x + i, start_y + j, 1)
                    initial_population += 1
        
        # Track statistics during simulation
        population_history = []
        max_population = initial_population
        generation = 0
        
        # Simulate for the configured number of generations
        while generation < self.config.max_game_generations:
            current_population = board.live_amount
            population_history.append(current_population)
            
            if current_population > max_population:
                max_population = current_population
            
            # Check for extinction
            if current_population == 0:
                break
            
            # Advance to next generation
            board.next_generation()
            generation += 1
        
        # Store statistics
        self.max_population = max_population
        self.longevity = generation
        self.final_population = board.live_amount
        self._calculate_stability_score(population_history)
    
    def _calculate_stability_score(self, population_history: list):
        """
        Calculate stability score based on population variance.
        
        Args:
            population_history: List of population counts over time
        """
        if len(population_history) < 2:
            self.stability_score = 0.0
            return
        
        # Calculate coefficient of variation (normalized standard deviation)
        mean_pop = np.mean(population_history)
        if mean_pop > 0:
            std_pop = np.std(population_history)
            self.stability_score = 1.0 / (1.0 + std_pop / mean_pop)
        else:
            self.stability_score = 0.0
    
    def _calculate_fitness_components(self):
        """Calculate individual fitness components."""
        # Longevity component (normalized by max possible generations)
        longevity_component = self.longevity / self.config.max_game_generations
        
        # Population component (logarithmic to prevent extreme values)
        max_pop_component = np.log1p(self.max_population) / np.log1p(self.config.board_size ** 2)
        
        # Stability component (already normalized 0-1)
        stability_component = self.stability_score
        
        self.fitness_components = {
            'longevity': longevity_component,
            'max_population': max_pop_component,
            'stability': stability_component
        }
    
    def _calculate_weighted_fitness(self) -> float:
        """
        Calculate weighted fitness score from components.
        
        Returns:
            Weighted fitness score
        """
        total_fitness = 0.0
        for component, weight in self.config.fitness_weights.items():
            if component in self.fitness_components:
                total_fitness += self.fitness_components[component] * weight
        
        # Scale to meaningful range (0-100)
        return total_fitness * 100
    
    def mutate(self, generation: int):
        """
        Apply mutation to this individual's pattern.
        
        Args:
            generation: Current generation number (for adaptive mutation)
        """
        mutation_rate = self.config.mutation_probability
        
        # Adaptive mutation: increase rate if stagnation detected
        if self.config.mutation_method == MutationMethod.ADAPTIVE:
            stagnation_factor = min(generation - self.last_modified_generation, 20) / 20
            mutation_rate *= (1 + stagnation_factor * self.config.adaptive_mutation_factor)
        
        # Apply mutation based on method
        if np.random.random() < mutation_rate:
            if self.config.mutation_method == MutationMethod.FLIP:
                self._flip_mutation()
            elif self.config.mutation_method == MutationMethod.SWAP:
                self._swap_mutation()
            elif self.config.mutation_method == MutationMethod.INVERSION:
                self._inversion_mutation()
            else:  # Default to flip
                self._flip_mutation()
            
            self.last_modified_generation = generation
            self.fitness_score = None  # Invalidate cached fitness
    
    def _flip_mutation(self):
        """Flip random cells in the pattern."""
        for _ in range(self.config.cells_to_mutate):
            x = np.random.randint(0, self.pattern.shape[0])
            y = np.random.randint(0, self.pattern.shape[1])
            self.pattern[x, y] = 1 - self.pattern[x, y]
    
    def _swap_mutation(self):
        """Swap values of two random cells."""
        positions = [(i, j) for i in range(self.pattern.shape[0]) 
                    for j in range(self.pattern.shape[1])]
        if len(positions) >= 2:
            pos1, pos2 = np.random.choice(len(positions), 2, replace=False)
            x1, y1 = positions[pos1]
            x2, y2 = positions[pos2]
            self.pattern[x1, y1], self.pattern[x2, y2] = self.pattern[x2, y2], self.pattern[x1, y1]
    
    def _inversion_mutation(self):
        """Invert a random rectangular region."""
        x1, x2 = sorted(np.random.randint(0, self.pattern.shape[0], 2))
        y1, y2 = sorted(np.random.randint(0, self.pattern.shape[1], 2))
        self.pattern[x1:x2+1, y1:y2+1] = 1 - self.pattern[x1:x2+1, y1:y2+1]
    
    def copy(self):
        """Create a deep copy of this individual."""
        new_individual = Individual(self.pattern, self.config)
        new_individual.fitness_score = self.fitness_score
        new_individual.fitness_components = self.fitness_components.copy()
        new_individual.age = self.age
        new_individual.generation_born = self.generation_born
        new_individual.max_population = self.max_population
        new_individual.longevity = self.longevity
        new_individual.final_population = self.final_population
        new_individual.stability_score = self.stability_score
        return new_individual
    
    def get_pattern_string(self) -> str:
        """Get a string representation of the pattern for hashing/comparison."""
        return ''.join([''.join(map(str, row.astype(int))) for row in self.pattern])
    
    def is_valid_methuselah(self) -> bool:
        """
        Check if this individual meets the minimum criteria for a methuselah.
        
        Returns:
            True if this is a valid methuselah, False otherwise
        """
        if self.fitness_score is None:
            self.evaluate_fitness()
        
        # Ensure we return a Python boolean, not numpy boolean
        return bool(self.longevity >= self.config.min_required_fitness and 
                   self.max_population > int(np.sum(self.pattern)))
    
    def __str__(self) -> str:
        """String representation of the individual."""
        return (f"Individual(fitness={self.fitness_score:.2f}, "
                f"longevity={self.longevity}, max_pop={self.max_population}, "
                f"stability={self.stability_score:.3f})")
    
    def __repr__(self) -> str:
        return self.__str__()
    
    def __lt__(self, other):
        """Enable sorting by fitness score."""
        if self.fitness_score is None:
            self.evaluate_fitness()
        if other.fitness_score is None:
            other.evaluate_fitness()
        return self.fitness_score < other.fitness_score
