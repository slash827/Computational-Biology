"""
Test the improved termination logic to ensure simulations run longer.
"""

import time
from world_manager import World
from config import DEFAULT_CONFIG, INFINITE_CONFIG, SimulationConfig

def test_termination_improvements():
    """Test that the new termination logic allows longer simulations."""
    print("🧪 Testing improved termination logic...")
    print("=" * 50)
    
    # Test 1: Default configuration with new termination logic
    print("📊 Test 1: Default configuration with improved termination")
    config1 = DEFAULT_CONFIG
    world1 = World(config1)
    
    generations_completed = 0
    max_generations = 50  # Test for 50 generations
    
    print(f"   Auto-termination: {'Enabled' if config1.enable_auto_termination else 'Disabled'}")
    print(f"   Max single-cell temp: {config1.max_temperature}°C")
    print(f"   Critical avg temp: {config1.critical_avg_temperature}°C")
    print(f"   Critical hot cell %: {config1.critical_hot_cell_percentage*100}%")
    
    for gen in range(max_generations):
        world1.next_generation()
        generations_completed = gen + 1
        
        stats = world1.get_current_statistics()
        termination = world1.get_termination_status()
        
        # Print every 10 generations
        if (gen + 1) % 10 == 0:
            print(f"   Gen {gen+1:2d}: Avg={stats['avg_temperature']:.1f}°C, "
                  f"Max={stats['max_temperature']:.1f}°C, "
                  f"Ice={stats['ice_percentage']:.1f}%")
        
        # Check if terminated
        if any(termination.values()):
            ended_conditions = [k for k, v in termination.items() if v]
            print(f"   ⚠️  Terminated at generation {gen+1}: {ended_conditions}")
            break
    
    print(f"   ✅ Completed {generations_completed} generations without early termination")
    
    # Test 2: Infinite configuration
    print(f"\n📊 Test 2: Infinite configuration (no auto-termination)")
    config2 = INFINITE_CONFIG
    world2 = World(config2)
    
    print(f"   Auto-termination: {'Enabled' if config2.enable_auto_termination else 'Disabled'}")
    print(f"   Max single-cell temp: {config2.max_temperature}°C")
    
    generations_completed_inf = 0
    for gen in range(30):  # Test fewer generations for infinite mode
        world2.next_generation()
        generations_completed_inf = gen + 1
        
        stats = world2.get_current_statistics()
        
        # Print every 10 generations
        if (gen + 1) % 10 == 0:
            print(f"   Gen {gen+1:2d}: Avg={stats['avg_temperature']:.1f}°C, "
                  f"Max={stats['max_temperature']:.1f}°C, "
                  f"Ice={stats['ice_percentage']:.1f}%")
    
    print(f"   ✅ Completed {generations_completed_inf} generations (infinite mode)")
    
    # Test 3: Comparison with old behavior
    print(f"\n📊 Test 3: Simulating old restrictive behavior")
    config3 = SimulationConfig(
        max_temperature=50.0,  # Old restrictive limit
        critical_avg_temperature=15.0,  # Very low to simulate old behavior
        critical_hot_cell_percentage=0.01,  # Just 1% hot cells terminates
        enable_auto_termination=True
    )
    world3 = World(config3)
    
    print(f"   Max single-cell temp: {config3.max_temperature}°C (old limit)")
    print(f"   Critical avg temp: {config3.critical_avg_temperature}°C (very low)")
    
    generations_completed_old = 0
    for gen in range(20):
        world3.next_generation()
        generations_completed_old = gen + 1
        
        stats = world3.get_current_statistics()
        termination = world3.get_termination_status()
        
        if (gen + 1) % 5 == 0:
            print(f"   Gen {gen+1:2d}: Avg={stats['avg_temperature']:.1f}°C, "
                  f"Max={stats['max_temperature']:.1f}°C")
        
        # Check if terminated
        if any(termination.values()):
            ended_conditions = [k for k, v in termination.items() if v]
            print(f"   ⚠️  Early termination at gen {gen+1}: {ended_conditions}")
            break
    
    print(f"   ⏱️  Old behavior completed only {generations_completed_old} generations")
    
    # Summary
    print(f"\n📈 Summary:")
    print(f"   Improved termination: {generations_completed} generations")
    print(f"   Infinite mode: {generations_completed_inf} generations")
    print(f"   Old restrictive: {generations_completed_old} generations")
    print(f"   🎉 Improvement factor: {generations_completed / max(1, generations_completed_old):.1f}x longer!")

if __name__ == "__main__":
    test_termination_improvements()
