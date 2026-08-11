import numpy as np
import tkinter as tk
import matplotlib.pyplot as plt
import logging
logging.getLogger('matplotlib').setLevel(logging.ERROR)

# Constants
G = 6.67430e-11
M_E = 5.972e24
R_E = 6.371e6
mu = G * M_E
I = 5e5
dt = 5
engagement_time = 30
max_time = 70 * 3600

# Globals
e = C_D = rp0 = Cm = epsilon_deg = None
shape = R = s = mass = None

def submit_all():
    global e, C_D, R, s, shape, mass, rp0, Cm, epsilon_deg
    try:
        shape = shape_var.get()
        if shape == "sphere":
            R = float(radius_entry.get())
            if not (1 <= R <= 10):
                raise ValueError("Radius must be between 1 and 10 cm.")
            R /= 100  # Convert to meters
            s = None
        elif shape == "cube":
            s = float(side_entry.get())
            if not (1 <= s <= 10):
                raise ValueError("Side length must be between 1 and 10 cm.")
            s /= 100
            R = None
        else:
            raise ValueError("Please select a shape.")

        mass = float(mass_entry.get())
        if not (0 < mass <= 10):
            raise ValueError("Mass must be between 0 and 10 kg.")

        rp0_km = float(rp0_entry.get())
        rp0 = R_E + rp0_km * 1000

        cm_input = int(cm_entry.get())
        if not (1 <= cm_input <= 10):
            raise ValueError("Cm must be between 1 and 10.")
        Cm = cm_input * 1e-5

        e_val = eccentricity_entry.get()
        e = 0 if path_var.get() == "Circular" else float(e_val)
        C_D = 2.2 if drag_var.get() == "Yes" else 0

        if angle_var.get() == "Normal":
            epsilon_deg = 0
        else:
            epsilon_deg = float(angle_entry.get())
            if not (0 < epsilon_deg < 90):
                raise ValueError("Angle must be between 0 and 90.")

        root.destroy()
    except ValueError as ve:
        error_label.config(text=str(ve))

# GUI Setup
root = tk.Tk()
root.attributes('-fullscreen', True)
root.attributes('-topmost', True)
root.title("Simulation Parameters")

frame = tk.Frame(root)
frame.place(relx=0.5, rely=0.5, anchor='center')

def update_shape_fields():
    if shape_var.get() == "sphere":
        radius_entry.config(state="normal")
        side_entry.config(state="disabled")
    else:
        radius_entry.config(state="disabled")
        side_entry.config(state="normal")

def update_path_fields():
    if path_var.get() == "Circular":
        eccentricity_entry.config(state="disabled")
    else:
        eccentricity_entry.config(state="normal")

def update_angle_fields():
    if angle_var.get() == "Normal":
        angle_entry.config(state="disabled")
    else:
        angle_entry.config(state="normal")

# Shape
tk.Label(frame, text="Shape of debris:").pack()
shape_var = tk.StringVar(value="sphere")
tk.Radiobutton(frame, text="Sphere", variable=shape_var, value="sphere", command=update_shape_fields).pack()
tk.Radiobutton(frame, text="Cube", variable=shape_var, value="cube", command=update_shape_fields).pack()

tk.Label(frame, text="Radius (cm) (for sphere) [1-10cm]:").pack()
radius_entry = tk.Entry(frame)
radius_entry.pack()

tk.Label(frame, text="Side length (cm) (for cube) [max 10cm]:").pack()
side_entry = tk.Entry(frame)
side_entry.pack()

# Mass, rp0, Cm
tk.Label(frame, text="Debris mass (kg) [max 10kg]:").pack()
mass_entry = tk.Entry(frame)
mass_entry.pack(pady=5)

tk.Label(frame, text="Initial perigee rp0 (km):").pack()
rp0_entry = tk.Entry(frame)
rp0_entry.pack(pady=5)

tk.Label(frame, text="Laser Cm value (1 to 10 → ×1e-5):").pack()
cm_entry = tk.Entry(frame)
cm_entry.pack(pady=5)

# Orbit path
tk.Label(frame, text="Orbit path type:").pack(pady=(15, 5))
path_var = tk.StringVar(value="Circular")
tk.Radiobutton(frame, text="Circular", variable=path_var, value="Circular", command=update_path_fields).pack()
tk.Radiobutton(frame, text="Elliptical", variable=path_var, value="Elliptical", command=update_path_fields).pack()

tk.Label(frame, text="Eccentricity (if elliptical):").pack()
eccentricity_entry = tk.Entry(frame)
eccentricity_entry.pack(pady=5)

# Drag
tk.Label(frame, text="Apply atmospheric drag?").pack(pady=(15, 5))
drag_var = tk.StringVar(value="No")
tk.Radiobutton(frame, text="Yes", variable=drag_var, value="Yes").pack()
tk.Radiobutton(frame, text="No", variable=drag_var, value="No").pack()

# Angle
tk.Label(frame, text="Laser incidence angle (ε):").pack(pady=(15, 5))
angle_var = tk.StringVar(value="Normal")
tk.Radiobutton(frame, text="Normal (ε = 0°)", variable=angle_var, value="Normal", command=update_angle_fields).pack()
tk.Radiobutton(frame, text="Custom (0° < ε < 90°)", variable=angle_var, value="Custom", command=update_angle_fields).pack()

angle_entry = tk.Entry(frame)
angle_entry.insert(0, "30")
angle_entry.pack(pady=5)

tk.Button(frame, text="Submit", command=submit_all).pack(pady=20)
error_label = tk.Label(frame, text="", fg="red")
error_label.pack()

# Initialize field states
update_shape_fields()
update_path_fields()
update_angle_fields()

root.mainloop()

# Computed constants
a0 = rp0 / (1 - e)
rp_final = R_E + 120e3
H = 8500
rho_0 = 1.225
epsilon_rad = np.radians(epsilon_deg)

# Area (drag)
if shape == "sphere":
    area_drag = np.pi * R**2
elif shape == "cube":
    area_drag = s**2

def laser_acceleration(R, s, m, Cm, I, shape):
    if shape == "sphere":
        factor = (9 / 96) ** (1/3)
        area = np.pi * R**2
        return factor * (area / m) * Cm * I
    elif shape == "cube":
        return (s**2 / m) * Cm * I

def drag_acceleration(h, v, C_D, A, m):
    rho = rho_0 * np.exp(-h / H)
    return 0.5 * rho * v**2 * C_D * A / m

def drp_dt(rp, a, a_theta):
    v = np.sqrt(mu * (2 / rp - 1 / a))
    numerator = 4 * a * v * rp
    denominator = mu * (1 - (2 * a / rp)) - a * v**2
    return (numerator / denominator) * a_theta if denominator != 0 else 0

# Simulation
rp = rp0
a = a0
t = 0
e_local = e
times, altitudes = [], []

while rp > rp_final:
    v = np.sqrt(mu * (2 / rp - 1 / a))
    a_laser = laser_acceleration(R, s, mass, Cm, I, shape) if (t % engagement_time == 0) else 0
    h = rp - R_E
    a_drag = drag_acceleration(h, v, C_D, area_drag, mass)

    ar = a_laser * np.sin(epsilon_rad)
    atheta = a_laser * np.cos(epsilon_rad)
    a_total = atheta + a_drag

    delta_rp = drp_dt(rp, a, a_total) * dt
    rp += delta_rp
    a = rp / (1 - e_local)

    n = np.sqrt(mu / a**3)
    de_dt = (np.sqrt(1 - e_local**2) / (n * a)) * ar
    e_local += de_dt * dt

    t += dt
    times.append(t)
    altitudes.append(rp - R_E)

    if rp <= rp_final:
        print(f"Cm = {Cm:.1e}: Reached 120 km at t = {t/60:.2f} minutes")
        break

# Plot
plt.figure(figsize=(10, 6))
plt.plot(np.array(times)/60, np.array(altitudes)/1e3, label=f"Cm = {Cm:.1e}", color='blue')
plt.xlabel("Time (minutes)")
plt.ylabel("Perigee Altitude (km)")
plt.title("Orbital Perigee Decay with Laser and Drag")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
