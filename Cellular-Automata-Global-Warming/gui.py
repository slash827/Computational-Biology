"""
Enhanced GUI module for the Cellular Automata Global Warming Simulation.
Provides a clean separation between GUI logic and simulation logic.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from world_manager import World
from config import SimulationConfig, TERRAIN_COLORS, TERRAIN_NAMES, TerrainType, DEFAULT_CONFIG


class SimulationGUI:
    """
    Enhanced GUI for the Global Warming simulation with improved controls and visualization.
    
    Features:
    - Real-time simulation display
    - Control panel with play/pause/reset
    - Statistics display
    - Configurable simulation speed
    """
    
    def __init__(self, config: Optional[SimulationConfig] = None):
        """
        Initialize the GUI.
        
        Args:
            config: Optional SimulationConfig. Uses DEFAULT_CONFIG if None.
        """
        self.config = config or DEFAULT_CONFIG
        self.world = World(self.config)
        
        # GUI state
        self.is_running = False
        self.speed_delay = self.config.generation_interval_ms
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Global Warming Cellular Automata Simulation")
        self.root.geometry("800x700")
        
        self._setup_gui()
        self._update_display()
    
    def _setup_gui(self) -> None:
        """Set up the GUI layout and widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Global Warming Simulation", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # Control panel
        self._setup_control_panel(main_frame)
        
        # Statistics panel  
        self._setup_statistics_panel(main_frame)
        
        # Simulation display
        self._setup_simulation_display(main_frame)
        
        # Legend
        self._setup_legend(main_frame)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
    
    def _setup_control_panel(self, parent: ttk.Frame) -> None:
        """Set up the control panel with simulation controls."""
        control_frame = ttk.LabelFrame(parent, text="Controls", padding="5")
        control_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N), padx=(0, 10))
        
        # Play/Pause button
        self.play_button = ttk.Button(control_frame, text="Play", 
                                     command=self._toggle_simulation)
        self.play_button.grid(row=0, column=0, pady=2, sticky=tk.W+tk.E)
        
        # Reset button
        reset_button = ttk.Button(control_frame, text="Reset", 
                                 command=self._reset_simulation)
        reset_button.grid(row=1, column=0, pady=2, sticky=tk.W+tk.E)
        
        # Speed control
        ttk.Label(control_frame, text="Speed:").grid(row=2, column=0, sticky=tk.W, pady=(10, 0))
        
        self.speed_var = tk.DoubleVar(value=1.0)
        speed_scale = ttk.Scale(control_frame, from_=0.1, to=5.0, 
                               orient=tk.HORIZONTAL, variable=self.speed_var,
                               command=self._update_speed)
        speed_scale.grid(row=3, column=0, sticky=tk.W+tk.E, pady=2)
        
        # Step button
        step_button = ttk.Button(control_frame, text="Step", 
                                command=self._step_simulation)
        step_button.grid(row=4, column=0, pady=(10, 2), sticky=tk.W+tk.E)
        
        control_frame.columnconfigure(0, weight=1)
    
    def _setup_statistics_panel(self, parent: ttk.Frame) -> None:
        """Set up the statistics display panel."""
        stats_frame = ttk.LabelFrame(parent, text="Statistics", padding="5")
        stats_frame.grid(row=1, column=2, sticky=(tk.W, tk.E, tk.N), padx=(10, 0))
        
        # Day counter
        self.day_label = ttk.Label(stats_frame, text="Day: 0", font=('Arial', 12, 'bold'))
        self.day_label.grid(row=0, column=0, sticky=tk.W, pady=2)
        
        # Temperature stats
        self.avg_temp_label = ttk.Label(stats_frame, text="Avg Temp: 0°C")
        self.avg_temp_label.grid(row=1, column=0, sticky=tk.W, pady=2)
        
        self.max_temp_label = ttk.Label(stats_frame, text="Max Temp: 0°C")
        self.max_temp_label.grid(row=2, column=0, sticky=tk.W, pady=2)
        
        # Ice stats
        self.ice_label = ttk.Label(stats_frame, text="Ice: 0%")
        self.ice_label.grid(row=3, column=0, sticky=tk.W, pady=2)
        
        # Pollution stats
        self.pollution_label = ttk.Label(stats_frame, text="Avg Pollution: 0")
        self.pollution_label.grid(row=4, column=0, sticky=tk.W, pady=2)
        
        stats_frame.columnconfigure(0, weight=1)
    
    def _setup_simulation_display(self, parent: ttk.Frame) -> None:
        """Set up the main simulation display grid."""
        display_frame = ttk.LabelFrame(parent, text="World", padding="5")
        display_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), 
                          pady=(10, 0))
        
        # Create scrollable canvas for large boards
        canvas = tk.Canvas(display_frame, bg='white')
        scrollbar_v = ttk.Scrollbar(display_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollbar_h = ttk.Scrollbar(display_frame, orient=tk.HORIZONTAL, command=canvas.xview)
        canvas.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)
        
        # Grid frame inside canvas
        self.grid_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=self.grid_frame, anchor=tk.NW)
        
        # Create cell labels
        self.cell_labels = []
        board_size = self.config.board_size
        
        for i in range(board_size):
            row = []
            for j in range(board_size):
                label = tk.Label(self.grid_frame, text='0', width=3, height=1,
                               relief=tk.RAISED, borderwidth=1, font=('Arial', 8))
                label.grid(row=i, column=j, padx=1, pady=1)
                
                # Add tooltip functionality
                self._add_tooltip(label, i, j)
                row.append(label)
            self.cell_labels.append(row)
        
        # Configure scrollbars
        canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_v.grid(row=0, column=1, sticky=(tk.N, tk.S))
        scrollbar_h.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        display_frame.columnconfigure(0, weight=1)
        display_frame.rowconfigure(0, weight=1)
        
        # Update scroll region
        self.grid_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox('all'))
    
    def _setup_legend(self, parent: ttk.Frame) -> None:
        """Set up the color legend."""
        legend_frame = ttk.LabelFrame(parent, text="Legend", padding="5")
        legend_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        for i, (terrain_type, color) in enumerate(TERRAIN_COLORS.items()):
            terrain_name = TERRAIN_NAMES[terrain_type]
            
            color_label = tk.Label(legend_frame, bg=color, width=3, height=1, 
                                 relief=tk.RAISED, borderwidth=1)
            color_label.grid(row=0, column=i*2, padx=(0, 5))
            
            name_label = ttk.Label(legend_frame, text=terrain_name.capitalize())
            name_label.grid(row=0, column=i*2+1, padx=(0, 15), sticky=tk.W)
    
    def _add_tooltip(self, widget: tk.Widget, x: int, y: int) -> None:
        """Add tooltip functionality to a cell widget."""
        def on_enter(event):
            terrain, temp, clouds, pollution = self.world.board.get_cell(x, y)
            tooltip_text = (f"Position: ({x}, {y})"
                          f"Terrain: {TERRAIN_NAMES[terrain]}"
                          f"Temperature: {temp:.1f}°C"
                          f"Pollution: {pollution}"
                          f"Clouds: {'Yes' if clouds else 'No'}")
            # Simple tooltip - could be enhanced with a proper tooltip widget
            widget.configure(relief=tk.SUNKEN)
        
        def on_leave(event):
            widget.configure(relief=tk.RAISED)
        
        widget.bind('<Enter>', on_enter)
        widget.bind('<Leave>', on_leave)
    
    def _update_display(self) -> None:
        """Update the visual display with current world state."""
        board_size = self.config.board_size
        
        for i in range(board_size):
            for j in range(board_size):
                terrain, temperature, clouds, pollution = self.world.board.get_cell(i, j)
                
                # Update cell appearance
                color = TERRAIN_COLORS[terrain]
                temp_text = str(int(temperature))
                
                self.cell_labels[i][j].configure(
                    text=temp_text,
                    bg=color,
                    fg='black' if terrain != TerrainType.FOREST else 'white'
                )
        
        # Update statistics
        self._update_statistics()
    
    def _update_statistics(self) -> None:
        """Update the statistics display."""
        stats = self.world.get_current_statistics()
        
        self.day_label.configure(text=f"Day: {stats['age']}")
        self.avg_temp_label.configure(text=f"Avg Temp: {stats['avg_temperature']:.1f}°C")
        self.max_temp_label.configure(text=f"Max Temp: {stats['max_temperature']:.1f}°C")
        self.ice_label.configure(text=f"Ice: {stats['ice_percentage']:.1f}%")
        self.pollution_label.configure(text=f"Avg Pollution: {stats['avg_pollution']:.2f}")
    
    def _toggle_simulation(self) -> None:
        """Toggle between play and pause states."""
        if self.is_running:
            self._pause_simulation()
        else:
            self._start_simulation()
    
    def _start_simulation(self) -> None:
        """Start the simulation."""
        self.is_running = True
        self.play_button.configure(text="Pause")
        self._run_simulation()
    
    def _pause_simulation(self) -> None:
        """Pause the simulation."""
        self.is_running = False
        self.play_button.configure(text="Play")
    
    def _reset_simulation(self) -> None:
        """Reset the simulation to initial state."""
        self._pause_simulation()
        self.world.reset()
        self._update_display()
    
    def _step_simulation(self) -> None:
        """Advance the simulation by one step."""
        self.world.next_generation()
        self._update_display()
    
    def _update_speed(self, value: str) -> None:
        """Update simulation speed based on scale value."""
        speed = float(value)
        self.speed_delay = int(self.config.generation_interval_ms / speed)
    
    def _run_simulation(self) -> None:
        """Run the simulation loop."""
        if self.is_running:
            self.world.next_generation()
            self._update_display()
            
            # Check for termination conditions (only if auto termination is enabled)
            if self.config.enable_auto_termination:
                termination = self.world.get_termination_status()
                if any(termination.values()):
                    self._pause_simulation()
                    conditions = [k for k, v in termination.items() if v]
                    messagebox.showinfo("Simulation Complete", 
                                      f"Simulation ended: {', '.join(conditions)}")
                    return
            
            # Schedule next update
            self.root.after(self.speed_delay, self._run_simulation)
    
    def run(self) -> None:
        """Start the GUI main loop."""
        self.root.mainloop()
