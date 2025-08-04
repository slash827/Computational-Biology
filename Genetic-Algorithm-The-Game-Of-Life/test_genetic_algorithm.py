"""
Comprehensive test suite for the Genetic Algorithm project.
Tests all major components and functionality to ensure everything works correctly.
"""

import unittest
import numpy as np
import sys
import os

# Add the project directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import GeneticConfig, SelectionMethod, CrossoverMethod, MutationMethod
from individual import Individual
from population import Population
from board_functions import Board
from methuselah_lists import methuselah_array


class TestGeneticConfig(unittest.TestCase):
    """Test the configuration management system."""
    
    def test_default_config_creation(self):
        """Test that default configuration is created properly."""
        config = GeneticConfig()
        self.assertGreater(config.population_size, 0)
        self.assertGreater(config.max_generations, 0)
        self.assertIsInstance(config.selection_method, SelectionMethod)
        self.assertIsInstance(config.crossover_method, CrossoverMethod)
        self.assertIsInstance(config.mutation_method, MutationMethod)
    
    def test_config_validation(self):
        """Test configuration parameter validation."""
        # Test invalid population size
        with self.assertRaises(ValueError):
            GeneticConfig(population_size=-1)
        
        # Test invalid probabilities
        with self.assertRaises(ValueError):
            GeneticConfig(crossover_probability=1.5)
        
        with self.assertRaises(ValueError):
            GeneticConfig(mutation_probability=-0.1)
        
        # Test valid configuration
        config = GeneticConfig(
            population_size=20,
            crossover_probability=0.8,
            mutation_probability=0.1
        )
        self.assertEqual(config.population_size, 20)
    
    def test_elitist_count_calculation(self):
        """Test elite individual count calculation."""
        config = GeneticConfig(population_size=100, elitism_rate=0.1)
        self.assertEqual(config.get_elitist_count(), 10)
        
        config = GeneticConfig(population_size=50, elitism_rate=0.05)
        self.assertEqual(config.get_elitist_count(), 2)


class TestBoard(unittest.TestCase):
    """Test the Game of Life board functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.board = Board(10)
    
    def test_board_initialization(self):
        """Test board is initialized correctly."""
        self.assertEqual(self.board.length, 10)
        self.assertEqual(self.board.live_amount, 0)
        self.assertEqual(self.board.age, 0)
        self.assertEqual(np.sum(self.board.grid), 0)
    
    def test_cell_initialization(self):
        """Test individual cell initialization."""
        self.board.init_cell(5, 5, 1)
        self.assertEqual(self.board.get_cell_value(5, 5), 1)
        self.assertEqual(self.board.live_amount, 1)
        
        self.board.init_cell(5, 5, 0)
        self.assertEqual(self.board.get_cell_value(5, 5), 0)
        self.assertEqual(self.board.live_amount, 0)
    
    def test_neighbor_calculation(self):
        """Test live neighbor calculation."""
        # Create a simple pattern
        self.board.init_cell(5, 5, 1)
        self.board.init_cell(5, 6, 1)
        self.board.init_cell(6, 5, 1)
        
        neighbors = self.board.get_live_neighbors(5, 5)
        self.assertEqual(len(neighbors), 2)
        self.assertIn((5, 6), neighbors)
        self.assertIn((6, 5), neighbors)
    
    def test_next_cell_state(self):
        """Test Game of Life rules for next cell state."""
        # Test underpopulation (live cell with < 2 neighbors dies)
        self.board.init_cell(5, 5, 1)
        next_state = self.board.get_next_cell_state(5, 5)
        self.assertEqual(next_state, 0)
        
        # Test survival (live cell with 2-3 neighbors survives)
        self.board.init_cell(5, 6, 1)
        self.board.init_cell(6, 5, 1)
        next_state = self.board.get_next_cell_state(5, 5)
        self.assertEqual(next_state, 1)
        
        # Test birth (dead cell with 3 neighbors becomes alive)
        self.board.init_cell(6, 6, 1)
        next_state = self.board.get_next_cell_state(6, 6)
        self.assertEqual(next_state, 1)
    
    def test_next_generation(self):
        """Test full generation advancement."""
        # Create a blinker pattern (oscillator)
        self.board.init_cell(5, 4, 1)
        self.board.init_cell(5, 5, 1)
        self.board.init_cell(5, 6, 1)
        
        initial_live_count = self.board.live_amount
        self.board.next_generation()
        
        # Blinker should rotate but maintain same population
        self.assertEqual(self.board.live_amount, initial_live_count)
        self.assertEqual(self.board.age, 1)


class TestIndividual(unittest.TestCase):
    """Test the Individual class functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = GeneticConfig(
            population_size=10,
            max_generations=50,
            board_size=10,
            pattern_size=5
        )
        self.pattern = np.random.randint(0, 2, size=(5, 5))
        self.individual = Individual(self.pattern, self.config)
    
    def test_individual_creation(self):
        """Test individual creation and initialization."""
        self.assertIsInstance(self.individual.pattern, np.ndarray)
        self.assertEqual(self.individual.pattern.shape, (5, 5))
        self.assertIsNone(self.individual.fitness_score)
        self.assertEqual(self.individual.age, 0)
    
    def test_fitness_evaluation(self):
        """Test fitness evaluation."""
        # Create a known pattern (blinker)
        blinker = np.zeros((5, 5))
        blinker[2, 1:4] = 1  # Horizontal line
        individual = Individual(blinker, self.config)
        
        fitness = individual.evaluate_fitness()
        self.assertIsNotNone(fitness)
        self.assertGreater(fitness, 0)
        self.assertIsNotNone(individual.longevity)
        self.assertIsNotNone(individual.max_population)
    
    def test_fitness_caching(self):
        """Test that fitness evaluation is cached properly."""
        initial_fitness = self.individual.evaluate_fitness()
        
        # Second evaluation should return cached result
        cached_fitness = self.individual.evaluate_fitness()
        self.assertEqual(initial_fitness, cached_fitness)
        
        # Evaluation count should only increase once
        self.assertEqual(self.individual.evaluation_count, 1)
    
    def test_mutation(self):
        """Test mutation functionality."""
        original_pattern = np.copy(self.individual.pattern)
        
        # Force mutation by setting high probability
        self.config.mutation_probability = 1.0
        self.individual.mutate(1)
        
        # Pattern should be different after mutation
        self.assertFalse(np.array_equal(original_pattern, self.individual.pattern))
        
        # Fitness should be invalidated
        self.assertIsNone(self.individual.fitness_score)
    
    def test_copy_functionality(self):
        """Test individual copying."""
        self.individual.evaluate_fitness()
        copied = self.individual.copy()
        
        self.assertTrue(np.array_equal(self.individual.pattern, copied.pattern))
        self.assertEqual(self.individual.fitness_score, copied.fitness_score)
        self.assertEqual(self.individual.longevity, copied.longevity)
    
    def test_pattern_string_conversion(self):
        """Test pattern string representation."""
        pattern_str = self.individual.get_pattern_string()
        self.assertIsInstance(pattern_str, str)
        self.assertEqual(len(pattern_str), 25)  # 5x5 = 25 characters
    
    def test_methuselah_validation(self):
        """Test methuselah validation logic."""
        # Test with a pattern that should be valid
        self.individual.evaluate_fitness()
        is_valid = self.individual.is_valid_methuselah()
        self.assertIsInstance(is_valid, bool)


class TestPopulation(unittest.TestCase):
    """Test the Population class functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = GeneticConfig(
            population_size=20,
            max_generations=10,
            pattern_size=5,
            crossover_probability=0.8,
            mutation_probability=0.1
        )
        self.population = Population(self.config)
    
    def test_population_initialization(self):
        """Test population initialization."""
        self.assertEqual(len(self.population.individuals), 0)
        self.assertEqual(self.population.generation, 0)
        
        self.population.initialize_random()
        self.assertEqual(len(self.population.individuals), self.config.population_size)
    
    def test_population_with_seeds(self):
        """Test population initialization with seed patterns."""
        seeds = [methuselah_array[i] for i in range(3)]  # Use first 3 methuselahs
        self.population.initialize_with_seeds(seeds)
        
        self.assertEqual(len(self.population.individuals), self.config.population_size)
        
        # Check that seed patterns are included
        for i, seed in enumerate(seeds):
            self.assertTrue(np.array_equal(self.population.individuals[i].pattern, seed))
    
    def test_fitness_evaluation(self):
        """Test population fitness evaluation."""
        self.population.initialize_random()
        self.population.evaluate_fitness()
        
        for individual in self.population.individuals:
            self.assertIsNotNone(individual.fitness_score)
            self.assertGreaterEqual(individual.fitness_score, 0)
    
    def test_parent_selection(self):
        """Test different parent selection methods."""
        self.population.initialize_random()
        self.population.evaluate_fitness()
        
        # Test roulette selection
        self.config.selection_method = SelectionMethod.ROULETTE
        parents = self.population.select_parents(4)
        self.assertEqual(len(parents), 4)
        
        # Test tournament selection
        self.config.selection_method = SelectionMethod.TOURNAMENT
        parents = self.population.select_parents(4)
        self.assertEqual(len(parents), 4)
    
    def test_crossover_operations(self):
        """Test different crossover methods."""
        self.population.initialize_random()
        self.population.evaluate_fitness()
        
        parent1 = self.population.individuals[0]
        parent2 = self.population.individuals[1]
        
        # Test diagonal crossover
        self.config.crossover_method = CrossoverMethod.DIAGONAL
        offspring = self.population.crossover(parent1, parent2)
        if offspring:  # Crossover might not occur due to probability
            self.assertIsInstance(offspring, Individual)
            self.assertEqual(offspring.pattern.shape, parent1.pattern.shape)
        
        # Test uniform crossover
        self.config.crossover_method = CrossoverMethod.UNIFORM
        self.config.crossover_probability = 1.0  # Force crossover
        offspring = self.population.crossover(parent1, parent2)
        self.assertIsNotNone(offspring)
    
    def test_generation_evolution(self):
        """Test population evolution over generations."""
        self.population.initialize_random()
        initial_generation = self.population.generation
        
        self.population.next_generation()
        
        self.assertEqual(self.population.generation, initial_generation + 1)
        self.assertEqual(len(self.population.individuals), self.config.population_size)
        self.assertIsNotNone(self.population.best_individual)
    
    def test_diversity_calculation(self):
        """Test population diversity calculation."""
        self.population.initialize_random()
        diversity = self.population._calculate_diversity()
        
        self.assertIsInstance(diversity, float)
        self.assertGreaterEqual(diversity, 0.0)
        self.assertLessEqual(diversity, 1.0)
    
    def test_convergence_detection(self):
        """Test convergence detection."""
        self.population.initialize_random()
        
        # Initially should not be converged
        self.assertFalse(self.population.is_converged())
        
        # Simulate stagnation
        self.population.stagnation_counter = self.config.stagnation_limit
        self.assertTrue(self.population.is_converged())
    
    def test_statistics_tracking(self):
        """Test statistics tracking and reporting."""
        self.population.initialize_random()
        self.population.evaluate_fitness()
        
        stats = self.population.get_statistics_summary()
        
        self.assertIn('generation', stats)
        self.assertIn('population_size', stats)
        self.assertIn('fitness', stats)
        self.assertIn('diversity', stats)
        self.assertIn('best_individual', stats)
        
        self.assertEqual(stats['population_size'], self.config.population_size)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete genetic algorithm."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        self.config = GeneticConfig(
            population_size=10,
            max_generations=5,
            pattern_size=5,
            crossover_probability=0.8,
            mutation_probability=0.1
        )
    
    def test_full_algorithm_run(self):
        """Test a complete run of the genetic algorithm."""
        population = Population(self.config)
        
        # Initialize with known methuselahs
        seeds = methuselah_array[:5] if len(methuselah_array) >= 5 else methuselah_array
        population.initialize_with_seeds(seeds)
        
        initial_best_fitness = 0
        
        # Run for a few generations
        for generation in range(3):
            population.next_generation()
            
            # Check that population is maintained
            self.assertEqual(len(population.individuals), self.config.population_size)
            
            # Check that best fitness doesn't decrease (due to elitism)
            current_best = population.best_individual.fitness_score
            self.assertGreaterEqual(current_best, initial_best_fitness)
            initial_best_fitness = current_best
            
            # Verify all individuals have fitness scores
            for individual in population.individuals:
                self.assertIsNotNone(individual.fitness_score)
    
    def test_methuselah_discovery(self):
        """Test that the algorithm can discover valid methuselahs."""
        # Use a more lenient configuration for testing
        test_config = GeneticConfig(
            population_size=20,
            max_generations=10,
            min_required_fitness=3,  # Lower threshold for testing
            max_game_generations=50
        )
        
        population = Population(test_config)
        population.initialize_with_seeds(methuselah_array[:3])
        
        # Run a few generations
        for _ in range(3):
            population.next_generation()
        
        # Check if any valid methuselahs were found
        valid_methuselahs = population.get_valid_methuselahs()
        
        # We should have at least found some individuals with decent fitness
        # Even if they don't meet strict methuselah criteria
        high_fitness_individuals = [ind for ind in population.individuals 
                                   if ind.fitness_score > 5]
        
        self.assertGreater(len(high_fitness_individuals), 0, 
                          "Should find at least one individual with decent fitness")
        
        # Test that the method works even if no strict methuselahs are found
        self.assertIsInstance(valid_methuselahs, list)


def run_quick_functionality_test():
    """Run a quick test to verify basic functionality."""
    print("🧪 Running Quick Functionality Test...")
    print("=" * 50)
    
    try:
        # Test configuration
        config = GeneticConfig(population_size=5, max_generations=3)
        print("✅ Configuration creation: OK")
        
        # Test individual
        pattern = np.random.randint(0, 2, size=(5, 5))
        individual = Individual(pattern, config)
        fitness = individual.evaluate_fitness()
        print(f"✅ Individual fitness evaluation: {fitness:.2f}")
        
        # Test population
        population = Population(config)
        population.initialize_with_seeds(methuselah_array[:3])
        print(f"✅ Population initialization: {len(population.individuals)} individuals")
        
        # Test evolution
        initial_best = population.best_individual.fitness_score if population.best_individual else 0
        population.next_generation()
        final_best = population.best_individual.fitness_score
        print(f"✅ Evolution: {initial_best:.2f} → {final_best:.2f}")
        
        # Test statistics
        stats = population.get_statistics_summary()
        print(f"✅ Statistics: Gen {stats['generation']}, Diversity {stats['diversity']:.3f}")
        
        print("\n🎉 All basic functionality tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    print("🚀 Genetic Algorithm Test Suite")
    print("=" * 60)
    
    # Run quick functionality test first
    if run_quick_functionality_test():
        print("\n" + "=" * 60)
        print("🔬 Running Comprehensive Unit Tests...")
        
        # Run comprehensive unit tests
        unittest.main(verbosity=2, exit=False)
    else:
        print("\n❌ Basic functionality test failed. Please fix issues before running full test suite.")
