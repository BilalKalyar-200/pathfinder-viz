# pathfinder-viz

An interactive pathfinding visualizer built with Python and Tkinter. Draw walls, place start/goal points, and watch A* or Greedy Best-First Search find the shortest path in real time — with optional dynamic obstacle spawning mid-traversal.

No external dependencies required. Runs on any machine with Python 3.

---

## Features

- **Two algorithms** — A* Search and Greedy Best-First Search (GBFS)
- **Two heuristics** — Manhattan distance and Euclidean distance
- **Interactive map editor** — draw and erase walls, reposition start and goal by clicking
- **Live agent animation** — watch the agent walk the found path step by step
- **Dynamic mode** — obstacles randomly spawn mid-run, triggering automatic re-planning
- **Randomize** — generates a random 30% wall density map instantly
- **Resizable grid** — set any grid size from 5×5 up to 50×70
- **Metrics panel** — shows nodes visited, path cost, and search time
- **Color-coded visualization** — frontier, visited, path, agent, start, and goal all clearly distinguished

---

## Getting Started

**Requirements:** Python 3.x (no pip installs needed)

```bash
git clone https://github.com/yourname/pathfinder-viz.git
cd pathfinder-viz
python pathfinding_agent.py
```

---

## How to Use

**Drawing**
- Select a draw mode from the panel: `Wall`, `Start`, or `Goal`
- Left-click or drag on the grid to place/remove walls, or reposition start and goal

**Running**
- Click **▶ Run Pathfinder** to start the search and animate the agent
- Click **■ Halt** to stop the agent at any point
- Click **✕ Clear** to wipe the grid and start fresh
- Click **⟳ Randomize** to generate a random wall layout

**Dynamic Mode**
- Toggle **⚡ Live Mode** to enable random obstacle spawning while the agent is moving
- If an obstacle lands on the current path, the agent automatically re-plans from its current position

**Grid Size**
- Click **⇄ Grid Size** and enter dimensions in `ROWSxCOLS` format (e.g. `20x30`)

---

## Algorithms

| Algorithm | Strategy | Optimal? |
|---|---|---|
| A* | Cost + heuristic (g + h) | Yes |
| GBFS | Heuristic only (h) | No, but faster |

| Heuristic | Formula | Best for |
|---|---|---|
| Manhattan | \|Δrow\| + \|Δcol\| | Grid movement |
| Euclidean | √(Δrow² + Δcol²) | Free movement |

---

## Color Legend

| Color | Meaning |
|---|---|
| 🟡 Bright yellow | Start |
| 🟠 Orange | Goal |
| ⬜ White | Agent |
| 🟡 Light yellow | Path |
| 🟡 Pale yellow | Frontier |
| 🟤 Dark yellow | Visited |
| ⬛ Dark gray | Wall |

---

## License

MIT
