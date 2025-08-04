"""
Command-line interface for testing the Global Warming simulation.
This is useful for debugging and running headless simulations.
"""

import argparse
from world_manager import World
from config import DEFAULT_CONFIG
from statistics_enhanced import StatisticsAnalyzer


def run_cli_simulation(days: int = 30, verbose: bool = True):
    """
    Run a command-line simulation.
    
    Args:
        days: Number of days to simulate
        verbose: Whether to print detailed output
    """
    print(f"Running Global Warming simulation for {days} days...")
    
    world = World(DEFAULT_CONFIG)
    
    if verbose:
        print(f"Initial state:")
        print(world)
        print()
    
    for day in range(days):
        world.next_generation()
        
        if verbose and (day + 1) % 5 == 0:
            print(f"Day {day + 1}:")
            print(world)
            print()
        
        # Check for early termination
        if world.is_ice_extinct():
            print(f"All ice melted by day {day + 1}!")
            break
    
    print(f"Final state after {world.age} days:")
    print(world)
    
    return world


def run_analysis(days: int = 61):
    """Run a complete statistical analysis."""
    print(f"Running complete statistical analysis for {days} days...")
    
    analyzer = StatisticsAnalyzer()
    analyzer.run_simulation(days)
    analyzer.print_summary()
    
    return analyzer


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(description='Global Warming Cellular Automata Simulation')
    parser.add_argument('--days', type=int, default=30, help='Number of days to simulate')
    parser.add_argument('--mode', choices=['simple', 'analysis'], default='simple',
                       help='Simulation mode')
    parser.add_argument('--quiet', action='store_true', help='Reduce output verbosity')
    
    args = parser.parse_args()
    
    if args.mode == 'simple':
        run_cli_simulation(args.days, not args.quiet)
    elif args.mode == 'analysis':
        run_analysis(args.days)


if __name__ == "__main__":
    main()
