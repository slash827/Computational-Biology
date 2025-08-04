"""
Enhanced Population class for the Genetic Algorithm.
Manages a collection of individuals and genetic operations.
"""

import numpy as np
import random
from typing import List, Optional, Dict, Any
from individual import Individual
from config import GeneticConfig, SelectionMethod, CrossoverMethod


class Population:
    """
    Manages a population of individuals in the genetic algorithm.
    Handles selection, crossover, mutation, and population statistics.
    """
    
    def __init__(self, config: GeneticConfig):
        """
        Initialize a new population.
        
        Args:
            config: GeneticConfig object with algorithm parameters
        """
        self.config = config
        self.individuals: List[Individual] = []
        self.generation = 0
        self.best_individual: Optional[Individual] = None
        self.fitness_history: List[Dict[str, float]] = []
        self.diversity_history: List[float] = []
        self.stagnation_counter = 0
        
        # Performance tracking
        self.total_evaluations = 0
        self.unique_patterns_seen = set()
    
    def initialize_random(self) -> None:
        """Initialize population with random individuals."""
        self.individuals.clear()
        
        for _ in range(self.config.population_size):
            # Create random pattern
            pattern = np.random.randint(0, 2, size=(self.config.pattern_size, self.config.pattern_size))
            individual = Individual(pattern, self.config)
            individual.generation_born = self.generation
            self.individuals.append(individual)
        
        self._update_statistics()
    
    def initialize_with_seeds(self, seed_patterns: List[np.ndarray]) -> None:
        """
        Initialize population with provided seed patterns and random individuals.
        
        Args:
            seed_patterns: List of numpy arrays representing initial patterns
        """
        self.individuals.clear()
        
        # Add seed patterns
        for pattern in seed_patterns:
            if len(self.individuals) < self.config.population_size:
                individual = Individual(pattern, self.config)
                individual.generation_born = self.generation
                self.individuals.append(individual)
        
        # Fill remaining slots with random individuals
        while len(self.individuals) < self.config.population_size:
            pattern = np.random.randint(0, 2, size=(self.config.pattern_size, self.config.pattern_size))
            individual = Individual(pattern, self.config)
            individual.generation_born = self.generation
            self.individuals.append(individual)
        
        self._update_statistics()
    
    def evaluate_fitness(self) -> None:
        """Evaluate fitness for all individuals in the population."""
        for individual in self.individuals:
            if individual.fitness_score is None:
                individual.evaluate_fitness()
                self.total_evaluations += 1
        
        self._update_statistics()
    
    def select_parents(self, count: int) -> List[Individual]:
        """
        Select parents for reproduction.
        
        Args:
            count: Number of parents to select
            
        Returns:
            List of selected parent individuals
        """
        if self.config.selection_method == SelectionMethod.ROULETTE:
            return self._roulette_selection(count)
        elif self.config.selection_method == SelectionMethod.TOURNAMENT:
            return self._tournament_selection(count)
        elif self.config.selection_method == SelectionMethod.RANK_BASED:
            return self._rank_based_selection(count)
        else:  # Default to roulette
            return self._roulette_selection(count)
    
    def _roulette_selection(self, count: int) -> List[Individual]:
        """Roulette wheel selection based on fitness scores."""
        fitness_scores = [max(0.1, ind.fitness_score) for ind in self.individuals]  # Ensure positive
        total_fitness = sum(fitness_scores)
        
        if total_fitness == 0:
            return random.choices(self.individuals, k=count)
        
        weights = [score / total_fitness for score in fitness_scores]
        return random.choices(self.individuals, weights=weights, k=count)
    
    def _tournament_selection(self, count: int) -> List[Individual]:
        """Tournament selection with configurable tournament size."""
        selected = []
        
        for _ in range(count):
            tournament = random.sample(self.individuals, 
                                     min(self.config.tournament_size, len(self.individuals)))
            winner = max(tournament, key=lambda ind: ind.fitness_score)
            selected.append(winner)
        
        return selected
    
    def _rank_based_selection(self, count: int) -> List[Individual]:
        """Rank-based selection to reduce selection pressure."""
        sorted_individuals = sorted(self.individuals, key=lambda ind: ind.fitness_score)
        ranks = list(range(1, len(sorted_individuals) + 1))
        
        selected = []
        for _ in range(count):
            chosen_idx = random.choices(range(len(sorted_individuals)), weights=ranks)[0]
            selected.append(sorted_individuals[chosen_idx])
        
        return selected
    
    def crossover(self, parent1: Individual, parent2: Individual) -> Optional[Individual]:
        """
        Create offspring through crossover of two parents.
        
        Args:
            parent1: First parent individual
            parent2: Second parent individual
            
        Returns:
            New offspring individual or None if crossover didn't occur
        """
        if random.random() > self.config.crossover_probability:
            return None
        
        if self.config.crossover_method == CrossoverMethod.DIAGONAL:
            return self._diagonal_crossover(parent1, parent2)
        elif self.config.crossover_method == CrossoverMethod.SINGLE_POINT:
            return self._single_point_crossover(parent1, parent2)
        elif self.config.crossover_method == CrossoverMethod.TWO_POINT:
            return self._two_point_crossover(parent1, parent2)
        elif self.config.crossover_method == CrossoverMethod.UNIFORM:
            return self._uniform_crossover(parent1, parent2)
        else:  # Default to diagonal
            return self._diagonal_crossover(parent1, parent2)
    
    def _diagonal_crossover(self, parent1: Individual, parent2: Individual) -> Individual:
        """Original diagonal crossover method."""
        new_pattern = np.copy(parent1.pattern)
        length = self.config.pattern_size
        
        for i in range(length - 1):
            new_pattern[i][:length-1-i] = parent2.pattern[i][:length-1-i]
        
        offspring = Individual(new_pattern, self.config)
        offspring.generation_born = self.generation
        return offspring
    
    def _single_point_crossover(self, parent1: Individual, parent2: Individual) -> Individual:
        """Single point crossover."""
        flat1 = parent1.pattern.flatten()
        flat2 = parent2.pattern.flatten()
        
        crossover_point = random.randint(1, len(flat1) - 1)
        offspring_flat = np.concatenate([flat1[:crossover_point], flat2[crossover_point:]])
        
        offspring_pattern = offspring_flat.reshape(parent1.pattern.shape)
        offspring = Individual(offspring_pattern, self.config)
        offspring.generation_born = self.generation
        return offspring
    
    def _two_point_crossover(self, parent1: Individual, parent2: Individual) -> Individual:
        """Two point crossover."""
        flat1 = parent1.pattern.flatten()
        flat2 = parent2.pattern.flatten()
        
        point1, point2 = sorted(random.sample(range(len(flat1)), 2))
        offspring_flat = np.concatenate([flat1[:point1], flat2[point1:point2], flat1[point2:]])
        
        offspring_pattern = offspring_flat.reshape(parent1.pattern.shape)
        offspring = Individual(offspring_pattern, self.config)
        offspring.generation_born = self.generation
        return offspring
    
    def _uniform_crossover(self, parent1: Individual, parent2: Individual) -> Individual:
        """Uniform crossover with 50% probability for each gene."""
        mask = np.random.randint(0, 2, size=parent1.pattern.shape)
        offspring_pattern = np.where(mask, parent1.pattern, parent2.pattern)
        
        offspring = Individual(offspring_pattern, self.config)
        offspring.generation_born = self.generation
        return offspring
    
    def next_generation(self) -> None:
        """Evolve the population to the next generation."""
        self.generation += 1
        
        # Ensure all individuals are evaluated
        self.evaluate_fitness()
        
        # Sort population by fitness (descending)
        self.individuals.sort(key=lambda ind: ind.fitness_score, reverse=True)
        
        # Elitism: preserve best individuals
        elite_count = self.config.get_elitist_count()
        new_population = [ind.copy() for ind in self.individuals[:elite_count]]
        
        # Generate offspring to fill remaining population
        offspring_needed = self.config.population_size - elite_count
        offspring_count = 0
        
        while offspring_count < offspring_needed:
            # Select parents
            parents = self.select_parents(2)
            parent1, parent2 = parents[0], parents[1]
            
            # Create offspring through crossover
            offspring = self.crossover(parent1, parent2)
            
            if offspring is not None:
                # Apply mutation
                offspring.mutate(self.generation)
                
                # Add to new population if valid
                new_population.append(offspring)
                offspring_count += 1
        
        # Update population
        self.individuals = new_population
        self._update_statistics()
        self._check_stagnation()
    
    def _update_statistics(self) -> None:
        """Update population statistics and tracking."""
        if not self.individuals:
            return
        
        # Ensure fitness is evaluated
        for ind in self.individuals:
            if ind.fitness_score is None:
                ind.evaluate_fitness()
                self.total_evaluations += 1
        
        # Update best individual
        current_best = max(self.individuals, key=lambda ind: ind.fitness_score)
        if self.best_individual is None or current_best.fitness_score > self.best_individual.fitness_score:
            self.best_individual = current_best.copy()
            self.stagnation_counter = 0
        
        # Record fitness statistics
        fitness_scores = [ind.fitness_score for ind in self.individuals]
        self.fitness_history.append({
            'generation': self.generation,
            'best': max(fitness_scores),
            'average': np.mean(fitness_scores),
            'worst': min(fitness_scores),
            'std': np.std(fitness_scores)
        })
        
        # Calculate and record diversity
        diversity = self._calculate_diversity()
        self.diversity_history.append(diversity)
        
        # Track unique patterns
        for ind in self.individuals:
            pattern_str = ind.get_pattern_string()
            self.unique_patterns_seen.add(pattern_str)
    
    def _calculate_diversity(self) -> float:
        """Calculate population diversity based on pattern differences."""
        if len(self.individuals) < 2:
            return 0.0
        
        total_distance = 0
        comparisons = 0
        
        for i in range(len(self.individuals)):
            for j in range(i + 1, len(self.individuals)):
                # Hamming distance between patterns
                distance = np.sum(self.individuals[i].pattern != self.individuals[j].pattern)
                total_distance += distance
                comparisons += 1
        
        # Normalize by maximum possible distance
        max_distance = self.config.pattern_size ** 2
        return (total_distance / comparisons) / max_distance if comparisons > 0 else 0.0
    
    def _check_stagnation(self) -> None:
        """Check for population stagnation."""
        if len(self.fitness_history) >= 2:
            current_best = self.fitness_history[-1]['best']
            previous_best = self.fitness_history[-2]['best']
            
            if current_best <= previous_best:
                self.stagnation_counter += 1
            else:
                self.stagnation_counter = 0
    
    def is_converged(self) -> bool:
        """Check if population has converged."""
        if len(self.diversity_history) == 0:
            return False
        
        return (self.diversity_history[-1] < self.config.convergence_threshold or
                self.stagnation_counter >= self.config.stagnation_limit)
    
    def get_best_individuals(self, count: int = 5) -> List[Individual]:
        """Get the best individuals from the population."""
        sorted_individuals = sorted(self.individuals, key=lambda ind: ind.fitness_score, reverse=True)
        return sorted_individuals[:count]
    
    def get_valid_methuselahs(self) -> List[Individual]:
        """Get all individuals that qualify as valid methuselahs."""
        return [ind for ind in self.individuals if ind.is_valid_methuselah()]
    
    def get_statistics_summary(self) -> Dict[str, Any]:
        """Get comprehensive population statistics."""
        if not self.fitness_history:
            return {}
        
        current_stats = self.fitness_history[-1]
        valid_methuselahs = self.get_valid_methuselahs()
        
        return {
            'generation': self.generation,
            'population_size': len(self.individuals),
            'fitness': current_stats,
            'diversity': self.diversity_history[-1] if self.diversity_history else 0,
            'valid_methuselahs': len(valid_methuselahs),
            'stagnation_counter': self.stagnation_counter,
            'total_evaluations': self.total_evaluations,
            'unique_patterns': len(self.unique_patterns_seen),
            'best_individual': {
                'fitness': self.best_individual.fitness_score if self.best_individual else 0,
                'longevity': self.best_individual.longevity if self.best_individual else 0,
                'max_population': self.best_individual.max_population if self.best_individual else 0
            }
        }
    
    def __str__(self) -> str:
        """String representation of the population."""
        stats = self.get_statistics_summary()
        return (f"Population(gen={self.generation}, "
                f"best_fitness={stats['best_individual']['fitness']:.2f}, "
                f"diversity={stats['diversity']:.3f}, "
                f"methuselahs={stats['valid_methuselahs']})")
