import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from queue import PriorityQueue
import math
import random

EMPTY = 0
WALL = 1
START = 2
END = 3
VISITED_ASTAR = 4
VISITED_GBFS = 5
PATH = 6
class PathfindingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Dynamic Pathfinding")
        self.root.geometry("1400x1000")
        # Grid settings
        self.rows = 20
        self.cols = 20
        self.grid = [[EMPTY for x in range(self.cols)] for y in range(self.rows)]
        self.start_pos = None
        self.goal_pos = None
        # App Variables
        self.algorithm = "A*"
        self.heuristic = "Manhattan"
        self.dynamic_mode = tk.BooleanVar(value=False)
        # Metrics Tracking
        self.searching = False
        self.nodes_visited = 0
        self.path_cost = 0
        # Setup GUI Frames
        self.setup_gui()
    def setup_gui(self):
        # Left side - Controls
        control_frame = ttk.LabelFrame(self.root, text="Controls", padding="10")
        control_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        # Algorithm selection
        ttk.Label(control_frame, text="Algorithm:").grid(row=0, column=0, sticky="w", pady=5)
        self.algo_var = tk.StringVar(value="A*")
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algo_var, values=["A*", "Greedy BFS"], state="readonly")
        algo_combo.grid(row=0, column=1, pady=5)
        algo_combo.bind('<<ComboboxSelected>>', lambda e: setattr(self, 'algorithm', self.algo_var.get()))
        # Heuristic selection
        ttk.Label(control_frame, text="Heuristic:").grid(row=1, column=0, sticky="w", pady=5)
        self.heur_var = tk.StringVar(value="Manhattan")
        heur_combo = ttk.Combobox(control_frame, textvariable=self.heur_var, values=["Manhattan", "Euclidean"], state="readonly")
        heur_combo.grid(row=1, column=1, pady=5)
        heur_combo.bind('<<ComboboxSelected>>', lambda e: setattr(self, 'heuristic', self.heur_var.get()))
        # Buttons
        ttk.Button(control_frame, text="Random Walls (30%)", command=self.random_walls).grid(row=2, column=0, columnspan=2, pady=5, sticky="ew")
        ttk.Button(control_frame, text="Clear Grid", command=self.clear_grid).grid(row=3, column=0, columnspan=2, pady=5, sticky="ew")
        ttk.Button(control_frame, text="Find Path!", command=self.start_search).grid(row=4, column=0, columnspan=2, pady=5, sticky="ew")
        ttk.Button(control_frame, text="Stop Search", command=self.stop_search).grid(row=5, column=0, columnspan=2, pady=5, sticky="ew")
        # Dynamic Mode
        ttk.Checkbutton(control_frame, text="Dynamic Mode (Spawns Walls)", variable=self.dynamic_mode).grid(row=6, column=0, columnspan=2, pady=10)
        # Simple Text Instructions
        instructions = "Left Click: Draw Walls & Start/End\nRight Click: Erase Walls"
        ttk.Label(control_frame, text=instructions, foreground="gray").grid(row=7, column=0, columnspan=2, pady=10)
        # Metrics display
        self.metrics_text = tk.StringVar(value="Status: Ready\nNodes Visited: 0\nPath Length: 0")
        ttk.Label(control_frame, textvariable=self.metrics_text, font=("Arial", 12)).grid(row=8, column=0, columnspan=2, pady=20)
        # Right side - The Plotting Canvas
        grid_frame = ttk.Frame(self.root)
        grid_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.fig, self.ax = plt.subplots(figsize=(10, 10))
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.canvas = FigureCanvasTkAgg(self.fig, master=grid_frame)
        self.canvas.get_tk_widget().pack()
        # Listen for mouse clicks
        self.canvas.mpl_connect('button_press_event', self.on_click)
        self.canvas.mpl_connect('motion_notify_event', self.on_drag)
        self.canvas.mpl_connect('button_release_event', self.on_release)
        self.mouse_down = False
        self.drag_button = None
        self.draw_grid()
    def draw_grid(self):
        from matplotlib.colors import ListedColormap
        cmap = ListedColormap(['white', 'black', 'blue', 'red', 'lightblue', 'pink', 'green'])
        self.ax.clear()
        self.ax.imshow(self.grid, cmap=cmap, vmin=0, vmax=6)
        for r in range(self.rows + 1):
            self.ax.axhline(r - 0.5, color='lightgray', linewidth=0.5)
        for c in range(self.cols + 1):
            self.ax.axvline(c - 0.5, color='lightgray', linewidth=0.5)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.canvas.draw()
    def get_cell_from_mouse(self, event):
        if event.inaxes != self.ax: return None, None
        col = int(round(event.xdata))
        row = int(round(event.ydata))
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return row, col
        return None, None
    def on_click(self, event):
        if self.searching: return
        self.mouse_down = True
        self.drag_button = event.button
        self.handle_grid_interaction(event)
    def on_drag(self, event):
        if self.searching or not self.mouse_down: return
        self.handle_grid_interaction(event)
    def on_release(self, event):
        self.mouse_down = False
    def handle_grid_interaction(self, event):
        row, col = self.get_cell_from_mouse(event)
        if row is None: return
        if self.drag_button == 1:  # Left Click
            if not self.start_pos and (row, col) != self.goal_pos:
                self.start_pos = (row, col)
                self.grid[row][col] = START
            elif not self.goal_pos and (row, col) != self.start_pos:
                self.goal_pos = (row, col)
                self.grid[row][col] = END
            elif (row, col) != self.start_pos and (row, col) != self.goal_pos:
                self.grid[row][col] = WALL
        elif self.drag_button == 3:  # Right Click = Erase
            if (row, col) == self.start_pos:
                self.start_pos = None
            elif (row, col) == self.goal_pos:
                self.goal_pos = None
            self.grid[row][col] = EMPTY    
        self.draw_grid()
    def random_walls(self):
        self.stop_search()
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) != self.start_pos and (r, c) != self.goal_pos:
                    if random.random() < 0.3:
                        self.grid[r][c] = WALL
                    else:
                        self.grid[r][c] = EMPTY
        self.draw_grid()
    def clear_grid(self):
        self.stop_search()
        self.start_pos = None
        self.goal_pos = None
        self.grid = [[EMPTY for x in range(self.cols)] for y in range(self.rows)]
        self.metrics_text.set("Status: Cleared\nNodes Visited: 0\nPath Cost: 0")
        self.draw_grid()
    def stop_search(self):
        self.searching = False
    def get_heuristic(self, p1, p2):
        r1, c1 = p1
        r2, c2 = p2
        if self.heuristic == "Manhattan":
            return abs(r1 - r2) + abs(c1 - c2)
        else:
            return math.sqrt((r1 - r2)**2 + (c1 - c2)**2)
    def get_valid_neighbors(self, r, c):
        neighbors = []
        if r > 0 and self.grid[r-1][c] != WALL: neighbors.append((r-1, c))
        if r < self.rows-1 and self.grid[r+1][c] != WALL: neighbors.append((r+1, c))
        if c > 0 and self.grid[r][c-1] != WALL: neighbors.append((r, c-1))
        if c < self.cols-1 and self.grid[r][c+1] != WALL: neighbors.append((r, c+1))
        return neighbors
    def reconstruct_path(self, parent_map, current):
        path = []
        while current in parent_map:
            path.append(current)
            current = parent_map[current]
        self.path_cost = len(path)
        for (r, c) in path:
            if (r, c) != self.start_pos and (r, c) != self.goal_pos:
                self.grid[r][c] = PATH
        self.draw_grid()
        status = f"Status: Path Found!\nNodes Visited: {self.nodes_visited}\nPath Length: {self.path_cost}"
        self.metrics_text.set(status)
        messagebox.showinfo("Success", f"Path found!\nLength: {self.path_cost} steps\nNodes Visited: {self.nodes_visited}")
        if self.dynamic_mode.get():
            self.simulate_dynamic_obstacles(path)
    def start_search(self):
        if not self.start_pos or not self.goal_pos:
            messagebox.showwarning("Warning", "Please set start and goal points!")
            return
        self.searching = True
        self.nodes_visited = 0
        self.path_cost = 0
        self.metrics_text.set("Status: Searching...\nNodes: 0\nPath: 0")
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] in [VISITED_ASTAR, VISITED_GBFS, PATH]:
                    self.grid[r][c] = EMPTY
        self.frontier = PriorityQueue()
        self.count = 0
        self.came_from = {}
        if self.algorithm == "A*":
            self.g_scores = { (r, c): float('inf') for r in range(self.rows) for c in range(self.cols) }
            self.g_scores[self.start_pos] = 0
            first_priority = self.get_heuristic(self.start_pos, self.goal_pos)
            self.frontier.put((first_priority, self.count, self.start_pos))
            self.open_set_tracker = {self.start_pos}
            self.root.after(50, self.a_star_step)
        else:
            self.frontier.put((0, self.count, self.start_pos))
            self.greedy_visited = {self.start_pos}
            self.root.after(50, self.greedy_step)

    def greedy_step(self):
        if not self.searching: return
        if self.frontier.empty():
            self.search_failed()
            return
        current_pos = self.frontier.get()[2]
        if current_pos == self.goal_pos:
            self.searching = False
            self.reconstruct_path(self.came_from, current_pos)
            return
            
        if current_pos != self.start_pos:
            self.grid[current_pos[0]][current_pos[1]] = VISITED_GBFS
        self.nodes_visited += 1
        
        for n_pos in self.get_valid_neighbors(current_pos[0], current_pos[1]):
            if n_pos not in self.greedy_visited:
                self.greedy_visited.add(n_pos)
                self.came_from[n_pos] = current_pos
                self.count += 1
                h = self.get_heuristic(n_pos, self.goal_pos)
                self.frontier.put((h, self.count, n_pos))
        self.metrics_text.set(f"Status: Searching...\nNodes Visited: {self.nodes_visited}\nPath Length: 0")
        self.draw_grid()
        self.root.after(20, self.greedy_step)

    def a_star_step(self):
        if not self.searching: return
        if self.frontier.empty():
            self.search_failed()
            return
        current_pos = self.frontier.get()[2]
        self.open_set_tracker.remove(current_pos)
        if current_pos == self.goal_pos:
            self.searching = False
            self.reconstruct_path(self.came_from, current_pos)
            return
        if current_pos != self.start_pos:
            self.grid[current_pos[0]][current_pos[1]] = VISITED_ASTAR
        self.nodes_visited += 1
        for n_pos in self.get_valid_neighbors(current_pos[0], current_pos[1]):
            temp_g_score = self.g_scores[current_pos] + 1
            
            if temp_g_score < self.g_scores[n_pos]:
                self.came_from[n_pos] = current_pos
                self.g_scores[n_pos] = temp_g_score
                f_score = temp_g_score + self.get_heuristic(n_pos, self.goal_pos)
                if n_pos not in self.open_set_tracker:
                    self.count += 1
                    self.frontier.put((f_score, self.count, n_pos))
                    self.open_set_tracker.add(n_pos)
        self.metrics_text.set(f"Status: Searching...\nNodes Visited: {self.nodes_visited}\nPath Length: 0")
        self.draw_grid()
        self.root.after(20, self.a_star_step)

    def search_failed(self):
        self.searching = False
        self.metrics_text.set(f"Status: No Path Found!\nNodes Visited: {self.nodes_visited}\nPath Length: 0")
        messagebox.showinfo("No Path", "Could not find a path to the goal!")

    def simulate_dynamic_obstacles(self, path):
        if not self.dynamic_mode.get() or self.searching:
            return
        r, c = random.randint(0, self.rows-1), random.randint(0, self.cols-1)
        if self.grid[r][c] not in [WALL, START, END]:
            self.grid[r][c] = WALL
            self.draw_grid()
            if (r, c) in path:
                for (pr, pc) in path:
                    if self.grid[pr][pc] == PATH:
                        self.grid[pr][pc] = EMPTY
                self.start_search()
                return
        self.root.after(1000, lambda: self.simulate_dynamic_obstacles(path))

if __name__ == "__main__":
    root = tk.Tk()
    app = PathfindingGUI(root)
    root.mainloop()