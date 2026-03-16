# transport.py

import copy
from collections import deque

class TransportProblem:
    def __init__(self, filename=None, data=None):
        self.n = 0
        self.m = 0
        self.costs = []
        self.supply = []
        self.demand = []
        self.transport_matrix = []
        self.is_basic = []

        if filename:
            self.load_from_file(filename)
        elif data:
            self.load_from_data(data)

    def load_from_data(self, data):
        self.n, self.m, self.costs, self.supply, self.demand = data
        self.transport_matrix = [[0]*self.m for _ in range(self.n)]
        self.is_basic = [[False]*self.m for _ in range(self.n)]

    def load_from_file(self, filename):
        try:
            with open(filename, 'r') as f:
                lines = [l.strip() for l in f if l.strip()]

            self.n = int(lines[0])
            self.m = int(lines[1])
            self.costs = []
            self.supply = []

            idx = 2
            for i in range(self.n):
                row_costs = []
                for j in range(self.m):
                    row_costs.append(int(lines[idx])); idx += 1
                self.costs.append(row_costs)
                self.supply.append(int(lines[idx])); idx += 1

            remaining = []
            for k in range(idx, len(lines)):
                remaining.extend([int(x) for x in lines[k].split()])
            self.demand = remaining[:self.m]

            self.transport_matrix = [[0]*self.m for _ in range(self.n)]
            self.is_basic = [[False]*self.m for _ in range(self.n)]
            
        except Exception as e:
            print(f"Erreur lecture fichier : {e}")

    def display_matrix(self, matrix, title="Tableau", show_costs=False, silent=False):
        if silent: return
        if self.n > 20: 
            print(f"--- {title} (Matrice trop grande pour affichage {self.n}x{self.m}) ---")
            return

        print(f"\n--- {title} ---")
        col_headers = "      " + "".join([f" C{j+1:<4}" for j in range(self.m)])
        if show_costs: col_headers += " | Prov"
        print(col_headers)
        print("-" * len(col_headers))

        total_z = 0
        for i in range(self.n):
            row_str = f" P{i+1:<3} |"
            for j in range(self.m):
                val = matrix[i][j]
                if matrix == self.transport_matrix:
                    if self.is_basic[i][j]:
                        txt = f"{val}"
                        total_z += val * self.costs[i][j]
                    else:
                        txt = "."
                else:
                    txt = f"{val}"
                row_str += f"{txt:^5}"
            if show_costs:
                row_str += f" | {self.supply[i]}"
            print(row_str)
        if show_costs and matrix == self.transport_matrix:
            print(f"Coût Total Z = {total_z}")

    def solve_north_west(self, silent=False):
        supply = list(self.supply)
        demand = list(self.demand)
        self.transport_matrix = [[0] * self.m for _ in range(self.n)]
        self.is_basic = [[False] * self.m for _ in range(self.n)]

        i, j = 0, 0
        while i < self.n and j < self.m:
            qty = min(supply[i], demand[j])
            self.transport_matrix[i][j] = qty
            self.is_basic[i][j] = True
            supply[i] -= qty
            demand[j] -= qty

            if supply[i] == 0 and demand[j] == 0:
                if j + 1 < self.m:
                    self.is_basic[i][j+1] = True
                    self.transport_matrix[i][j+1] = 0
                elif i + 1 < self.n:
                    self.is_basic[i+1][j] = True
                    self.transport_matrix[i+1][j] = 0
                i += 1; j += 1
            elif supply[i] == 0:
                i += 1
            else:
                j += 1
        self.display_matrix(self.transport_matrix, "Initiale Nord-Ouest", True, silent)

    def solve_balas_hammer(self, silent=False):
        supply = list(self.supply)
        demand = list(self.demand)
        self.transport_matrix = [[0]*self.m for _ in range(self.n)]
        self.is_basic = [[False]*self.m for _ in range(self.n)]
        
        rows_active = set(range(self.n))
        cols_active = set(range(self.m))
        
        sorted_rows = [sorted([(self.costs[i][j], j) for j in range(self.m)]) for i in range(self.n)]
        sorted_cols = [sorted([(self.costs[i][j], i) for i in range(self.n)]) for j in range(self.m)]

        while rows_active and cols_active:
            best_diff = -1
            move = None

            for r in list(rows_active):
                valid = [x for x in sorted_rows[r] if x[1] in cols_active]
                if not valid: 
                    rows_active.remove(r)
                    continue
                
                diff = valid[0][0]
                if len(valid) > 1: diff = valid[1][0] - valid[0][0]
                
                if diff > best_diff:
                    best_diff = diff
                    move = ('R', r, valid[0][1])
            
            for c in list(cols_active):
                valid = [x for x in sorted_cols[c] if x[1] in rows_active]
                if not valid:
                    cols_active.remove(c)
                    continue

                diff = valid[0][0]
                if len(valid) > 1: diff = valid[1][0] - valid[0][0]
                
                if diff > best_diff:
                    best_diff = diff
                    move = ('C', valid[0][1], c)

            if move is None: break

            if move[0] == 'R': r, c = move[1], move[2]
            else: r, c = move[1], move[2]

            qty = min(supply[r], demand[c])
            self.transport_matrix[r][c] = qty
            self.is_basic[r][c] = True
            supply[r] -= qty
            demand[c] -= qty

            if supply[r] == 0: rows_active.discard(r)
            if demand[c] == 0: cols_active.discard(c)

        self.display_matrix(self.transport_matrix, "Initiale Balas-Hammer", True, silent)

    def find_cycle_bfs(self, start_pos):
        """BFS Optimisé avec Adjacency List locale."""
        start_r, start_c = start_pos
        
        row_nodes = {i: [] for i in range(self.n)}
        col_nodes = {j: [] for j in range(self.m)}
        
        for i in range(self.n):
            for j in range(self.m):
                if self.is_basic[i][j] or (i == start_r and j == start_c):
                    row_nodes[i].append(j)
                    col_nodes[j].append(i)

        queue = deque([ ((start_r, start_c), [(start_r, start_c)], -1) ])
        
        visited_states = set() 

        while queue:
            (curr_r, curr_c), path, last_dir = queue.popleft()

            if (curr_r, curr_c) == (start_r, start_c) and len(path) > 3:
                return path

            if last_dir != 1:
                possible_rows = col_nodes[curr_c]
                for next_r in possible_rows:
                    if next_r != curr_r:
                        if (next_r, curr_c) == (start_r, start_c) and len(path) > 2:
                            return path + [(next_r, curr_c)]
                        
                        if (next_r, curr_c) not in path:
                            state = (next_r, curr_c, 1)
                            if state not in visited_states:
                                visited_states.add(state)
                                queue.append(((next_r, curr_c), path + [(next_r, curr_c)], 1))

            if last_dir != 0:
                possible_cols = row_nodes[curr_r]
                for next_c in possible_cols:
                    if next_c != curr_c:
                        if (curr_r, next_c) == (start_r, start_c) and len(path) > 2:
                            return path + [(curr_r, next_c)]
                        
                        if (curr_r, next_c) not in path:
                            state = (curr_r, next_c, 0)
                            if state not in visited_states:
                                visited_states.add(state)
                                queue.append(((curr_r, next_c), path + [(curr_r, next_c)], 0))
        return None

    def calculate_potentials(self):
        """Calcul des potentiels u et v par propagation (O(N+M))."""
        u = [None] * self.n
        v = [None] * self.m
        
        u[0] = 0
        queue = deque(['r0'])
        
        adj_r = {i: [] for i in range(self.n)}
        adj_c = {j: [] for j in range(self.m)}
        for i in range(self.n):
            for j in range(self.m):
                if self.is_basic[i][j]:
                    adj_r[i].append(j)
                    adj_c[j].append(i)

        while queue:
            curr = queue.popleft()
            type_ = curr[0]
            idx = int(curr[1:])
            
            if type_ == 'r':
                for j in adj_r[idx]:
                    if v[j] is None:
                        v[j] = self.costs[idx][j] - u[idx]
                        queue.append(f'c{j}')
            else:
                for i in adj_c[idx]:
                    if u[i] is None:
                        u[i] = self.costs[i][idx] - v[idx]
                        queue.append(f'r{i}')
                        
        u = [x if x is not None else 0 for x in u]
        v = [x if x is not None else 0 for x in v]
        return u, v

    def optimize_stepping_stone(self, silent=False):
        if not silent: print("\n=== Marche-Pied (Optimisé) ===")
        
        MAX_ITER = 2000
        step = 0
        
        while step < MAX_ITER:
            step += 1

            u, v = self.calculate_potentials()

            best_delta = 0
            entering = None
            
            for i in range(self.n):
                for j in range(self.m):
                    if not self.is_basic[i][j]:
                        d = self.costs[i][j] - (u[i] + v[j])
                        if d < best_delta:
                            best_delta = d
                            entering = (i, j)

            if best_delta >= -1e-9 or entering is None:
                if not silent: print(f"Optimale atteinte en {step} itérations.")
                break

            self.is_basic[entering[0]][entering[1]] = True
            cycle = self.find_cycle_bfs(entering)
            
            if not cycle:
                self.is_basic[entering[0]][entering[1]] = False
                break

            minus_cells = []
            for k in range(1, len(cycle)-1, 2):
                r, c = cycle[k]
                minus_cells.append((self.transport_matrix[r][c], r, c))
            
            theta, out_r, out_c = min(minus_cells, key=lambda x: x[0])

            for k, (r, c) in enumerate(cycle[:-1]):
                if k % 2 == 0:
                    self.transport_matrix[r][c] += theta
                else:
                    self.transport_matrix[r][c] -= theta


            removed = False
            for k in range(1, len(cycle)-1, 2):
                r, c = cycle[k]
                if self.transport_matrix[r][c] == 0 and not removed:
                    self.is_basic[r][c] = False
                    removed = True
            
            if not removed and theta == 0:
                 self.is_basic[entering[0]][entering[1]] = False