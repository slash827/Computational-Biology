"""
Enhanced Genetic Algorithm Engine for methuselah discovery.
Main orchestrator that coordinates all components and provides comprehensive analysis.
"""

import numpy as np
import time
import matplotlib.pyplot as plt
from typing import List, Dict, Optional, Any
import json
from datetime import datetime

from config import GeneticConfig, DEFAULT_CONFIG, FAST_CONFIG, THOROUGH_CONFIG
from individual import Individual
from population import Population
from methuselah_lists import methuselah_array
from plotting import present_methuselah


class GeneticAlgorithmEngine:
    """
    Main genetic algorithm engine that orchestrates the entire methuselah discovery process.
    """
    
    def __init__(self, config: GeneticConfig = None):
        """
        Initialize the genetic algorithm engine.
        
        Args:
            config: Configuration object (uses DEFAULT_CONFIG if None)
        """
        self.config = config or DEFAULT_CONFIG
        self.population: Optional[Population] = None
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        
        # Results tracking
        self.run_history: List[Dict[str, Any]] = []
        self.best_methuselahs: List[Individual] = []
        self.convergence_data: Dict[str, List] = {
            'generation': [],
            'best_fitness': [],
            'avg_fitness': [],
            'diversity': [],
            'valid_methuselahs': []
        }
        
        # Performance tracking
        self.total_evaluations = 0
        self.patterns_discovered = set()
    
    def run(self, 
            use_seed_patterns: bool = True,
            show_progress: bool = True,
            save_results: bool = True) -> Dict[str, Any]:
        """
        Run the complete genetic algorithm.
        
        Args:
            use_seed_patterns: Whether to initialize with known methuselahs
            show_progress: Whether to show real-time progress
            save_results: Whether to save results to file
            
        Returns:
            Dictionary containing comprehensive results
        """
        print("🧬 Starting Enhanced Genetic Algorithm for Methuselah Discovery")
        print("=" * 70)
        print(f"Configuration: {self.config.population_size} individuals, "
              f"{self.config.max_generations} max generations")
        print(f"Board size: {self.config.board_size}x{self.config.board_size}, "
              f"Pattern size: {self.config.pattern_size}x{self.config.pattern_size}")
        print(f"Selection: {self.config.selection_method.value}, "
              f"Crossover: {self.config.crossover_method.value}")
        print()
        
        self.start_time = time.time()
        
        # Initialize population
        self.population = Population(self.config)
        
        if use_seed_patterns and methuselah_array:
            print(f"🌱 Initializing with {len(methuselah_array)} known methuselah patterns...")
            self.population.initialize_with_seeds(methuselah_array)
        else:
            print("🎲 Initializing with random patterns...")
            self.population.initialize_random()
        
        # Initial evaluation
        self.population.evaluate_fitness()
        self._record_generation_data()
        
        if show_progress:
            self._print_generation_summary(0)
        
        # Main evolution loop
        generation = 0
        best_fitness_stagnant = 0
        
        while (generation < self.config.max_generations and 
               not self.population.is_converged()):
            
            generation += 1
            
            # Evolve population
            self.population.next_generation()
            self._record_generation_data()
            
            # Track best fitness stagnation
            current_best = self.population.best_individual.fitness_score
            if generation > 1:
                previous_best = self.convergence_data['best_fitness'][-2]
                if current_best <= previous_best:
                    best_fitness_stagnant += 1
                else:
                    best_fitness_stagnant = 0
            
            # Show progress
            if show_progress and (generation % self.config.plot_update_frequency == 0 or 
                                generation >= self.config.max_generations - 1):
                self._print_generation_summary(generation)
                
                if self.config.show_real_time_plots:
                    self._update_real_time_plots()
            
            # Check for early termination conditions
            if self._check_early_termination(generation, best_fitness_stagnant):
                break
        
        self.end_time = time.time()
        
        # Finalize results
        results = self._compile_results()
        
        if save_results:
            self._save_results(results)
        
        # Show final summary
        self._print_final_summary(results)
        
        # Show enhanced visualizations
        self._show_final_visualizations()
        
        return results
    
    def _record_generation_data(self):
        """Record data for the current generation."""
        stats = self.population.get_statistics_summary()
        
        self.convergence_data['generation'].append(stats['generation'])
        self.convergence_data['best_fitness'].append(stats['best_individual']['fitness'])
        self.convergence_data['avg_fitness'].append(stats['fitness']['average'])
        self.convergence_data['diversity'].append(stats['diversity'])
        self.convergence_data['valid_methuselahs'].append(stats['valid_methuselahs'])
        
        # Update total evaluations counter
        self.total_evaluations = self.population.total_evaluations
        
        # Track discovered patterns
        for individual in self.population.individuals:
            pattern_str = individual.get_pattern_string()
            self.patterns_discovered.add(pattern_str)
        
        # Update best methuselahs
        valid_methuselahs = self.population.get_valid_methuselahs()
        for methuselah in valid_methuselahs:
            if methuselah not in self.best_methuselahs:
                self.best_methuselahs.append(methuselah.copy())
    
    def _print_generation_summary(self, generation: int):
        """Print summary for the current generation."""
        stats = self.population.get_statistics_summary()
        
        print(f"Gen {generation:3d}: "
              f"Best={stats['best_individual']['fitness']:6.2f} "
              f"Avg={stats['fitness']['average']:6.2f} "
              f"Div={stats['diversity']:5.3f} "
              f"Methuselahs={stats['valid_methuselahs']:2d} "
              f"Stag={self.population.stagnation_counter:2d}")
    
    def _update_real_time_plots(self):
        """Update real-time plotting during evolution."""
        plt.figure(figsize=(15, 10))
        
        # Fitness evolution
        plt.subplot(2, 3, 1)
        plt.plot(self.convergence_data['generation'], self.convergence_data['best_fitness'], 
                'b-', label='Best Fitness', linewidth=2)
        plt.plot(self.convergence_data['generation'], self.convergence_data['avg_fitness'], 
                'r--', label='Average Fitness')
        plt.xlabel('Generation')
        plt.ylabel('Fitness')
        plt.title('Fitness Evolution')
        plt.legend()
        plt.grid(True)
        
        # Diversity evolution
        plt.subplot(2, 3, 2)
        plt.plot(self.convergence_data['generation'], self.convergence_data['diversity'], 
                'g-', linewidth=2)
        plt.xlabel('Generation')
        plt.ylabel('Population Diversity')
        plt.title('Population Diversity')
        plt.grid(True)
        
        # Valid methuselahs over time
        plt.subplot(2, 3, 3)
        plt.plot(self.convergence_data['generation'], self.convergence_data['valid_methuselahs'], 
                'purple', marker='o', linewidth=2)
        plt.xlabel('Generation')
        plt.ylabel('Valid Methuselahs')
        plt.title('Methuselah Discovery')
        plt.grid(True)
        
        # Current best individual pattern
        if self.population.best_individual:
            plt.subplot(2, 3, 4)
            plt.imshow(self.population.best_individual.pattern, cmap='RdYlBu', interpolation='nearest')
            plt.title(f'Best Pattern (Fitness: {self.population.best_individual.fitness_score:.2f})')
            plt.colorbar()
        
        # Fitness distribution
        plt.subplot(2, 3, 5)
        fitness_scores = [ind.fitness_score for ind in self.population.individuals]
        plt.hist(fitness_scores, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        plt.xlabel('Fitness Score')
        plt.ylabel('Frequency')
        plt.title('Current Fitness Distribution')
        plt.grid(True)
        
        # Performance metrics
        plt.subplot(2, 3, 6)
        metrics = [
            f"Generation: {self.population.generation}",
            f"Total Evaluations: {self.population.total_evaluations}",
            f"Unique Patterns: {len(self.patterns_discovered)}",
            f"Best Longevity: {self.population.best_individual.longevity}",
            f"Best Max Pop: {self.population.best_individual.max_population}",
            f"Stagnation: {self.population.stagnation_counter}"
        ]
        
        for i, metric in enumerate(metrics):
            plt.text(0.05, 0.9 - i * 0.12, metric, transform=plt.gca().transAxes, 
                    fontsize=12, fontweight='bold')
        plt.axis('off')
        plt.title('Performance Metrics')
        
        plt.tight_layout()
        plt.pause(0.1)
        plt.show()
    
    def _check_early_termination(self, generation: int, stagnation_count: int) -> bool:
        """Check if algorithm should terminate early."""
        # Don't terminate too early - need at least 10% of max generations
        min_generations = max(5, self.config.max_generations // 10)
        if generation < min_generations:
            return False
        
        # Check if we found an exceptionally good methuselah (very high threshold)
        if self.population.best_individual.fitness_score > 95:  # Much higher threshold
            print(f"\n🎉 Early termination: Exceptional methuselah found (fitness: {self.population.best_individual.fitness_score:.2f})!")
            return True
        
        # Check for extended stagnation (only after minimum generations)
        if stagnation_count > self.config.stagnation_limit * 1.5:
            print(f"\n⏰ Early termination: Extended stagnation detected after {generation} generations")
            return True
        
        return False
    
    def _compile_results(self) -> Dict[str, Any]:
        """Compile comprehensive results."""
        runtime = self.end_time - self.start_time if self.end_time and self.start_time else 0
        
        # Get final statistics
        final_stats = self.population.get_statistics_summary()
        
        # Find best methuselahs
        all_methuselahs = self.population.get_valid_methuselahs()
        top_methuselahs = sorted(all_methuselahs, key=lambda x: x.fitness_score, reverse=True)[:5]
        
        results = {
            'algorithm_config': {
                'population_size': self.config.population_size,
                'generations_run': self.population.generation,
                'max_generations': self.config.max_generations,
                'selection_method': self.config.selection_method.value,
                'crossover_method': self.config.crossover_method.value,
                'mutation_method': self.config.mutation_method.value,
                'crossover_probability': self.config.crossover_probability,
                'mutation_probability': self.config.mutation_probability
            },
            'performance_metrics': {
                'runtime_seconds': runtime,
                'total_evaluations': self.total_evaluations,
                'evaluations_per_second': self.total_evaluations / runtime if runtime > 0 else 0,
                'unique_patterns_discovered': len(self.patterns_discovered),
                'convergence_generation': self.population.generation if self.population.is_converged() else None
            },
            'final_population': {
                'best_fitness': final_stats['best_individual']['fitness'],
                'average_fitness': final_stats['fitness']['average'],
                'diversity': final_stats['diversity'],
                'valid_methuselahs_count': len(all_methuselahs),
                'stagnation_counter': final_stats['stagnation_counter']
            },
            'best_individual': {
                'fitness_score': self.population.best_individual.fitness_score,
                'longevity': self.population.best_individual.longevity,
                'max_population': self.population.best_individual.max_population,
                'stability_score': self.population.best_individual.stability_score,
                'pattern': self.population.best_individual.pattern.tolist()
            },
            'top_methuselahs': [
                {
                    'fitness': m.fitness_score,
                    'longevity': m.longevity,
                    'max_population': m.max_population,
                    'stability': m.stability_score,
                    'pattern': m.pattern.tolist()
                }
                for m in top_methuselahs
            ],
            'convergence_data': self.convergence_data,
            'timestamp': datetime.now().isoformat()
        }
        
        return results
    
    def _save_results(self, results: Dict[str, Any]):
        """Save results to JSON file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"genetic_algorithm_results_{timestamp}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print(f"📁 Results saved to: {filename}")
        except Exception as e:
            print(f"⚠️  Failed to save results: {e}")
    
    def _print_final_summary(self, results: Dict[str, Any]):
        """Print comprehensive final summary."""
        print("\n" + "=" * 70)
        print("🎯 GENETIC ALGORITHM RESULTS SUMMARY")
        print("=" * 70)
        
        # Algorithm performance
        perf = results['performance_metrics']
        print(f"🕐 Runtime: {perf['runtime_seconds']:.2f} seconds")
        print(f"🔢 Total Evaluations: {perf['total_evaluations']:,}")
        print(f"⚡ Speed: {perf['evaluations_per_second']:.1f} evaluations/second")
        print(f"🔍 Unique Patterns: {perf['unique_patterns_discovered']}")
        
        # Best results
        best = results['best_individual']
        print(f"\n🏆 BEST INDIVIDUAL:")
        print(f"   Fitness Score: {best['fitness_score']:.2f}")
        print(f"   Longevity: {best['longevity']} generations")
        print(f"   Max Population: {best['max_population']} cells")
        print(f"   Stability: {best['stability_score']:.3f}")
        
        # Population results
        final = results['final_population']
        print(f"\n📊 FINAL POPULATION:")
        print(f"   Average Fitness: {final['average_fitness']:.2f}")
        print(f"   Population Diversity: {final['diversity']:.3f}")
        print(f"   Valid Methuselahs: {final['valid_methuselahs_count']}")
        
        # Top discoveries
        top_methuselahs = results['top_methuselahs']
        if top_methuselahs:
            print(f"\n🌟 TOP {len(top_methuselahs)} METHUSELAHS DISCOVERED:")
            for i, m in enumerate(top_methuselahs, 1):
                print(f"   {i}. Fitness: {m['fitness']:.2f}, "
                      f"Longevity: {m['longevity']}, "
                      f"Max Pop: {m['max_population']}")
    
    def _show_final_visualizations(self):
        """Show comprehensive final visualizations."""
        print("\n📈 Generating final visualizations...")
        
        # Create comprehensive plot
        fig, axes = plt.subplots(3, 3, figsize=(18, 15))
        fig.suptitle('Genetic Algorithm Analysis - Final Results', fontsize=16, fontweight='bold')
        
        # 1. Fitness evolution
        ax = axes[0, 0]
        ax.plot(self.convergence_data['generation'], self.convergence_data['best_fitness'], 
               'b-', label='Best', linewidth=2)
        ax.plot(self.convergence_data['generation'], self.convergence_data['avg_fitness'], 
               'r--', label='Average', linewidth=1)
        ax.set_xlabel('Generation')
        ax.set_ylabel('Fitness')
        ax.set_title('Fitness Evolution')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 2. Diversity evolution
        ax = axes[0, 1]
        ax.plot(self.convergence_data['generation'], self.convergence_data['diversity'], 
               'g-', linewidth=2)
        ax.set_xlabel('Generation')
        ax.set_ylabel('Diversity')
        ax.set_title('Population Diversity')
        ax.grid(True, alpha=0.3)
        
        # 3. Methuselah discovery
        ax = axes[0, 2]
        ax.plot(self.convergence_data['generation'], self.convergence_data['valid_methuselahs'], 
               'purple', marker='o', linewidth=2, markersize=4)
        ax.set_xlabel('Generation')
        ax.set_ylabel('Valid Methuselahs')
        ax.set_title('Methuselah Discovery Rate')
        ax.grid(True, alpha=0.3)
        
        # 4. Best individual pattern
        ax = axes[1, 0]
        if self.population.best_individual:
            im = ax.imshow(self.population.best_individual.pattern, cmap='RdYlBu', interpolation='nearest')
            ax.set_title(f'Best Pattern\n(Fitness: {self.population.best_individual.fitness_score:.2f})')
            plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        
        # 5. Final fitness distribution
        ax = axes[1, 1]
        fitness_scores = [ind.fitness_score for ind in self.population.individuals]
        ax.hist(fitness_scores, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        ax.set_xlabel('Fitness Score')
        ax.set_ylabel('Frequency')
        ax.set_title('Final Fitness Distribution')
        ax.grid(True, alpha=0.3)
        
        # 6. Longevity vs Max Population scatter
        ax = axes[1, 2]
        longevities = [ind.longevity for ind in self.population.individuals]
        max_pops = [ind.max_population for ind in self.population.individuals]
        colors = [ind.fitness_score for ind in self.population.individuals]
        scatter = ax.scatter(longevities, max_pops, c=colors, cmap='viridis', alpha=0.7)
        ax.set_xlabel('Longevity (generations)')
        ax.set_ylabel('Max Population')
        ax.set_title('Pattern Characteristics')
        plt.colorbar(scatter, ax=ax, label='Fitness', fraction=0.046, pad=0.04)
        ax.grid(True, alpha=0.3)
        
        # 7. Top methuselahs comparison
        ax = axes[2, 0]
        valid_methuselahs = self.population.get_valid_methuselahs()
        if valid_methuselahs:
            top_5 = sorted(valid_methuselahs, key=lambda x: x.fitness_score, reverse=True)[:5]
            names = [f'M{i+1}' for i in range(len(top_5))]
            fitness_scores = [m.fitness_score for m in top_5]
            bars = ax.bar(names, fitness_scores, color='gold', alpha=0.7, edgecolor='black')
            ax.set_xlabel('Methuselah')
            ax.set_ylabel('Fitness Score')
            ax.set_title('Top 5 Methuselahs')
            ax.grid(True, alpha=0.3)
            
            # Add value labels on bars
            for bar, score in zip(bars, fitness_scores):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{score:.1f}', ha='center', va='bottom')
        
        # 8. Algorithm efficiency
        ax = axes[2, 1]
        generations = self.convergence_data['generation']
        if len(generations) > 1:
            improvement_rate = [
                (self.convergence_data['best_fitness'][i] - self.convergence_data['best_fitness'][0]) 
                / (i + 1) if i > 0 else 0
                for i in range(len(generations))
            ]
            ax.plot(generations, improvement_rate, 'orange', linewidth=2)
            ax.set_xlabel('Generation')
            ax.set_ylabel('Improvement Rate')
            ax.set_title('Algorithm Efficiency')
            ax.grid(True, alpha=0.3)
        
        # 9. Summary statistics
        ax = axes[2, 2]
        ax.axis('off')
        summary_text = f"""
        Algorithm Summary:
        
        • Total Generations: {self.population.generation}
        • Final Best Fitness: {self.population.best_individual.fitness_score:.2f}
        • Valid Methuselahs: {len(self.population.get_valid_methuselahs())}
        • Population Diversity: {self.convergence_data['diversity'][-1]:.3f}
        • Total Evaluations: {self.population.total_evaluations:,}
        • Unique Patterns: {len(self.patterns_discovered)}
        • Runtime: {(self.end_time - self.start_time):.1f}s
        
        Best Individual:
        • Longevity: {self.population.best_individual.longevity} gen
        • Max Population: {self.population.best_individual.max_population} cells
        • Stability: {self.population.best_individual.stability_score:.3f}
        """
        ax.text(0.05, 0.95, summary_text, transform=ax.transAxes, fontsize=10,
               verticalalignment='top', fontfamily='monospace',
               bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))
        
        plt.tight_layout()
        plt.show()
        
        # Show best methuselah patterns individually
        if self.config.save_best_patterns:
            self._show_best_patterns()
    
    def _show_best_patterns(self):
        """Display the best discovered patterns."""
        valid_methuselahs = self.population.get_valid_methuselahs()
        if not valid_methuselahs:
            return
        
        top_patterns = sorted(valid_methuselahs, key=lambda x: x.fitness_score, reverse=True)[:6]
        
        if len(top_patterns) > 1:
            fig, axes = plt.subplots(2, 3, figsize=(15, 10))
            fig.suptitle('Top Discovered Methuselah Patterns', fontsize=16, fontweight='bold')
            axes = axes.flatten()
            
            for i, pattern_individual in enumerate(top_patterns):
                if i < 6:
                    ax = axes[i]
                    im = ax.imshow(pattern_individual.pattern, cmap='RdYlBu', interpolation='nearest')
                    ax.set_title(f'Methuselah {i+1}\n'
                               f'Fitness: {pattern_individual.fitness_score:.2f}\n'
                               f'Longevity: {pattern_individual.longevity}\n'
                               f'Max Pop: {pattern_individual.max_population}')
                    ax.set_xticks([])
                    ax.set_yticks([])
                    
                    # Add grid
                    for x in range(pattern_individual.pattern.shape[1] + 1):
                        ax.axvline(x - 0.5, color='gray', linewidth=0.5)
                    for y in range(pattern_individual.pattern.shape[0] + 1):
                        ax.axhline(y - 0.5, color='gray', linewidth=0.5)
            
            plt.tight_layout()
            plt.show()


def main():
    """Enhanced main function with multiple configuration options."""
    print("🧬 Enhanced Genetic Algorithm for Methuselah Discovery")
    print("=" * 60)
    print("Choose configuration:")
    print("1. Fast run (30 individuals, 50 generations)")
    print("2. Default run (50 individuals, 100 generations)")
    print("3. Thorough run (100 individuals, 200 generations)")
    print("4. Custom configuration")
    
    try:
        choice = input("\nEnter choice (1-4) [default: 2]: ").strip()
        if not choice:
            choice = "2"
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        return
    
    # Select configuration
    if choice == "1":
        config = FAST_CONFIG
        print("🚀 Using FAST configuration")
    elif choice == "3":
        config = THOROUGH_CONFIG
        print("🔬 Using THOROUGH configuration")
    elif choice == "4":
        print("\n🛠️  Custom configuration:")
        try:
            pop_size = int(input("Population size [50]: ") or "50")
            max_gen = int(input("Max generations [100]: ") or "100")
            config = GeneticConfig(population_size=pop_size, max_generations=max_gen)
            print(f"📋 Using custom configuration: {pop_size} individuals, {max_gen} generations")
        except ValueError:
            print("❌ Invalid input, using default configuration")
            config = DEFAULT_CONFIG
    else:
        config = DEFAULT_CONFIG
        print("📊 Using DEFAULT configuration")
    
    # Create and run algorithm
    algorithm = GeneticAlgorithmEngine(config)
    results = algorithm.run(
        use_seed_patterns=True,
        show_progress=True,
        save_results=True
    )
    
    return results


if __name__ == '__main__':
    main()
