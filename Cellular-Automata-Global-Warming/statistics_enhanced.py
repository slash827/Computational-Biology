"""
Enhanced statistics module for the Global Warming Cellular Automata Simulation.
Provides comprehensive data analysis and visualization capabilities.
"""

import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict, Any, Optional
from world_manager import World
from config import DEFAULT_CONFIG


class StatisticsAnalyzer:
    """
    Comprehensive statistics analyzer for the global warming simulation.
    
    Provides methods for data collection, analysis, and visualization
    of simulation results over time.
    """
    
    def __init__(self, world: Optional[World] = None):
        """
        Initialize the statistics analyzer.
        
        Args:
            world: Optional World instance. Creates new one if None.
        """
        self.world = world or World(DEFAULT_CONFIG)
        self.simulation_data: List[Dict[str, Any]] = []
    
    def run_simulation(self, days: int = 61) -> None:
        """
        Run a complete simulation and collect statistics.
        
        Args:
            days: Number of days to simulate
        """
        self.simulation_data.clear()
        self.world.reset()
        
        # Collect initial data
        self.simulation_data.append(self.world.get_current_statistics())
        
        # Run simulation
        for day in range(1, days):
            self.world.next_generation()
            self.simulation_data.append(self.world.get_current_statistics())
            
            # Early termination if all ice melted
            if self.world.is_ice_extinct():
                print(f"All ice melted by day {day}")
                break
    
    def get_time_series(self, metric: str) -> List[float]:
        """
        Extract a time series for a specific metric.
        
        Args:
            metric: Name of the metric to extract
            
        Returns:
            List of values for the specified metric over time
        """
        return [data.get(metric, 0) for data in self.simulation_data]
    
    def plot_temperature_evolution(self, save_path: Optional[str] = None) -> None:
        """
        Plot average temperature evolution over time.
        
        Args:
            save_path: Optional path to save the plot
        """
        if not self.simulation_data:
            raise ValueError("No simulation data available. Run simulation first.")
        
        days = range(len(self.simulation_data))
        avg_temps = self.get_time_series('avg_temperature')
        max_temps = self.get_time_series('max_temperature')
        min_temps = self.get_time_series('min_temperature')
        
        plt.figure(figsize=(12, 8))
        plt.plot(days, avg_temps, 'b-', label='Average Temperature', linewidth=2)
        plt.plot(days, max_temps, 'r--', label='Maximum Temperature', alpha=0.7)
        plt.plot(days, min_temps, 'c--', label='Minimum Temperature', alpha=0.7)
        
        plt.xlabel("Days", fontsize=12)
        plt.ylabel("Temperature (°C)", fontsize=12)
        plt.title("Temperature Evolution Over Time", fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_ice_coverage(self, save_path: Optional[str] = None) -> None:
        """
        Plot ice coverage percentage over time.
        
        Args:
            save_path: Optional path to save the plot
        """
        if not self.simulation_data:
            raise ValueError("No simulation data available. Run simulation first.")
        
        days = range(len(self.simulation_data))
        ice_percentages = self.get_time_series('ice_percentage')
        ice_counts = self.get_time_series('ice_count')
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        # Ice percentage
        ax1.plot(days, ice_percentages, 'b-', linewidth=2, marker='o', markersize=4)
        ax1.set_ylabel("Ice Coverage (%)", fontsize=12)
        ax1.set_title("Ice Coverage Over Time", fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # Ice count
        ax2.plot(days, ice_counts, 'c-', linewidth=2, marker='s', markersize=4)
        ax2.set_xlabel("Days", fontsize=12)
        ax2.set_ylabel("Ice Cell Count", fontsize=12)
        ax2.set_title("Absolute Ice Count Over Time", fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_pollution_analysis(self, save_path: Optional[str] = None) -> None:
        """
        Plot pollution levels and their correlation with temperature.
        
        Args:
            save_path: Optional path to save the plot
        """
        if not self.simulation_data:
            raise ValueError("No simulation data available. Run simulation first.")
        
        days = range(len(self.simulation_data))
        avg_pollution = self.get_time_series('avg_pollution')
        total_pollution = self.get_time_series('total_pollution')
        avg_temps = self.get_time_series('avg_temperature')
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        
        # Average pollution over time
        ax1.plot(days, avg_pollution, 'r-', linewidth=2, marker='o', markersize=4)
        ax1.set_ylabel("Average Pollution", fontsize=12)
        ax1.set_title("Average Pollution Over Time", fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # Total pollution over time
        ax2.plot(days, total_pollution, 'orange', linewidth=2, marker='s', markersize=4)
        ax2.set_ylabel("Total Pollution", fontsize=12)
        ax2.set_title("Total Pollution Over Time", fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # Pollution vs Temperature correlation
        ax3.scatter(avg_pollution, avg_temps, c=days, cmap='viridis', alpha=0.7)
        ax3.set_xlabel("Average Pollution", fontsize=12)
        ax3.set_ylabel("Average Temperature (°C)", fontsize=12)
        ax3.set_title("Pollution vs Temperature Correlation", fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        
        # Temperature and pollution dual axis
        ax4_twin = ax4.twinx()
        line1 = ax4.plot(days, avg_temps, 'b-', linewidth=2, label='Temperature')
        line2 = ax4_twin.plot(days, avg_pollution, 'r-', linewidth=2, label='Pollution')
        
        ax4.set_xlabel("Days", fontsize=12)
        ax4.set_ylabel("Temperature (°C)", fontsize=12, color='b')
        ax4_twin.set_ylabel("Pollution Level", fontsize=12, color='r')
        ax4.set_title("Temperature and Pollution Trends", fontsize=12, fontweight='bold')
        
        # Combined legend
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax4.legend(lines, labels, loc='upper left')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def generate_comprehensive_report(self, save_dir: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a comprehensive analysis report.
        
        Args:
            save_dir: Optional directory to save plots
            
        Returns:
            Dictionary containing summary statistics and analysis
        """
        if not self.simulation_data:
            raise ValueError("No simulation data available. Run simulation first.")
        
        # Calculate key metrics
        initial_stats = self.simulation_data[0]
        final_stats = self.simulation_data[-1]
        
        # Find critical points
        ice_percentages = self.get_time_series('ice_percentage')
        avg_temps = self.get_time_series('avg_temperature')
        
        ice_extinction_day = None
        for i, ice_pct in enumerate(ice_percentages):
            if ice_pct == 0:
                ice_extinction_day = i
                break
        
        max_temp_day = np.argmax(avg_temps)
        
        report = {
            'simulation_days': len(self.simulation_data),
            'initial_ice_percentage': initial_stats['ice_percentage'],
            'final_ice_percentage': final_stats['ice_percentage'],
            'ice_extinction_day': ice_extinction_day,
            'initial_avg_temperature': initial_stats['avg_temperature'],
            'final_avg_temperature': final_stats['avg_temperature'],
            'max_temperature_reached': max(avg_temps),
            'max_temperature_day': max_temp_day,
            'temperature_increase': final_stats['avg_temperature'] - initial_stats['avg_temperature'],
            'total_pollution_peak': max(self.get_time_series('total_pollution')),
            'avg_pollution_peak': max(self.get_time_series('avg_pollution'))
        }
        
        # Generate and save plots if directory provided
        if save_dir:
            import os
            os.makedirs(save_dir, exist_ok=True)
            
            self.plot_temperature_evolution(f"{save_dir}/temperature_evolution.png")
            self.plot_ice_coverage(f"{save_dir}/ice_coverage.png")
            self.plot_pollution_analysis(f"{save_dir}/pollution_analysis.png")
        
        return report
    
    def print_summary(self) -> None:
        """Print a summary of the simulation results."""
        if not self.simulation_data:
            print("No simulation data available. Run simulation first.")
            return
        
        report = self.generate_comprehensive_report()
        
        print("="*60)
        print("GLOBAL WARMING SIMULATION SUMMARY")
        print("="*60)
        print(f"Simulation Duration: {report['simulation_days']} days")
        print()
        print("ICE ANALYSIS:")
        print(f"  Initial Ice Coverage: {report['initial_ice_percentage']:.1f}%")
        print(f"  Final Ice Coverage: {report['final_ice_percentage']:.1f}%")
        if report['ice_extinction_day']:
            print(f"  Ice Extinction Day: {report['ice_extinction_day']}")
        print()
        print("TEMPERATURE ANALYSIS:")
        print(f"  Initial Avg Temperature: {report['initial_avg_temperature']:.1f}°C")
        print(f"  Final Avg Temperature: {report['final_avg_temperature']:.1f}°C")
        print(f"  Temperature Increase: {report['temperature_increase']:.1f}°C")
        print(f"  Maximum Temperature: {report['max_temperature_reached']:.1f}°C")
        print(f"  Max Temperature Day: {report['max_temperature_day']}")
        print()
        print("POLLUTION ANALYSIS:")
        print(f"  Peak Total Pollution: {report['total_pollution_peak']}")
        print(f"  Peak Average Pollution: {report['avg_pollution_peak']:.2f}")
        print("="*60)


# Legacy functions for backward compatibility
def average_pollution():
    """Legacy function for backward compatibility."""
    from game import Game
    game = Game()
    stats = game.world.get_current_statistics()
    return stats['avg_pollution']


def average_temperature():
    """Legacy function for backward compatibility."""
    from game import Game
    game = Game()
    stats = game.world.get_current_statistics()
    return stats['avg_temperature']


def amount_of_ice():
    """Legacy function for backward compatibility."""
    from game import Game
    game = Game()
    stats = game.world.get_current_statistics()
    return stats['ice_count']


def plot_ice_each_day():
    """Legacy function - enhanced version."""
    analyzer = StatisticsAnalyzer()
    analyzer.run_simulation(61)
    analyzer.plot_ice_coverage()


if __name__ == "__main__":
    # Example usage
    print("Running enhanced statistics analysis...")
    
    analyzer = StatisticsAnalyzer()
    analyzer.run_simulation(61)
    
    # Generate comprehensive analysis
    analyzer.print_summary()
    
    # Create visualizations
    analyzer.plot_temperature_evolution()
    analyzer.plot_ice_coverage()
    analyzer.plot_pollution_analysis()
