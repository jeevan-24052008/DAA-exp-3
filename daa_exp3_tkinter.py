"""DAA Experiment 3: Prim's and Kruskal's MST visualizer."""

import heapq
import math
import tkinter as tk
from tkinter import messagebox, ttk


class UnionFind:
    def __init__(self, size):
        self.parent = list(range(size))
        self.rank = [0] * size

    def find(self, node):
        if self.parent[node] != node:
            self.parent[node] = self.find(self.parent[node])
        return self.parent[node]

    def union(self, first, second):
        first_root, second_root = self.find(first), self.find(second)
        if first_root == second_root:
            return False
        if self.rank[first_root] < self.rank[second_root]:
            first_root, second_root = second_root, first_root
        self.parent[second_root] = first_root
        if self.rank[first_root] == self.rank[second_root]:
            self.rank[first_root] += 1
        return True


def kruskal(node_count, edges):
    tree, cost, groups = [], 0, UnionFind(node_count)
    for weight, first, second in sorted(edges):
        if groups.union(first, second):
            tree.append((first, second, weight))
            cost += weight
    return tree, cost


def prim(node_count, edges, start=0):
    adjacency = {node: [] for node in range(node_count)}
    for weight, first, second in edges:
        adjacency[first].append((second, weight))
        adjacency[second].append((first, weight))
    visited, queue, tree, cost = set(), [(0, start, -1)], [], 0
    while queue:
        weight, node, parent = heapq.heappop(queue)
        if node in visited:
            continue
        visited.add(node)
        if parent != -1:
            tree.append((parent, node, weight))
            cost += weight
        for neighbor, edge_weight in adjacency[node]:
            if neighbor not in visited:
                heapq.heappush(queue, (edge_weight, neighbor, node))
    return tree, cost


class MSTApp(tk.Tk):
    SAMPLE_EDGES = "0,1,7\n0,3,5\n1,2,8\n1,3,9\n1,4,7\n2,4,5\n3,4,15\n3,5,6\n4,5,8\n4,6,9\n5,6,11"

    def __init__(self):
        super().__init__()
        self.title("Minimum Spanning Tree Visualizer")
        self.geometry("1030x650")
        self.minsize(900, 570)
        self.current_edges = []
        self.current_tree = []
        self.node_count = 0

        outer = ttk.Frame(self, padding=16)
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.columnconfigure(1, weight=2)
        outer.rowconfigure(3, weight=1)
        ttk.Label(outer, text="Minimum Spanning Tree: Prim's and Kruskal's", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        ttk.Label(outer, text="Number of vertices (0 to n−1):").grid(row=1, column=0, sticky="w")
        self.nodes = ttk.Entry(outer, width=12)
        self.nodes.grid(row=1, column=0, sticky="e")
        self.nodes.insert(0, "7")
        ttk.Label(outer, text="Edges — one per line: vertex1, vertex2, weight").grid(row=2, column=0, sticky="w", pady=(12, 2))
        self.edges_input = tk.Text(outer, width=34, height=15, font=("Consolas", 10))
        self.edges_input.grid(row=3, column=0, sticky="nsew")
        self.edges_input.insert("1.0", self.SAMPLE_EDGES)
        controls = ttk.Frame(outer)
        controls.grid(row=4, column=0, sticky="w", pady=10)
        ttk.Button(controls, text="Run Kruskal", command=lambda: self.run("kruskal")).pack(side="left", padx=(0, 7))
        ttk.Button(controls, text="Run Prim", command=lambda: self.run("prim")).pack(side="left", padx=(0, 7))
        ttk.Button(controls, text="Run Both", command=self.run_both).pack(side="left")

        right = ttk.Frame(outer)
        right.grid(row=1, column=1, rowspan=4, sticky="nsew", padx=(18, 0))
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        self.result = ttk.Label(right, text="Run an algorithm to view its minimum spanning tree.", justify="left", font=("Consolas", 10))
        self.result.grid(row=0, column=0, sticky="w", pady=(0, 7))
        self.canvas = tk.Canvas(right, background="white", highlightthickness=1, highlightbackground="#b8b8b8")
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", lambda event: self.draw_graph())

    def parse_graph(self):
        try:
            node_count = int(self.nodes.get())
            if node_count < 2:
                raise ValueError("Use at least two vertices.")
            edges = []
            for line_number, line in enumerate(self.edges_input.get("1.0", "end-1c").splitlines(), 1):
                if not line.strip():
                    continue
                first, second, weight = map(int, line.split(","))
                if not (0 <= first < node_count and 0 <= second < node_count) or first == second:
                    raise ValueError(f"Invalid vertices on line {line_number}.")
                edges.append((weight, first, second))
            if not edges:
                raise ValueError("Enter at least one edge.")
            return node_count, edges
        except ValueError as error:
            if str(error).startswith("invalid literal") or "not enough values" in str(error):
                raise ValueError("Each edge must have exactly: vertex1, vertex2, weight")
            raise

    def run(self, method):
        try:
            self.node_count, self.current_edges = self.parse_graph()
        except ValueError as error:
            messagebox.showerror("Invalid graph", str(error))
            return
        self.current_tree, cost = (kruskal if method == "kruskal" else prim)(self.node_count, self.current_edges)
        title = "Kruskal's" if method == "kruskal" else "Prim's"
        status = "Minimum spanning tree" if len(self.current_tree) == self.node_count - 1 else "Minimum spanning forest (graph is disconnected)"
        edge_text = ", ".join(f"({u}–{v}: {w})" for u, v, w in self.current_tree)
        self.result.configure(text=f"{title} algorithm — {status}\nEdges: {edge_text}\nTotal cost: {cost}")
        self.draw_graph()

    def run_both(self):
        try:
            self.node_count, self.current_edges = self.parse_graph()
        except ValueError as error:
            messagebox.showerror("Invalid graph", str(error))
            return
        kruskal_tree, kruskal_cost = kruskal(self.node_count, self.current_edges)
        prim_tree, prim_cost = prim(self.node_count, self.current_edges)
        self.current_tree = kruskal_tree
        self.result.configure(text=f"Kruskal: cost {kruskal_cost}, edges {[(u, v, w) for u, v, w in kruskal_tree]}\nPrim:      cost {prim_cost}, edges {[(u, v, w) for u, v, w in prim_tree]}\nDrawing Kruskal's tree in blue.")
        self.draw_graph()

    def draw_graph(self):
        self.canvas.delete("all")
        if not self.node_count:
            return
        width, height = max(self.canvas.winfo_width(), 300), max(self.canvas.winfo_height(), 300)
        radius = min(width, height) * 0.36
        center_x, center_y = width / 2, height / 2
        positions = {node: (center_x + radius * math.cos(2 * math.pi * node / self.node_count - math.pi / 2), center_y + radius * math.sin(2 * math.pi * node / self.node_count - math.pi / 2)) for node in range(self.node_count)}
        tree_edges = {frozenset((u, v)) for u, v, _ in self.current_tree}
        for weight, first, second in self.current_edges:
            x1, y1 = positions[first]; x2, y2 = positions[second]
            in_tree = frozenset((first, second)) in tree_edges
            self.canvas.create_line(x1, y1, x2, y2, fill="#1677c8" if in_tree else "#a0a0a0", width=3 if in_tree else 1)
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(weight), fill="#9a3c00", font=("Segoe UI", 9, "bold"))
        for node, (x, y) in positions.items():
            self.canvas.create_oval(x - 17, y - 17, x + 17, y + 17, fill="#e9f4ff", outline="#1677c8", width=2)
            self.canvas.create_text(x, y, text=str(node), font=("Segoe UI", 10, "bold"))


if __name__ == "__main__":
    MSTApp().mainloop()
