"""
Enhanced Simulation Demo - Showcasing improved mechanics.
Demonstrates wind patterns, seasonal variations, renewable energy adoption, and advanced statistics.
"""

import matplotlib.pyplot as plt
import numpy as np
from world_manager import World
from config import SimulationConfig
from statistics_enhanced import StatisticsAnalyzer


def demo_enhanced_features():
    """Demonstrate the enhanced simulation features."""
    print("🌍 Enhanced Global Warming Simulation Demo")
    print("=" * 50)
    
    # Create configuration with enhanced features enabled
    config = SimulationConfig(
        board_size=25,  # Smaller for faster demo
        enable_wind_system=True,
        enable_seasons=True,
        enable_renewables=True,
        wind_strength=1.5,
        seasonal_temp_variation=8.0,
        renewable_spread_rate=0.05,
        forest_carbon_absorption=0.1
    )
    
    print(f"🔧 Configuration:")
    print(f"   Board Size: {config.board_size}x{config.board_size}")
    print(f"   Wind System: {'Enabled' if config.enable_wind_system else 'Disabled'}")
    print(f"   Seasonal Variations: {'Enabled' if config.enable_seasons else 'Disabled'}")
    print(f"   Renewable Energy: {'Enabled' if config.enable_renewables else 'Disabled'}")
    print(f"   Wind Strength: {config.wind_strength}")
    print(f"   Seasonal Temperature Variation: ±{config.seasonal_temp_variation}°C")
    print()
    
    # Create world with enhanced features
    world = World(config)
    
    # Track interesting metrics over time
    days = []
    avg_temps = []
    renewable_percentages = []
    wind_strengths = []
    seasonal_modifiers = []
    pollution_levels = []
    
    print("🚀 Running enhanced simulation...")
    
    # Run simulation for 120 days (about 4 seasons)
    for day in range(120):
        world.next_generation()
        stats = world.get_current_statistics()
        
        days.append(day + 1)
        avg_temps.append(stats['avg_temperature'])
        renewable_percentages.append(stats['renewable_percentage'])
        wind_strengths.append(stats['wind_strength'])
        seasonal_modifiers.append(stats['seasonal_temp_modifier'])
        pollution_levels.append(stats['avg_pollution'])
        
        # Print periodic updates
        if (day + 1) % 20 == 0:
            print(f"   Day {day + 1:3d}: "
                  f"Temp={stats['avg_temperature']:.1f}°C, "
                  f"Renewables={stats['renewable_percentage']:.1f}%, "
                  f"Wind={stats['wind_strength']:.2f}, "
                  f"Season Δ={stats['seasonal_temp_modifier']:.1f}°C")
    
    print("\n📊 Creating enhanced visualizations...")
    
    # Create comprehensive plots
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    
    # Temperature with seasonal overlay
    ax1.plot(days, avg_temps, 'r-', linewidth=2, label='Average Temperature')
    ax1_twin = ax1.twinx()
    ax1_twin.plot(days, seasonal_modifiers, 'b--', alpha=0.7, label='Seasonal Modifier')
    ax1.set_xlabel('Days')
    ax1.set_ylabel('Temperature (°C)', color='r')
    ax1_twin.set_ylabel('Seasonal Modifier (°C)', color='b')
    ax1.set_title('Temperature Evolution with Seasonal Variations')
    ax1.grid(True, alpha=0.3)
    
    # Renewable energy adoption
    ax2.plot(days, renewable_percentages, 'g-', linewidth=2, marker='o', markersize=2)
    ax2.set_xlabel('Days')
    ax2.set_ylabel('Renewable Energy Coverage (%)')
    ax2.set_title('Renewable Energy Adoption Over Time')
    ax2.grid(True, alpha=0.3)
    
    # Wind patterns
    ax3.plot(days, wind_strengths, 'c-', linewidth=2)
    ax3.set_xlabel('Days')
    ax3.set_ylabel('Wind Strength')
    ax3.set_title('Wind Pattern Variations')
    ax3.grid(True, alpha=0.3)
    
    # Pollution vs renewables
    ax4.scatter(renewable_percentages, pollution_levels, c=days, cmap='viridis', alpha=0.7)
    ax4.set_xlabel('Renewable Energy Coverage (%)')
    ax4.set_ylabel('Average Pollution Level')
    ax4.set_title('Pollution vs Renewable Energy (Color = Day)')
    cbar = plt.colorbar(ax4.collections[0], ax=ax4)
    cbar.set_label('Simulation Day')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    # Final statistics
    final_stats = world.get_current_statistics()
    print("\n📈 Final Enhanced Statistics:")
    print("=" * 50)
    print(f"Total Simulation Days: {final_stats['day']}")
    print(f"Final Average Temperature: {final_stats['avg_temperature']:.1f}°C")
    print(f"Temperature Range: {final_stats['min_temperature']:.1f}°C to {final_stats['max_temperature']:.1f}°C")
    print(f"Ice Coverage: {final_stats['ice_percentage']:.1f}%")
    print(f"Renewable Energy Coverage: {final_stats['renewable_percentage']:.1f}%")
    print(f"Clean Energy Ratio: {final_stats['clean_energy_ratio']:.1%}")
    print(f"Current Wind Direction: {final_stats['wind_direction_degrees']:.0f}°")
    print(f"Current Wind Strength: {final_stats['wind_strength']:.2f}")
    print(f"Seasonal Temperature Modifier: {final_stats['seasonal_temp_modifier']:.1f}°C")
    
    # Breakdown by terrain type
    print("\n🌍 Terrain Distribution:")
    terrain_types = ['sea', 'ice', 'forest', 'city', 'land', 'renewable_city', 'solar_farm', 'wind_farm']
    for terrain in terrain_types:
        count = final_stats.get(f'{terrain}_count', 0)
        percentage = final_stats.get(f'{terrain}_percentage', 0)
        if count > 0:
            print(f"   {terrain.replace('_', ' ').title()}: {count} cells ({percentage:.1f}%)")
    
    return world, final_stats


def demo_comparison():
    """Compare basic vs enhanced simulation."""
    print("\n🔄 Comparison: Basic vs Enhanced Simulation")
    print("=" * 50)
    
    # Basic configuration (legacy behavior)
    basic_config = SimulationConfig(
        board_size=20,
        enable_wind_system=False,
        enable_seasons=False,
        enable_renewables=False
    )
    
    # Enhanced configuration
    enhanced_config = SimulationConfig(
        board_size=20,
        enable_wind_system=True,
        enable_seasons=True,
        enable_renewables=True,
        renewable_spread_rate=0.08
    )
    
    # Run both simulations
    print("Running basic simulation...")
    basic_world = World(basic_config)
    basic_temps = []
    
    print("Running enhanced simulation...")
    enhanced_world = World(enhanced_config)
    enhanced_temps = []
    enhanced_renewables = []
    
    for day in range(60):
        basic_world.next_generation()
        enhanced_world.next_generation()
        
        basic_stats = basic_world.get_current_statistics()
        enhanced_stats = enhanced_world.get_current_statistics()
        
        basic_temps.append(basic_stats['avg_temperature'])
        enhanced_temps.append(enhanced_stats['avg_temperature'])
        enhanced_renewables.append(enhanced_stats['renewable_percentage'])
    
    # Plot comparison
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    days = range(1, 61)
    
    # Temperature comparison
    ax1.plot(days, basic_temps, 'r-', linewidth=2, label='Basic Simulation')
    ax1.plot(days, enhanced_temps, 'g-', linewidth=2, label='Enhanced Simulation')
    ax1.set_xlabel('Days')
    ax1.set_ylabel('Average Temperature (°C)')
    ax1.set_title('Temperature Evolution: Basic vs Enhanced')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Enhanced features
    ax2.plot(days, enhanced_renewables, 'b-', linewidth=2, label='Renewable Energy %')
    ax2.set_xlabel('Days')
    ax2.set_ylabel('Renewable Energy Coverage (%)')
    ax2.set_title('Renewable Energy Adoption (Enhanced Only)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    # Comparison summary
    basic_final = basic_world.get_current_statistics()
    enhanced_final = enhanced_world.get_current_statistics()
    
    print("\n📊 Comparison Results:")
    print(f"Final Temperature - Basic: {basic_final['avg_temperature']:.1f}°C")
    print(f"Final Temperature - Enhanced: {enhanced_final['avg_temperature']:.1f}°C")
    print(f"Renewable Energy Coverage: {enhanced_final['renewable_percentage']:.1f}%")
    print(f"Temperature Difference: {enhanced_final['avg_temperature'] - basic_final['avg_temperature']:.1f}°C")


if __name__ == "__main__":
    # Run the demonstrations
    world, stats = demo_enhanced_features()
    demo_comparison()
    
    print("\n✅ Enhanced simulation mechanics successfully demonstrated!")
    print("🌟 New features include:")
    print("   • Wind-driven pollution spread")
    print("   • Seasonal temperature variations")
    print("   • Renewable energy adoption")
    print("   • Forest carbon absorption")
    print("   • Enhanced statistical tracking")
    print("\nYou can now run the enhanced simulation with: python world.py")
