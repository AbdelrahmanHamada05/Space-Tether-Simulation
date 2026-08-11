import tkinter as tk
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import numpy as np

class GraphApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Graph Input")
        self.graph_count = 0
        self.current_graph = 1
        self.current_point = 0
        self.all_graphs_data = []
        self.x_data = []
        self.y_data = []

        self.setup_graph_count_screen()
        self.root.mainloop()

    def setup_graph_count_screen(self):
        self.clear_screen()

        tk.Label(self.root, text="Enter number of graphs:").pack(pady=10)
        self.graph_count_entry = tk.Entry(self.root)
        self.graph_count_entry.pack()

        tk.Button(self.root, text="Submit", command=self.submit_graph_count).pack(pady=10)
        self.error_label = tk.Label(self.root, text="", fg="red")
        self.error_label.pack()

    def submit_graph_count(self):
        try:
            self.graph_count = int(self.graph_count_entry.get())
            if self.graph_count <= 0:
                raise ValueError("Number of graphs must be positive.")
            self.setup_point_input_screen()
        except ValueError:
            self.show_error("Please enter a valid number of graphs.")

    def setup_point_input_screen(self):
        self.clear_screen()

        tk.Label(self.root, text=f"Graph {self.current_graph} - Point {self.current_point + 1} of 5").pack(pady=10)
        tk.Label(self.root, text="Enter Cm value (1 to 10):").pack()
        self.x_entry = tk.Entry(self.root)
        self.x_entry.pack()

        tk.Label(self.root, text="Enter T value (days):").pack()
        self.y_entry = tk.Entry(self.root)
        self.y_entry.pack()

        tk.Button(self.root, text="Submit", command=self.submit_point).pack(pady=10)
        self.error_label = tk.Label(self.root, text="", fg="red")
        self.error_label.pack()

    def submit_point(self):
        try:
            cm_input = float(self.x_entry.get()) * 1e-5  # Automatically convert Cm
            t_input = float(self.y_entry.get())
            self.x_data.append(cm_input)
            self.y_data.append(t_input)
            self.current_point += 1
            if self.current_point == 5:
                self.all_graphs_data.append((self.x_data, self.y_data))
                self.x_data = []
                self.y_data = []
                self.current_point = 0
                self.current_graph += 1
                if self.current_graph > self.graph_count:
                    self.root.destroy()
                    self.plot_graphs()
                    return
            self.setup_point_input_screen()
        except ValueError:
            self.show_error("Please enter valid numeric values for Cm and T.")

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_error(self, message):
        self.error_label.config(text=message)

    def power_law(self, x, a, b):
        return a * x ** b

    def calc_r_squared(self, actual, predicted):
        residuals = actual - predicted
        ss_res = np.sum(residuals ** 2)
        ss_tot = np.sum((actual - np.mean(actual)) ** 2)
        return 1 - (ss_res / ss_tot)

    def plot_graphs(self):
        plt.figure(figsize=(10, 6))
        colors = plt.cm.viridis(np.linspace(0, 1, self.graph_count))

        for i, (x, y) in enumerate(self.all_graphs_data):
            x = np.array(x)
            y = np.array(y)
            params, _ = curve_fit(self.power_law, x, y)
            a, b = params
            fit_x = np.linspace(min(x), max(x), 100)
            fit_y = self.power_law(fit_x, *params)
            y_fit = self.power_law(x, *params)
            r2 = self.calc_r_squared(y, y_fit)

            plt.scatter(x, y, color=colors[i], label=f"Graph {i+1} Data")
            plt.plot(fit_x, fit_y, '--', color=colors[i],
                     label=f"Graph {i+1}: T = {a:.2e}·Cm^{b:.2f}, R² = {r2:.4f}")

        plt.title("Decay Time vs Coupling Coefficient (Cm)")
        plt.xlabel("Cm (N·s/J)")
        plt.ylabel("T (days)")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.show()

# Run the app
GraphApp()
