"""
Demo script showcasing the enhanced Genetic Algorithm capabilities.
This demonstrates the comprehensive improvements made to the project.
"""

import numpy as np
import matplotlib.pyplot as plt
from genetic_algorithm_enhanced import GeneticAlgorithmEngine
from config import FAST_CONFIG, DEFAULT_CONFIG
from population import Population
from individual import Individual

def demo_enhanced_features():
    """Demonstrate the enhanced features of the genetic algorithm."""
    print("🌟 Enhanced Genetic Algorithm Demo")
    print("=" * 50)
    
    # 1. Test comprehensive configuration system
    print("\n1. 📋 Configuration System Demo")
    print(f"   Fast Config: {FAST_CONFIG.population_size} individuals, {FAST_CONFIG.max_generations} generations")
    print(f"   Selection: {FAST_CONFIG.selection_method.value}")
    print(f"   Crossover: {FAST_CONFIG.crossover_method.value}")
    print(f"   Mutation: {FAST_CONFIG.mutation_method.value}")
    
    # 2. Test Individual class with advanced features
    print("\n2. 🧬 Individual Class Demo")
    
    # Create a simple glider pattern
    glider_pattern = np.array([
        [0, 1, 0, 0, 0],
        [0, 0, 1, 0, 0],
        [1, 1, 1, 0, 0],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0]
    ])
    individual = Individual(glider_pattern, FAST_CONFIG)
    
    individual.evaluate_fitness()
    
    print(f"   Glider Pattern Fitness: {individual.fitness_score:.2f}")
    print(f"   Longevity: {individual.longevity} generations")
    print(f"   Max Population: {individual.max_population} cells")
    print(f"   Stability Score: {individual.stability_score:.3f}")
    print(f"   Is Valid Methuselah: {individual.is_valid_methuselah()}")
    
    # 3. Test Population class with advanced operations
    print("\n3. 👥 Population Class Demo")
    population = Population(FAST_CONFIG)
    population.initialize_random()
    
    print(f"   Initial Population Size: {len(population.individuals)}")
    print(f"   Initial Best Fitness: {population.best_individual.fitness_score:.2f}")
    print(f"   Initial Diversity: {population._calculate_diversity():.3f}")
    
    # Evolve for a few generations
    for gen in range(3):
        population.next_generation()
        stats = population.get_statistics_summary()
        print(f"   Gen {gen+1}: Best={stats['best_individual']['fitness']:.2f}, "
              f"Avg={stats['fitness']['average']:.2f}, "
              f"Diversity={stats['diversity']:.3f}")
    
    # 4. Demonstrate visualization capabilities
    print("\n4. 📊 Visualization Demo")
    print("   Creating fitness evolution plot...")
    
    plt.figure(figsize=(12, 8))
    
    # Plot 1: Fitness evolution
    plt.subplot(2, 2, 1)
    generations = list(range(len(population.fitness_history)))
    best_fitness = [stats['best'] for stats in population.fitness_history]
    avg_fitness = [stats['average'] for stats in population.fitness_history]
    
    plt.plot(generations, best_fitness, 'b-', label='Best Fitness', linewidth=2)
    plt.plot(generations, avg_fitness, 'r--', label='Average Fitness')
    plt.xlabel('Generation')
    plt.ylabel('Fitness')
    plt.title('Fitness Evolution')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Plot 2: Current best pattern
    plt.subplot(2, 2, 2)
    plt.imshow(population.best_individual.pattern, cmap='RdYlBu', interpolation='nearest')
    plt.title(f'Best Pattern (Fitness: {population.best_individual.fitness_score:.2f})')
    plt.colorbar()
    
    # Plot 3: Fitness distribution
    plt.subplot(2, 2, 3)
    fitness_scores = [ind.fitness_score for ind in population.individuals]
    plt.hist(fitness_scores, bins=10, alpha=0.7, color='skyblue', edgecolor='black')
    plt.xlabel('Fitness Score')
    plt.ylabel('Frequency')
    plt.title('Fitness Distribution')
    plt.grid(True, alpha=0.3)
    
    # Plot 4: Algorithm statistics
    plt.subplot(2, 2, 4)
    stats_text = f"""
    Algorithm Statistics:
    
    • Population Size: {FAST_CONFIG.population_size}
    • Current Generation: {population.generation}
    • Total Evaluations: {population.total_evaluations:,}
    • Best Fitness: {population.best_individual.fitness_score:.2f}
    print(f"   • Population Diversity: {population._calculate_diversity():.3f}")
    • Valid Methuselahs: {len(population.get_valid_methuselahs())}
    
    Best Individual:
    • Longevity: {population.best_individual.longevity} gen
    • Max Population: {population.best_individual.max_population}
    • Stability: {population.best_individual.stability_score:.3f}
    """
    
    plt.text(0.05, 0.95, stats_text, transform=plt.gca().transAxes, 
             fontsize=10, verticalalignment='top', fontfamily='monospace',
             bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))
    plt.axis('off')
    plt.title('Current Statistics')
    
    plt.tight_layout()
    plt.show()
    
    # 5. Test comprehensive statistics
    print("\n5. 📈 Statistics System Demo")
    final_stats = population.get_statistics_summary()
    print(f"   Current Generation: {final_stats['generation']}")
    print(f"   Best Individual Fitness: {final_stats['best_individual']['fitness']:.2f}")
    print(f"   Average Fitness: {final_stats['fitness']['average']:.2f}")
    print(f"   Standard Deviation: {final_stats['fitness']['std']:.2f}")
    print(f"   Population Diversity: {final_stats['diversity']:.3f}")
    print(f"   Valid Methuselahs: {final_stats['valid_methuselahs']}")
    print(f"   Stagnation Counter: {final_stats['stagnation_counter']}")
    
    print("\n✨ Demo completed! The enhanced genetic algorithm includes:")
    print("   • Comprehensive OOP architecture")
    print("   • Advanced fitness evaluation with multiple components")
    print("   • Multiple selection, crossover, and mutation methods")
    print("   • Real-time visualization and statistics tracking")
    print("   • Configurable parameters with validation")
    print("   • Full test suite ensuring reliability")
    print("   • Enhanced pattern analysis and methuselah discovery")


def compare_before_after():
    """Compare the old simple plotting with new comprehensive visualization."""
    print("\n🔄 Before vs After Comparison")
    print("=" * 40)
    
    print("BEFORE (Simple plotting):")
    print("• Single basic plot showing fitness over time")
    print("• Limited information display")
    print("• No real-time updates during evolution")
    print("• Basic pattern visualization")
    
    print("\nAFTER (Enhanced visualization):")
    print("• Multiple coordinated plots showing:")
    print("  - Fitness evolution (best + average)")
    print("  - Population diversity tracking")
    print("  - Methuselah discovery rate")
    print("  - Current best pattern visualization")
    print("  - Fitness distribution histograms")
    print("  - Pattern characteristic scatter plots")
    print("  - Algorithm efficiency metrics")
    print("  - Comprehensive statistics panel")
    print("• Real-time updates during evolution")
    print("• Export capabilities for results")
    print("• Top patterns showcase")
    

if __name__ == '__main__':
    demo_enhanced_features()
    compare_before_after()
