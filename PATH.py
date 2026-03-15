import tkinter as tk
from tkinter import ttk
import heapq
import math
import random
import time

CELL = 25
ROWS = 20
COLS = 20

grid = []
start = None
goal = None

algorithm_type = "astar"
heuristic_type = "manhattan"
speed_delay = 20

# ---------------- COLORS ----------------

BG = "#0a0f1a"          # Dark background
PANEL = "#1b263b"       # Sidebar
BTN = "#34495e"          # Buttons
BTN_HOVER = "#4b6584"    # Hover effect
GRID_BASE = "#1e2a44"    # Grid default
GRID_LINES = "#3a4a6b"   # Grid lines

START_COLOR = "#00ff9d"  # Bright green
GOAL_COLOR = "#ff4d4d"   # Bright red
WALL_COLOR = "#0f141e"   # Dark walls
VISITED_COLOR = "#5dade2"  # Bright blue
PATH_COLOR = "#f7dc6f"   # Yellow/gold

TEXT = "#ecf0f1"
SUBTEXT = "#95a5a6"

# ---------------- GRID ----------------

def create_grid():
    global grid
    grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]


def draw():
    canvas.delete("all")
    for r in range(ROWS):
        for c in range(COLS):
            color = GRID_BASE
            if (r, c) == start:
                color = START_COLOR
            elif (r, c) == goal:
                color = GOAL_COLOR
            elif grid[r][c] == 1:
                color = WALL_COLOR
            elif grid[r][c] == 2:
                color = VISITED_COLOR
            elif grid[r][c] == 3:
                color = PATH_COLOR

            canvas.create_rectangle(
                c * CELL, r * CELL,
                (c + 1) * CELL, (r + 1) * CELL,
                fill=color, outline=GRID_LINES
            )


def click(event):
    global start, goal
    r = event.y // CELL
    c = event.x // CELL
    if r >= ROWS or c >= COLS:
        return

    if not start:
        start = (r, c)
    elif not goal:
        goal = (r, c)
    else:
        if (r, c) != start and (r, c) != goal:
            grid[r][c] = 1 - grid[r][c]

    draw()


def clear():
    global start, goal
    start = None
    goal = None
    create_grid()
    metrics.set("Nodes: 0 | Cost: 0 | Time: 0 ms")
    draw()

# ---------------- HEURISTIC ----------------

def heuristic(a, b):
    if heuristic_type == "manhattan":
        return abs(a[0]-b[0]) + abs(a[1]-b[1])
    else:
        return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)

# ---------------- NEIGHBORS ----------------

def neighbors(node):
    r, c = node
    moves = [(1,0),(-1,0),(0,1),(0,-1)]
    result = []
    for dr,dc in moves:
        nr = r + dr
        nc = c + dc
        if 0 <= nr < ROWS and 0 <= nc < COLS:
            if grid[nr][nc] != 1:
                result.append((nr,nc))
    return result

# ---------------- SEARCH ----------------

def search():
    if not start or not goal:
        return

    frontier = []
    heapq.heappush(frontier,(0,start))
    g = {start:0}
    parent = {}
    visited = set()
    start_time = time.time()

    while frontier:
        _,current = heapq.heappop(frontier)
        if current in visited:
            continue
        visited.add(current)
        if current == goal:
            end_time = time.time()
            path = reconstruct(parent)
            for node in path:
                if node != start and node != goal:
                    grid[node[0]][node[1]] = 3
                    draw()
                    root.update()
                    root.after(speed_delay)
            total_time = (end_time-start_time)*1000
            metrics.set(f"Nodes: {len(visited)} | Cost: {len(path)} | Time: {round(total_time,2)} ms")
            return

        if current != start and current != goal:
            grid[current[0]][current[1]] = 2

        for nxt in neighbors(current):
            new_g = g[current] + 1
            if nxt not in g or new_g < g[nxt]:
                g[nxt] = new_g
                h = heuristic(nxt,goal)
                f = h if algorithm_type == "greedy" else new_g + h
                heapq.heappush(frontier,(f,nxt))
                parent[nxt] = current

        draw()
        root.update()
        root.after(speed_delay)

    metrics.set("No Path Found")

def reconstruct(parent):
    path = []
    node = goal
    while node != start:
        path.append(node)
        node = parent[node]
    path.append(start)
    path.reverse()
    return path

# ---------------- RANDOM MAZE ----------------

def random_maze():
    for r in range(ROWS):
        for c in range(COLS):
            grid[r][c] = 1 if random.random() < 0.3 else 0
    if start: grid[start[0]][start[1]] = 0
    if goal: grid[goal[0]][goal[1]] = 0
    draw()

# ---------------- CONTROLS ----------------

def set_algorithm(value):
    global algorithm_type
    algorithm_type = value

def set_heuristic(value):
    global heuristic_type
    heuristic_type = value

def set_speed(value):
    global speed_delay
    speed_delay = int(value)

# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("AI Pathfinding Visualizer")
root.configure(bg=BG)

# STYLE
style = ttk.Style()
style.theme_use("clam")
style.configure("TCombobox", fieldbackground=BTN, background=BTN, foreground="white")

# ---------------- SIDEBAR ----------------

sidebar = tk.Frame(root,bg=PANEL,width=220)
sidebar.pack(side=tk.LEFT,fill=tk.Y)

title = tk.Label(sidebar, text="AI PATHFINDER", bg=PANEL, fg="white",
                 font=("Segoe UI",18,"bold"))
title.pack(pady=20)

def button(text,cmd):
    b = tk.Button(
        sidebar,
        text=text,
        command=cmd,
        bg=BTN,
        fg="white",
        relief="flat",
        activebackground=BTN_HOVER,
        font=("Segoe UI",11,"bold"),
        padx=10,
        pady=6
    )
    b.pack(pady=5,fill=tk.X,padx=15)

button("Run Search",search)
button("Clear Grid",clear)
button("Random Maze",random_maze)

tk.Label(sidebar,text="Algorithm",bg=PANEL,fg=TEXT).pack(pady=(20,5))
algo_menu = ttk.Combobox(sidebar, values=["astar","greedy"], state="readonly")
algo_menu.set("astar")
algo_menu.pack(padx=15,fill=tk.X)
algo_menu.bind("<<ComboboxSelected>>", lambda e:set_algorithm(algo_menu.get()))

tk.Label(sidebar,text="Heuristic",bg=PANEL,fg=TEXT).pack(pady=(20,5))
heur_menu = ttk.Combobox(sidebar, values=["manhattan","euclidean"], state="readonly")
heur_menu.set("manhattan")
heur_menu.pack(padx=15,fill=tk.X)
heur_menu.bind("<<ComboboxSelected>>", lambda e:set_heuristic(heur_menu.get()))

tk.Label(sidebar,text="Speed",bg=PANEL,fg=TEXT).pack(pady=(20,5))
speed_slider = tk.Scale(sidebar, from_=1, to=100, orient=tk.HORIZONTAL, command=set_speed,
                        bg=PANEL, fg="white", highlightthickness=0)
speed_slider.set(20)
speed_slider.pack(fill=tk.X,padx=15)

metrics = tk.StringVar()
metrics.set("Nodes: 0 | Cost: 0 | Time: 0 ms")
metrics_label = tk.Label(sidebar,textvariable=metrics,bg=PANEL,fg=SUBTEXT,font=("Segoe UI",10))
metrics_label.pack(pady=30)

# ---------------- CANVAS ----------------

canvas = tk.Canvas(root, width=COLS*CELL, height=ROWS*CELL, bg=BG, highlightthickness=0)
canvas.pack(side=tk.RIGHT,padx=10,pady=10)
canvas.bind("<Button-1>",click)

create_grid()
draw()
root.mainloop()
