"""
Enhanced world.py - Main entry point for the Global Warming Cellular Automata Simulation.
This version uses the new modular architecture with improved GUI and separation of concerns.
"""

from gui import SimulationGUI
from config import DEFAULT_CONFIG, INFINITE_CONFIG


def main():
    """
    Main function to start the Global Warming simulation.
    
    Creates and runs the enhanced GUI with the default configuration.
    """
    print("Starting Global Warming Cellular Automata Simulation...")
    print("Enhanced version with improved architecture and GUI")
    print("Note: Auto-termination is more lenient to allow longer simulations")
    
    # Use default config with improved termination logic
    # Uncomment the next line for infinite simulation (no auto-termination):
    # config = INFINITE_CONFIG
    config = DEFAULT_CONFIG
    
    # Create and run the simulation GUI
    gui = SimulationGUI(config)
    gui.run()


if __name__ == '__main__':
    main()
