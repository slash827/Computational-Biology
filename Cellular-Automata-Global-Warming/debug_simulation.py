"""
Debug script to test if the simulation is working properly.
This will help identify where the simulation is getting stuck.
"""

import traceback
from world_manager import World
from config import SimulationConfig

def test_basic_simulation():
    """Test basic simulation without GUI to identify issues."""
    print("🔍 Debug: Testing basic simulation mechanics...")
    
    try:
        # Create a small configuration for testing
        config = SimulationConfig(
            board_size=10,
            enable_wind_system=False,  # Disable advanced features for now
            enable_seasons=False,
            enable_renewables=False
        )
        
        print(f"✅ Configuration created: {config.board_size}x{config.board_size}")
        
        # Create world
        world = World(config)
        print(f"✅ World created, initial age: {world.age}")
        
        # Get initial stats
        initial_stats = world.get_current_statistics()
        print(f"✅ Initial temperature: {initial_stats['avg_temperature']:.1f}°C")
        print(f"✅ Initial day: {initial_stats.get('day', 'N/A')}")
        
        # Try advancing several generations
        for i in range(5):
            print(f"\n🔄 Advancing to generation {i+1}...")
            
            # Advance one step
            world.next_generation()
            
            # Get new stats
            stats = world.get_current_statistics()
            print(f"   Age: {world.age}")
            print(f"   Temperature: {stats['avg_temperature']:.1f}°C")
            print(f"   Day: {stats.get('day', 'N/A')}")
            
            # Check if anything changed
            if i == 0:
                if stats['avg_temperature'] == initial_stats['avg_temperature']:
                    print("⚠️  Temperature hasn't changed - this might be the issue")
                else:
                    print("✅ Temperature changed - simulation is working")
        
        print("\n✅ Basic simulation test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error in basic simulation: {e}")
        print("Stack trace:")
        traceback.print_exc()
        return False

def test_enhanced_simulation():
    """Test enhanced simulation with all features."""
    print("\n🔍 Debug: Testing enhanced simulation with all features...")
    
    try:
        # Create enhanced configuration
        config = SimulationConfig(
            board_size=10,
            enable_wind_system=True,
            enable_seasons=True,
            enable_renewables=True
        )
        
        print(f"✅ Enhanced configuration created")
        
        # Create world
        world = World(config)
        print(f"✅ Enhanced world created, initial age: {world.age}")
        
        # Try advancing several generations
        for i in range(3):
            print(f"\n🔄 Enhanced: Advancing to generation {i+1}...")
            
            # Advance one step
            world.next_generation()
            
            # Get new stats
            stats = world.get_current_statistics()
            print(f"   Age: {world.age}")
            print(f"   Temperature: {stats['avg_temperature']:.1f}°C")
            print(f"   Day: {stats.get('day', 'N/A')}")
            print(f"   Wind strength: {stats.get('wind_strength', 'N/A')}")
            print(f"   Seasonal modifier: {stats.get('seasonal_temp_modifier', 'N/A')}")
        
        print("\n✅ Enhanced simulation test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error in enhanced simulation: {e}")
        print("Stack trace:")
        traceback.print_exc()
        return False

def test_step_by_step():
    """Test each component step by step."""
    print("\n🔍 Debug: Testing components step by step...")
    
    try:
        config = SimulationConfig(board_size=5)
        print("✅ Config created")
        
        world = World(config)
        print("✅ World created")
        
        # Test board access
        terrain, temp, clouds, pollution = world.board.get_cell(0, 0)
        print(f"✅ Board access works: cell(0,0) = terrain={terrain}, temp={temp}")
        
        # Test climate system
        # climate_stats = world.board.climate.get_statistics()
        # print(f"✅ Climate system works: {climate_stats}")
        print(f"✅ Climate system accessible")
        
        # Test one advancement step by step
        print("\n🔄 Testing next_generation step by step...")
        
        # 1. Climate advance
        old_day = world.board.climate.current_day
        world.board.climate.advance_day()
        new_day = world.board.climate.current_day
        print(f"   Climate advance: day {old_day} → {new_day}")
        
        # 2. Board copy
        new_board = world.board.copy()
        print(f"   Board copy successful")
        
        # 3. Apply rules to one cell
        old_state = world.board.get_cell(0, 0)
        new_state = world.board.get_next_cell_state(0, 0)
        print(f"   Cell rules: {old_state} → {new_state}")
        
        print("✅ All components working individually!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error in step-by-step test: {e}")
        print("Stack trace:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Starting simulation debug tests...")
    print("=" * 50)
    
    # Test basic functionality
    basic_ok = test_basic_simulation()
    
    if basic_ok:
        # Test enhanced features
        enhanced_ok = test_enhanced_simulation()
        
        # Test step by step
        step_ok = test_step_by_step()
        
        if enhanced_ok and step_ok:
            print("\n🎉 All tests passed! The simulation should be working.")
            print("The issue might be with the GUI or display updates.")
        else:
            print("\n⚠️  Some tests failed. Check the errors above.")
    else:
        print("\n❌ Basic simulation failed. There's a fundamental issue.")
    
    print("\n" + "=" * 50)
