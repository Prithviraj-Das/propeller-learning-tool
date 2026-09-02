"""
Fixed-Wing Propeller Aircraft Performance Analysis Tool
Interactive learning tool for level flight performance assessment
Uses standard aviation units (altitude in ft, speed in knots, power in HP)
"""

import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class AircraftPerformanceTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Aircraft Performance Analysis - Level Flight")
        self.root.geometry("1200x800")
        
        # Aircraft database with parameters (weight in kg, area in m², power in HP)
        self.aircraft_database = {
            "Cessna 172 Skyhawk": {
                "weight": 1089,  # kg
                "wing_area": 16.2,  # m²
                "cd0": 0.025,
                "k_factor": 0.055,
                "prop_eff": 0.80,
                "max_power": 180,  # HP
                "props": 1
            },
            "Piper PA-28 Cherokee": {
                "weight": 1111,  # kg
                "wing_area": 14.9,  # m²
                "cd0": 0.027,
                "k_factor": 0.058,
                "prop_eff": 0.78,
                "max_power": 180,  # HP
                "props": 1
            },
            "Beechcraft Bonanza F33A": {
                "weight": 1542,  # kg
                "wing_area": 16.8,  # m²
                "cd0": 0.023,
                "k_factor": 0.052,
                "prop_eff": 0.82,
                "max_power": 285,  # HP
                "props": 1
            },
            "Cirrus SR22": {
                "weight": 1542,  # kg
                "wing_area": 13.5,  # m²
                "cd0": 0.021,
                "k_factor": 0.048,
                "prop_eff": 0.83,
                "max_power": 310,  # HP
                "props": 1
            },
            "Diamond DA42 Twin Star": {
                "weight": 1999,  # kg
                "wing_area": 16.8,  # m²
                "cd0": 0.024,
                "k_factor": 0.050,
                "prop_eff": 0.82,
                "max_power": 340,  # HP (2x 170 HP)
                "props": 2
            },
            "Beechcraft Baron 58": {
                "weight": 2449,  # kg
                "wing_area": 18.5,  # m²
                "cd0": 0.028,
                "k_factor": 0.054,
                "prop_eff": 0.80,
                "max_power": 600,  # HP (2x 300 HP)
                "props": 2
            },
            "Piper PA-34 Seneca": {
                "weight": 2155,  # kg
                "wing_area": 19.4,  # m²
                "cd0": 0.030,
                "k_factor": 0.057,
                "prop_eff": 0.79,
                "max_power": 440,  # HP (2x 220 HP)
                "props": 2
            },
            "Cessna 310": {
                "weight": 2495,  # kg
                "wing_area": 16.3,  # m²
                "cd0": 0.029,
                "k_factor": 0.055,
                "prop_eff": 0.81,
                "max_power": 520,  # HP (2x 260 HP)
                "props": 2
            },
            "Custom": {
                "weight": 1089,  # kg
                "wing_area": 16.2,  # m²
                "cd0": 0.025,
                "k_factor": 0.055,
                "prop_eff": 0.80,
                "max_power": 180,  # HP
                "props": 1
            }
        }
        
        # Create main container
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Create input panel
        self.create_input_panel(main_frame)
        
        # Create visualization panel
        self.create_visualization_panel(main_frame)
        
        # Create results panel
        self.create_results_panel(main_frame)
        
    def create_input_panel(self, parent):
        input_frame = ttk.LabelFrame(parent, text="Aircraft Selection & Parameters", padding="10")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Aircraft selection dropdown
        ttk.Label(input_frame, text="Select Aircraft:", font=("Arial", 10, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        self.aircraft_var = tk.StringVar(value="Cessna 172 Skyhawk")
        aircraft_dropdown = ttk.Combobox(input_frame, textvariable=self.aircraft_var, 
                                        values=list(self.aircraft_database.keys()),
                                        state="readonly", width=25)
        aircraft_dropdown.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=(0, 10), padx=5)
        aircraft_dropdown.bind("<<ComboboxSelected>>", self.on_aircraft_selected)
        
        # Separator
        ttk.Separator(input_frame, orient='horizontal').grid(
            row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # Parameter entries
        params = [
            ("Weight (kg)", "weight"),
            ("Wing Area (m²)", "wing_area"),
            ("Parasite Drag Coef (CD0)", "cd0"),
            ("Induced Drag Factor (K)", "k_factor"),
            ("Propeller Efficiency", "prop_eff"),
            ("Max Power (HP)", "max_power"),
            ("Number of Propellers", "props"),
        ]
        
        self.entries = {}
        for i, (label, key) in enumerate(params, start=2):
            ttk.Label(input_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(input_frame, width=15)
            entry.grid(row=i, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
            self.entries[key] = entry
        
        # Altitude input (always editable)
        ttk.Separator(input_frame, orient='horizontal').grid(
            row=len(params)+2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(input_frame, text="Altitude (ft)", font=("Arial", 9, "bold")).grid(
            row=len(params)+3, column=0, sticky=tk.W, pady=5)
        self.altitude_entry = ttk.Entry(input_frame, width=15)
        self.altitude_entry.insert(0, "0")
        self.altitude_entry.grid(row=len(params)+3, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        # Calculate button
        calc_btn = ttk.Button(input_frame, text="Calculate Performance", 
                             command=self.calculate_performance)
        calc_btn.grid(row=len(params)+4, column=0, columnspan=2, pady=15)
        
        # Info label
        self.info_label = ttk.Label(input_frame, text="", 
                                    foreground="gray", font=("Arial", 8), wraplength=250)
        self.info_label.grid(row=len(params)+5, column=0, columnspan=2)
        
        # Load default aircraft
        self.load_aircraft("Cessna 172 Skyhawk")
        
    def on_aircraft_selected(self, event=None):
        """Handle aircraft selection from dropdown"""
        selected = self.aircraft_var.get()
        self.load_aircraft(selected)
        
    def load_aircraft(self, aircraft_name):
        """Load aircraft parameters into entry fields"""
        if aircraft_name not in self.aircraft_database:
            return
            
        params = self.aircraft_database[aircraft_name]
        
        # Enable editing temporarily to update values
        self.set_entries_state("normal")
        
        # Update entry fields
        for key, value in params.items():
            if key in self.entries:
                self.entries[key].delete(0, tk.END)
                self.entries[key].insert(0, str(value))
        
        # Enable/disable editing based on selection
        if aircraft_name == "Custom":
            self.info_label.config(text="Custom mode: Edit all parameters as needed")
        else:
            self.set_entries_state("readonly")
            props = params.get("props", 1)
            prop_text = "single-propeller" if props == 1 else "twin-propeller"
            self.info_label.config(text=f"Preset {prop_text} aircraft\nSelect 'Custom' to edit parameters")
    
    def set_entries_state(self, state):
        """Enable or disable parameter entry fields"""
        for entry in self.entries.values():
            entry.config(state=state)
        
    def create_visualization_panel(self, parent):
        viz_frame = ttk.LabelFrame(parent, text="Performance Curves", padding="10")
        viz_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=viz_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def create_results_panel(self, parent):
        results_frame = ttk.LabelFrame(parent, text="Performance Results", padding="10")
        results_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), 
                          padx=5, pady=5)
        
        self.results_text = tk.Text(results_frame, height=8, width=80, 
                                   font=("Courier", 10))
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
    def get_atmospheric_properties(self, altitude_ft):
        """Calculate atmospheric properties using ISA (International Standard Atmosphere)"""
        # Convert altitude to meters for calculation
        altitude_m = altitude_ft * 0.3048
        
        # Sea level standard atmosphere values (ISA)
        rho_sl = 1.225  # kg/m³
        T_sl = 288.15  # Kelvin (15°C)
        P_sl = 101325  # Pa (Pascals)
        g = 9.80665  # m/s² (gravitational acceleration)
        R = 287.05  # J/(kg·K) (specific gas constant for air)
        
        # Temperature lapse rate in troposphere
        L = -0.0065  # K/m
        
        # Calculate temperature at altitude
        T = T_sl + L * altitude_m
        
        # Calculate pressure and density
        if altitude_m < 11000:  # Troposphere
            pressure_ratio = (T / T_sl) ** (-g / (L * R))
            P = P_sl * pressure_ratio
        else:  # Lower stratosphere (isothermal)
            T_tropopause = T_sl + L * 11000
            P_tropopause = P_sl * (T_tropopause / T_sl) ** (-g / (L * R))
            P = P_tropopause * np.exp(-g * (altitude_m - 11000) / (R * T_tropopause))
            T = T_tropopause
        
        # Calculate density using ideal gas law
        rho = P / (R * T)
        sigma = rho / rho_sl  # Density ratio
        
        return rho, sigma, T, P
    
    def calculate_ceiling(self, W_kg, S, CD0, K, eta_p, P_max_W):
        """Calculate service ceiling and absolute ceiling"""
        g = 9.80665
        W = W_kg * g
        
        # Search for ceiling by testing altitudes (reduced from 200 to 100 for speed)
        test_altitudes_ft = np.linspace(0, 40000, 100)
        max_ROC_at_altitude = []
        
        for alt_ft in test_altitudes_ft:
            rho, sigma, T, P = self.get_atmospheric_properties(alt_ft)
            
            # Power available at this altitude
            P_avail_W = P_max_W * sigma
            
            # Find speed for best rate of climb at this altitude
            # Test a range of speeds (reduced from 50 to 30 for speed)
            V_test_ms = np.linspace(20, 100, 30)
            
            # Calculate power required at each speed
            CL = W / (0.5 * rho * V_test_ms**2 * S)
            CD = CD0 + K * CL**2
            D = 0.5 * rho * V_test_ms**2 * S * CD
            P_req_W = D * V_test_ms
            
            # Find maximum rate of climb at this altitude
            excess_power_W = P_avail_W - P_req_W
            ROC_ms = excess_power_W / W
            ROC_fpm = ROC_ms * 196.85
            
            if np.any(ROC_fpm > 0):
                max_ROC_at_altitude.append(np.max(ROC_fpm))
            else:
                max_ROC_at_altitude.append(0)
                # Stop searching once ROC becomes 0
                break
        
        max_ROC_at_altitude = np.array(max_ROC_at_altitude)
        
        # Service ceiling: altitude where ROC = 100 ft/min
        service_ceiling_ft = 0
        if np.any(max_ROC_at_altitude >= 100):
            idx_service = np.where(max_ROC_at_altitude >= 100)[0]
            if len(idx_service) > 0:
                service_ceiling_ft = test_altitudes_ft[idx_service[-1]]
        
        # Absolute ceiling: altitude where ROC = 0
        absolute_ceiling_ft = 0
        if np.any(max_ROC_at_altitude > 0):
            idx_absolute = np.where(max_ROC_at_altitude > 0)[0]
            if len(idx_absolute) > 0:
                absolute_ceiling_ft = test_altitudes_ft[idx_absolute[-1]]
        
        return service_ceiling_ft, absolute_ceiling_ft
    
     
        
    def plot_performance(self, V_kts, P_req_HP, P_avail_HP, T_req, T_avail, V_max_kts_TAS, V_best_range_kts_TAS, V_stall_kts_TAS, aircraft_name):
        """Create performance plots"""
        self.fig.clear()
        
        # Power plot
        ax1 = self.fig.add_subplot(2, 1, 1)
        ax1.plot(V_kts, P_req_HP, 'b-', linewidth=2, label='Power Required')
        ax1.axhline(y=P_avail_HP, color='r', linestyle='--', 
                linewidth=2, label='Power Available')
        if V_max_kts_TAS > 0:
            ax1.axvline(x=V_max_kts_TAS, color='g', linestyle=':', 
                    linewidth=1.5, label=f'Vmax = {V_max_kts_TAS:.1f} kts')
            ax1.axvline(x=V_best_range_kts_TAS, color='orange', linestyle=':', 
                    linewidth=1.5, label=f'Best Range = {V_best_range_kts_TAS:.1f} kts')
            ax1.axvline(x=V_stall_kts_TAS, color='purple', linestyle=':', 
                    linewidth=1.5, label=f'Vstall ≈ {V_stall_kts_TAS:.1f} kts')
        ax1.set_xlabel('Velocity (KTAS)', fontsize=10)
        ax1.set_ylabel('Power (HP)', fontsize=10)
        ax1.set_title(f'{aircraft_name} - Power Required vs Available', 
                    fontsize=11, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.legend(fontsize=8, loc='best')
        ax1.set_xlim([30, 260])
        
        # Thrust plot
        ax2 = self.fig.add_subplot(2, 1, 2)
        ax2.plot(V_kts, T_req, 'b-', linewidth=2, label='Thrust Required')
        ax2.plot(V_kts, T_avail, 'r--', linewidth=2, label='Thrust Available')
        ax2.set_xlabel('Velocity (KTAS)', fontsize=10)
        ax2.set_ylabel('Thrust (N)', fontsize=10)
        ax2.set_title('Thrust Required vs Available', fontsize=11, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.legend(fontsize=8, loc='best')
        ax2.set_xlim([30, 260])
        
        self.fig.tight_layout()
        self.canvas.draw()


    def calculate_performance(self):
            """Main calculation function"""
            try:
                # Get input values
                W_kg = float(self.entries['weight'].get())
                S = float(self.entries['wing_area'].get())
                CD0 = float(self.entries['cd0'].get())
                K = float(self.entries['k_factor'].get())
                eta_p = float(self.entries['prop_eff'].get())
                P_max_HP = float(self.entries['max_power'].get())
                n_props = int(float(self.entries['props'].get()))
                alt_ft = float(self.altitude_entry.get())
                
                aircraft_name = self.aircraft_var.get()
                
                # Convert weight to Newtons
                g = 9.80665  # m/s²
                W = W_kg * g  # Weight in Newtons
                
                # Convert power to Watts
                P_max_W = P_max_HP * 745.7  # 1 HP = 745.7 W
                
                # Get atmospheric properties
                rho, sigma, T, P = self.get_atmospheric_properties(alt_ft)
                
                # Velocity range for analysis (knots converted to m/s)
                V_kts = np.linspace(40, 250, 100)
                V_ms = V_kts * 0.514444  # Convert knots to m/s
                
                # Calculate lift coefficient
                CL = W / (0.5 * rho * V_ms**2 * S)
                
                # Calculate drag coefficient
                CD = CD0 + K * CL**2
                
                # Calculate drag force (Newtons)
                D = 0.5 * rho * V_ms**2 * S * CD
                
                # Power required (HP)
                P_thrust_req_W = D * V_ms
                P_req_W = P_thrust_req_W / eta_p
                P_req_HP = P_req_W / 745.7
                
                # Power available (HP) - decreases with altitude
                P_avail_W = P_max_W * sigma
                P_avail_HP = P_avail_W / 745.7
                
                # Thrust required and available (Newtons)
                T_req = D
                T_avail = (P_avail_W * eta_p) / V_ms

                # Best range for prop aircraft occurs at minimum drag (max L/D)
                D_min_idx = np.argmin(D)
                V_best_range_kts_TAS = V_kts[D_min_idx]
                LD_max = W / D[D_min_idx]

                # Excess power for climb is thrust power available minus thrust power required
                excess_thrust_power_W = (P_avail_W * eta_p) - P_thrust_req_W
                ROC_ms = excess_thrust_power_W / W
                ROC_fpm = ROC_ms * 196.85
                idx_valid = P_req_HP < P_avail_HP
                max_ROC_fpm = np.max(ROC_fpm[idx_valid])
                V_best_climb_kts_TAS = V_kts[np.argmax(ROC_fpm)]

                # Find key performance points
                
                if np.any(idx_valid):
                    V_max_idx = np.where(idx_valid)[0][-1]
                    V_max_kts_TAS = V_kts[V_max_idx]
                    
                    # Find best L/D (minimum power required)
                    P_req_min_idx = np.argmin(P_req_HP)
                    V_best_range_kts_TAS = V_kts[P_req_min_idx]
                    LD_max = W / D[P_req_min_idx]
                    
                    # Stall speed (approximate)
                    CL_max = 1.4  # Typical value
                    V_stall_ms = np.sqrt((2 * W) / (rho * S * CL_max))
                    V_stall_kts_TAS = V_stall_ms / 0.514444
                    
                    # Rate of climb at various speeds (ft/min)
                    excess_power_W = P_avail_W - P_req_W
                    ROC_ms = excess_power_W / W  # m/s
                    ROC_fpm = ROC_ms * 196.85  # Convert m/s to ft/min
                    max_ROC_fpm = np.max(ROC_fpm[idx_valid])
                    V_best_climb_kts_TAS = V_kts[np.argmax(ROC_fpm)]
                    
                    # Convert TAS to IAS (Indicated Airspeed)
                    # IAS = TAS * sqrt(sigma) - approximation for subsonic speeds
                    V_max_kts_IAS = V_max_kts_TAS * np.sqrt(sigma)
                    V_stall_kts_IAS = V_stall_kts_TAS * np.sqrt(sigma)
                    V_best_range_kts_IAS = V_best_range_kts_TAS * np.sqrt(sigma)
                    V_best_climb_kts_IAS = V_best_climb_kts_TAS * np.sqrt(sigma)
                else:
                    V_max_kts_TAS = 0
                    V_best_range_kts_TAS = 0
                    LD_max = 0
                    V_stall_kts_TAS = 0
                    max_ROC_fpm = 0
                    V_best_climb_kts_TAS = 0
                    V_max_kts_IAS = 0
                    V_stall_kts_IAS = 0
                    V_best_range_kts_IAS = 0
                    V_best_climb_kts_IAS = 0
                

                # Calculate service ceiling (altitude where ROC = 100 ft/min)
                # and absolute ceiling (altitude where ROC = 0)
                service_ceiling_ft, absolute_ceiling_ft = self.calculate_ceiling(
                    W_kg, S, CD0, K, eta_p, P_max_W)
                
                # Display results
                self.display_results(V_max_kts_TAS, V_max_kts_IAS,  
                                V_stall_kts_TAS,  V_stall_kts_IAS, 
                                V_best_range_kts_TAS, V_best_range_kts_IAS,  
                                V_best_climb_kts_TAS, V_best_climb_kts_IAS,
                                LD_max, max_ROC_fpm, alt_ft, sigma, 
                                aircraft_name, n_props,
                                service_ceiling_ft, absolute_ceiling_ft)

                self.plot_performance(V_kts, P_req_HP, P_avail_HP, T_req, T_avail, V_max_kts_IAS, V_best_range_kts_IAS, V_stall_kts_IAS, aircraft_name)

            except ValueError as e:
                self.results_text.delete(1.0, tk.END)
                self.results_text.insert(1.0, f"Error: Please enter valid numeric values\n{str(e)}")
            
    def display_results(self, V_max_TAS, V_max_IAS, V_stall_TAS, V_stall_IAS,
                       V_best_range_TAS, V_best_range_IAS, V_best_climb_TAS, V_best_climb_IAS,
                       LD_max, max_ROC_fpm, alt_ft, sigma, aircraft_name, n_props,
                       service_ceiling_ft, absolute_ceiling_ft):
        """Display calculated results"""
        prop_type = "Single-Propeller" if n_props == 1 else "Twin-Propeller"
        
        # Ensure all numeric values are floats
        V_max_TAS = float(V_max_TAS) if V_max_TAS else 0.0
        V_max_IAS = float(V_max_IAS) if V_max_IAS else 0.0
        V_stall_TAS = float(V_stall_TAS) if V_stall_TAS else 0.0
        V_stall_IAS = float(V_stall_IAS) if V_stall_IAS else 0.0
        V_best_range_TAS = float(V_best_range_TAS) if V_best_range_TAS else 0.0
        V_best_range_IAS = float(V_best_range_IAS) if V_best_range_IAS else 0.0
        V_best_climb_TAS = float(V_best_climb_TAS) if V_best_climb_TAS else 0.0
        V_best_climb_IAS = float(V_best_climb_IAS) if V_best_climb_IAS else 0.0
        LD_max = float(LD_max) if LD_max else 0.0
        max_ROC_fpm = float(max_ROC_fpm) if max_ROC_fpm else 0.0
        service_ceiling_ft = float(service_ceiling_ft) if service_ceiling_ft else 0.0
        absolute_ceiling_ft = float(absolute_ceiling_ft) if absolute_ceiling_ft else 0.0
        
        results = f"""
===================================================================
            AIRCRAFT PERFORMANCE ANALYSIS RESULTS                  
===================================================================
  Aircraft:              {aircraft_name:<45}
  Configuration:         {prop_type:<45}
  Analysis Altitude:     {alt_ft:8.0f} ft                          
  Density Ratio (σ):     {sigma:8.4f}                              
                                                                   
  Maximum Speed:         {V_max_TAS:6.1f} KTAS  ({V_max_IAS:6.1f} KIAS)
  Stall Speed:           {V_stall_TAS:6.1f} KTAS  ({V_stall_IAS:6.1f} KIAS)
  Best Range Speed:      {V_best_range_TAS:6.1f} KTAS  ({V_best_range_IAS:6.1f} KIAS)
  Best Climb Speed:      {V_best_climb_TAS:6.1f} KTAS  ({V_best_climb_IAS:6.1f} KIAS)
                                                                   
  Max L/D Ratio:         {LD_max:8.2f}                             
  Max Rate of Climb:     {max_ROC_fpm:8.0f} ft/min                 
                                                                   
  Service Ceiling:       {service_ceiling_ft:8.0f} ft              
  Absolute Ceiling:      {absolute_ceiling_ft:8.0f} ft             
===================================================================

Note: KTAS = Knots True Airspeed (actual speed through air)
      KIAS = Knots Indicated Airspeed (what instruments show)
      Stall speeds and V-speeds are conventionally referenced in IAS
      Best Range Speed occurs at max L/D (minimum drag condition)
      Best Climb Speed occurs at max excess power condition
      Service Ceiling is where rate of climb = 100 ft/min
      Absolute Ceiling is where rate of climb = 0 ft/min
"""
        
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, results)

def main():
    root = tk.Tk()
    app = AircraftPerformanceTool(root)
    root.mainloop()

if __name__ == "__main__":
    main()