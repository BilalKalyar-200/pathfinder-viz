from collections import defaultdict
from tkinter import simpledialog, messagebox
import heapq, math, random, time
import tkinter as tk

C = {
    'bg':'#0e0e0e','panel':'#141414','empty':'#1a1a1a','wall':'#2e2e2e','start':'#ffd000','goal':'#ff8c00',
    'frontier':'#ffe566','visited':'#4a3d00','path':'#ffec80','agent':'#ffffff','grid':'#222222','text':'#f0e6c0',
    'accent':'#ffc400','btn':'#1e1e1e','btn_act':'#4a3a00',
}
def euclidean(a, b):  return math.hypot(a[0]-b[0], a[1]-b[1])
def manhattan(a, b):  return abs(a[0]-b[0]) + abs(a[1]-b[1])
DIRECTIONS = ((-1,0),(1,0),(0,-1),(0,1))


def reconstruct_path(came_from, node):
    path = []
    while node in came_from:
        path.append(node)
        node = came_from[node]
    return [node, *reversed(path)]

def get_neighbors(row, col, num_rows, num_cols, walls):
    for delta_row, delta_col in DIRECTIONS:
        next_row, next_col = row + delta_row, col + delta_col
        if 0 <= next_row < num_rows and 0 <= next_col < num_cols and (next_row, next_col) not in walls:
            yield next_row, next_col

def gbfs(start, goal, num_rows, num_cols, walls, heuristic_fn):
    open_set  = [(heuristic_fn(start, goal), start)]
    came_from = {}
    seen      = {start}
    frontier  = {start}
    visited   = []

    while open_set:
        _, current = heapq.heappop(open_set)
        frontier.discard(current)

        if current == goal:
            return reconstruct_path(came_from, current), visited, list(frontier)

        visited.append(current)
        for neighbor in get_neighbors(*current, num_rows, num_cols, walls):
            if neighbor not in seen:
                came_from[neighbor] = current
                seen.add(neighbor)
                heapq.heappush(open_set, (heuristic_fn(neighbor, goal), neighbor))
                frontier.add(neighbor)

    return None, visited, []
def astar(start, goal, num_rows, num_cols, walls, heuristic_fn):
    g_cost     = {start: 0}
    open_set   = [(heuristic_fn(start, goal), 0, start)]
    came_from  = {}
    visited    = []
    frontier   = {start}

    while open_set:
        _, current_cost, current = heapq.heappop(open_set)
        frontier.discard(current)

        if current == goal:
            return reconstruct_path(came_from, current), visited, list(frontier)

        visited.append(current)
        for neighbor in get_neighbors(*current, num_rows, num_cols, walls):
            new_cost = current_cost + 1
            if new_cost < g_cost.get(neighbor, float('inf')):
                came_from[neighbor] = current
                g_cost[neighbor]    = new_cost
                heapq.heappush(open_set, (new_cost + heuristic_fn(neighbor, goal), new_cost, neighbor))
                frontier.add(neighbor)

    return None, visited, []

class App:
    CELL = 24

    def __init__(self, root):
        self.root = root
        root.title("Pathfinding Agent")
        root.configure(bg=C['bg'])

        # Grid
        self.rows, self.cols = 20, 30
        self.walls = set()
        self.start = (0, 0)
        self.goal  = (self.rows-1, self.cols-1)

        # Controls
        self.algo      = tk.StringVar(value='astar')
        self.heur      = tk.StringVar(value='manhattan')
        self.draw_mode = tk.StringVar(value='wall')
        self.dynamic   = False

        # Agent state
        self.path      = []
        self.visited   = []
        self.frontier  = []
        self.agent_pos = None
        self.path_idx  = 0
        self.running   = False

        # Display sets
        self._path_set     = set()
        self._visited_set  = set()
        self._frontier_set = set()

        # Metrics
        self.nodes_var  = tk.StringVar(value='0')
        self.cost_var   = tk.StringVar(value='0')
        self.time_var   = tk.StringVar(value='0.00 ms')
        self.status_var = tk.StringVar(value='Draw walls then click ▶ Start Search')

        self._build_ui()


    def _build_ui(self):
        # Top: status bar
        status_bar = tk.Frame(self.root, bg='#090b14', height=26)
        status_bar.pack(side='top', fill='x')
        status_bar.pack_propagate(False)
        tk.Label(status_bar, textvariable=self.status_var,
                 bg='#090b14', fg=C['accent'],
                 font=('Consolas', 10), anchor='w', padx=8).pack(fill='x')

        # Right panel
        self.panel = tk.Frame(self.root, bg=C['panel'], width=245)
        self.panel.pack(side='right', fill='y')
        self.panel.pack_propagate(False)
        self._build_panel()

        # Left: canvas
        self.canvas_frame = tk.Frame(self.root, bg=C['bg'])
        self.canvas_frame.pack(side='left', fill='both', expand=True, padx=8, pady=8)

        legend_frame = tk.Frame(self.canvas_frame, bg=C['panel'])
        legend_frame.place(x=12, y=12)
        for name, color in [('Frontier', C['frontier']), ('Visited', C['visited']),
                             ('Path',     C['path']),     ('Agent',   C['agent']),
                             ('Start',    C['start']),    ('Goal',    C['goal']),
                             ('Wall',     C['wall'])]:
            row = tk.Frame(legend_frame, bg=C['panel'])
            row.pack(fill='x', padx=6, pady=1)
            tk.Label(row, text='■', fg=color, bg=C['panel'], font=('Consolas', 11)).pack(side='left')
            tk.Label(row, text=name, fg=C['text'], bg=C['panel'], font=('Consolas', 9)).pack(side='left', padx=3)
        self._make_canvas()

    def _build_panel(self):
        p = self.panel

        _lbl  = {'bg': C['panel'], 'font': ('Consolas', 10)}
        _btn  = {'bg': C['btn'], 'fg': C['text'], 'font': ('Consolas', 10, 'bold'),
                'activebackground': C['btn_act'], 'activeforeground': 'white',
                'relief': 'flat', 'bd': 0, 'cursor': 'hand2'}

        def sep():
            tk.Frame(p, bg='#1e2440', height=1).pack(fill='x', padx=8, pady=4)

        def head(txt):
            tk.Label(p, text=txt, fg=C['accent'], anchor='w', padx=12,
                    **{**_lbl, 'font': ('Consolas', 10, 'bold')}).pack(fill='x', pady=(10,2))

        def radio_group(var, options):
            f = tk.Frame(p, bg=C['panel'])
            f.pack(fill='x', padx=8, pady=2)
            for label, val in options:
                tk.Radiobutton(f, text=label, variable=var, value=val,
                            selectcolor=C['btn_act'], indicatoron=0,
                            padx=6, pady=5,
                            **_btn).pack(side='left', expand=True, fill='x', padx=2)

        def action_btn(txt, cmd, color=None):
            tk.Button(p, text=txt, command=cmd, padx=6, pady=7,
                    **{**_btn, 'bg': color or C['btn']}).pack(fill='x', padx=10, pady=2)

        def metric_row(label, var):
            f = tk.Frame(p, bg=C['panel'])
            f.pack(fill='x', padx=12, pady=1)
            tk.Label(f, text=label+':', fg='#7a8aaa', anchor='w', **_lbl).pack(side='left')
            tk.Label(f, textvariable=var, fg=C['text'], anchor='e',
                    **{**_lbl, 'font': ('Consolas', 10, 'bold')}).pack(side='right')

        # Title
        tk.Label(p, text='PATH AGENT', bg=C['panel'], fg=C['accent'],
                 font=('Consolas', 14, 'bold'), pady=10).pack()
        sep()
        head('HEURISTIC')
        radio_group(self.heur, [('Manhattan', 'manhattan'), ('Euclidean', 'euclidean')])

        head('ALGORITHM')
        radio_group(self.algo, [('A* Search', 'astar'), ('GBFS', 'gbfs')])

        head('DRAW MODE')
        radio_group(self.draw_mode, [('Wall', 'wall'), ('Start', 'start'), ('Goal', 'goal')])
        sep()

        head('ACTIONS')
        action_btn('⟳  Randomize',          self.random_map)
        action_btn('▶  Run Pathfinder',      self.start_search, C['btn_act'])
        action_btn('⇄  Grid Size',           self.resize_grid)
        action_btn('✕  Clear',               self.clear_all)
        self.dyn_btn = tk.Button(p, text='⚡ Dynamic: OFF', command=self.toggle_dynamic,
                                padx=6, pady=7, **{**_btn, 'fg': '#8090b0'})
        self.dyn_btn.pack(fill='x', padx=10, pady=2)
        action_btn('■  Halt',                self.stop_search)

        head('METRICS')
        metric_row('Nodes visited', self.nodes_var)
        metric_row('Path cost',     self.cost_var)
        metric_row('Time',          self.time_var)
        sep()

    def _make_canvas(self):
        if hasattr(self, 'canvas'):
            self.canvas.destroy()
        cw = self.cols * self.CELL + 1
        ch = self.rows * self.CELL + 1
        self.canvas = tk.Canvas(self.canvas_frame, width=cw, height=ch,
                                bg=C['bg'], highlightthickness=0,
                                cursor='crosshair')
        self.canvas.pack()
        self.canvas.bind('<Button-1>',  self._on_click)
        self.canvas.bind('<B1-Motion>', self._on_drag)
        self._drag_last = None
        self._draw_grid()

    def _cell_color(self, pos):
        if pos in self.walls:            return C['wall']
        if pos == self.agent_pos:        return C['agent']
        if pos == self.start:            return C['start']
        if pos == self.goal:             return C['goal']
        if pos in self._path_set:        return C['path']
        if pos in self._frontier_set:    return C['frontier']
        if pos in self._visited_set:     return C['visited']
        return C['empty']

    def _draw_grid(self):
        self.canvas.delete('all')
        S = self.CELL
        for r in range(self.rows):
            for c in range(self.cols):
                x0, y0 = c*S+1, r*S+1
                self.canvas.create_rectangle(
                    x0, y0, x0+S-2, y0+S-2,
                    fill=self._cell_color((r,c)), outline='', tags='cell')
        for r in range(self.rows+1):
            self.canvas.create_line(0, r*S, self.cols*S, r*S, fill=C['grid'])
        for c in range(self.cols+1):
            self.canvas.create_line(c*S, 0, c*S, self.rows*S, fill=C['grid'])

    def _update_cell(self, r, c):
        S = self.CELL
        x0, y0 = c*S+1, r*S+1
        self.canvas.create_rectangle(
            x0, y0, x0+S-2, y0+S-2,
            fill=self._cell_color((r,c)), outline='')

    def _cell_from_event(self, e):
        c, r = e.x // self.CELL, e.y // self.CELL
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return (r, c)
        return None

    def _apply_draw(self, pos):
        if pos is None: return
        mode = self.draw_mode.get()
        if mode == 'wall':
            if pos not in (self.start, self.goal):
                if pos in self.walls: self.walls.discard(pos)
                else:                 self.walls.add(pos)
                self._update_cell(*pos)
        elif mode == 'start':
            if pos not in self.walls and pos != self.goal:
                old = self.start; self.start = pos
                self._update_cell(*old); self._update_cell(*pos)
        elif mode == 'goal':
            if pos not in self.walls and pos != self.start:
                old = self.goal; self.goal = pos
                self._update_cell(*old); self._update_cell(*pos)

    def _on_click(self, e):
        pos = self._cell_from_event(e)
        self._drag_last = pos; self._apply_draw(pos)

    def _on_drag(self, e):
        pos = self._cell_from_event(e)
        if pos and pos != self._drag_last:
            self._drag_last = pos; self._apply_draw(pos)

    def start_search(self):
        self.stop_search()
        self._reset_state()
        self._run_search(self.start)

    def _run_search(self, from_pos):
        hfn = manhattan if self.heur.get() == 'manhattan' else euclidean
        fn  = astar     if self.algo.get()  == 'astar'    else gbfs

        t0 = time.perf_counter()
        path, visited, frontier = fn(from_pos, self.goal,
                                     self.rows, self.cols, self.walls, hfn)
        dt = (time.perf_counter() - t0) * 1000

        self.visited   = visited
        self.frontier  = frontier
        self._visited_set  = set(visited)
        self._frontier_set = set(frontier)
        self.nodes_var.set(str(len(visited)))
        self.time_var.set(f'{dt:.2f} ms')

        if path:
            self.path = path
            self._path_set = set(path)
            self.cost_var.set(str(len(path)-1))
            self.agent_pos = from_pos
            self.path_idx  = 0
            self.running   = True
            self.status_var.set(
                f'Path found — {len(path)-1} steps | {len(visited)} nodes | {dt:.1f} ms')
        else:
            self.path = []; self._path_set = set()
            self.running = False
            self.status_var.set('✗ No path found — try clearing some walls')

        self._draw_grid()
        if self.running:
            self.root.after(120, self._step)

    def _step(self):
        if not self.running: return
        if self.path_idx < len(self.path) - 1:
            old = self.agent_pos
            self.path_idx += 1
            self.agent_pos = self.path[self.path_idx]
            self._update_cell(*old)
            self._update_cell(*self.agent_pos)

            if self.dynamic and random.random() < 0.10:
                self._spawn_obstacle()
                return  # _run_search reschedules if needed

            self.root.after(80, self._step)
        else:
            self.running = False
            self.status_var.set('✓ Goal reached!')
            self._update_cell(*self.agent_pos)

    def _spawn_obstacle(self):
        for _ in range(15):
            pos = (random.randint(0, self.rows-1), random.randint(0, self.cols-1))
            if pos not in (self.start, self.goal, self.agent_pos) \
               and pos not in self.walls:
                self.walls.add(pos)
                self._update_cell(*pos)
                if pos in set(self.path[self.path_idx:]):
                    self.status_var.set('⚠ Obstacle on path — re-planning...')
                    self.running = False
                    self.root.after(50, lambda: self._run_search(self.agent_pos))
                else:
                    self.root.after(80, self._step)
                return
        self.root.after(80, self._step)  # no obstacle placed

    def stop_search(self):
        self.running = False

    def _reset_state(self):
        self.path = []; self.visited = []; self.frontier = []
        self.agent_pos = None; self.path_idx = 0; self.running = False
        self._path_set = set(); self._visited_set = set(); self._frontier_set = set()
        self.nodes_var.set('0'); self.cost_var.set('0'); self.time_var.set('0.00 ms')

    def random_map(self):
        self.stop_search()
        self.walls = {
            (r, c)
            for r in range(self.rows) for c in range(self.cols)
            if (r,c) not in (self.start, self.goal) and random.random() < 0.30
        }
        self._reset_state()
        self._draw_grid()
        self.status_var.set('Random map ready — click ▶ Start Search')

    def clear_all(self):
        self.stop_search()
        self.walls = set()
        self._reset_state()
        self._draw_grid()
        self.status_var.set('Cleared')

    def toggle_dynamic(self):
        self.dynamic = not self.dynamic
        if self.dynamic:
            self.dyn_btn.config(text='⚡ Dynamic: ON ', bg='#1a3a1a', fg=C['path'])
        else:
            self.dyn_btn.config(text='⚡ Dynamic: OFF', bg=C['btn'],   fg='#8090b0')

    def resize_grid(self):
        self.stop_search()
        val = simpledialog.askstring(
            'Resize Grid',
            'Enter rows x cols  (e.g. 15x25)\nRange: 5–50 rows, 5–70 cols',
            initialvalue=f'{self.rows}x{self.cols}',
            parent=self.root)
        if not val: return
        try:
            r, c = val.lower().split('x')
            self.rows = max(5, min(int(r), 50))
            self.cols = max(5, min(int(c), 70))
        except Exception:
            messagebox.showerror('Error', 'Use format: 20x30'); return
        self.start = (0, 0)
        self.goal  = (self.rows-1, self.cols-1)
        self.walls = set()
        self._reset_state()
        self._make_canvas()
        self.status_var.set(f'Grid resized to {self.rows}×{self.cols}')


if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()