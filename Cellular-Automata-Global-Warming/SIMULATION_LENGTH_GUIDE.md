# Simulation Length Configuration Guide

The Global Warming simulation now has improved termination logic that allows for much longer and more realistic simulations.

## Default Behavior (Improved)

The simulation now uses **realistic termination conditions** instead of ending when a single cell gets hot:

- **Average global temperature** must reach 45°C (was ending at much lower temperatures)
- **50% of cells** must be above 60°C (not just one hot cell)
- **Maximum single cell** temperature is 80°C (increased from 50°C)
- **Ice extinction alone** no longer ends the simulation
- **Age limit** increased to 1000 generations (was 100)

## Running Infinite Simulations

To run the simulation indefinitely without auto-termination:

1. **Edit `world.py`**:
   ```python
   # Change this line:
   config = DEFAULT_CONFIG
   
   # To this:
   config = INFINITE_CONFIG
   ```

2. **Or modify the configuration directly**:
   ```python
   from config import SimulationConfig
   config = SimulationConfig(enable_auto_termination=False)
   ```

## Custom Termination Settings

You can create your own configuration:

```python
from config import SimulationConfig

# Very lenient termination
lenient_config = SimulationConfig(
    max_temperature=100.0,              # Very high single-cell limit
    critical_avg_temperature=60.0,      # High average temperature limit  
    critical_hot_cell_percentage=0.8,   # 80% of cells must be hot
    critical_hot_temperature=70.0,      # Higher threshold for "hot" cells
    enable_auto_termination=True,       # Keep safety termination
    age_limit=2000                     # Run for 2000 generations max
)

# Completely infinite simulation
infinite_config = SimulationConfig(
    enable_auto_termination=False,      # Disable all auto-termination
    max_temperature=1000.0,             # Effectively infinite
    age_limit=10000                    # Very high age limit
)
```

## Termination Conditions Explained

The simulation ends when **any** of these conditions are met:

1. **Critical Temperature**: Either:
   - Global average temperature ≥ 45°C, OR
   - 50% of cells ≥ 60°C, OR  
   - Any single cell ≥ 80°C

2. **World Uninhabitable**: 
   - Average temperature ≥ 30°C AND
   - Ice coverage ≤ 5% AND
   - Average pollution ≥ 8

3. **Age Limit**: 
   - Simulation reaches 1000 generations

## Tips for Longer Simulations

- **Use renewable energy**: Enable renewables to slow temperature rise
- **Monitor wind patterns**: Wind spreads pollution, affecting heating
- **Watch seasonal cycles**: Seasons moderate temperature swings
- **Check ice coverage**: Ice loss accelerates warming

## Quick Start Commands

```bash
# Default improved termination
python world.py

# Infinite simulation (edit world.py first)
python world.py

# Test termination logic
python test_termination.py

# Run enhanced demo
python demo_enhanced.py
```

The simulation should now provide a much more enjoyable and realistic experience!
