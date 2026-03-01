# Dynamic Pathfinding

This is a highly simplified, beginner-friendly Python implementation of a Dynamic Pathfinding Agent. It uses **Tkinter** for the user interface and **Matplotlib** to draw the grid visually. 

The goal of this project is to demonstrate **A* (A-Star) Search** and **Greedy Best-First Search** algorithms navigating a 20x20 grid, avoiding obstacles to find the shortest path from a Start Node to a Goal Node.

## Features Built for Beginners
- No complex Object-Oriented Programming (OOP) classes for nodes. The map is just a simple list of numbers (a 2-dimensional array).
- Plain-English comments explaining the logic step-by-step.
- Visual execution so you can watch the algorithms search the grid in real-time.
- Supports Manhattan and Euclidean distance heuristics.
- **Dynamic Mode**: Watch randomly generated walls drop into the maze while finding a path! If a wall blocks the path, the agent calculates a new route automatically.

## Requirements
You need python installed, along with two visualization libraries.
You can install them via terminal:
```bash
pip install matplotlib numpy
```

## How to Run
Simply execute the single Python file:
```bash
python main.py
```

## How to Use the Grid
1. **Left-Click** anywhere on the grid to place your **Start Node** (Blue).
2. **Left-Click** again to place the **Goal Node** (Red).
3. **Left-Click and Drag** to draw custom **Walls** (Black blocks).
4. Made a mistake? **Right-Click** and drag to erase walls, or right-click the Start/End nodes to delete them.
5. Select your Algorithm and press **Find Path!**

## Interpreting Colors
* **White:** Empty Space
* **Black:** Wall / Obstacle
* **Blue:** Start Point
* **Red:** Goal Point
* **Yellow/Light Blue:** Currently searching (Frontier and Visited nodes)
* **Green:** Final Path Found!
