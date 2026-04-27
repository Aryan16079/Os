import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib as mpl

# Setup CustomTkinter (Premium Dark Theme)
ctk.set_appearance_mode("dark")  
ctk.set_default_color_theme("blue")  

# Global Graph Object
G = nx.DiGraph()

class ResourceAllocationApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("OS Project - Resource Allocation Graph & Deadlock Visualizer")
        self.geometry("1400x800")
        self.minsize(1100, 700)
        
        # Configure Grid Layout
        self.grid_columnconfigure(0, weight=1) # Controls panel
        self.grid_columnconfigure(1, weight=3) # Graph panel
        self.grid_rowconfigure(0, weight=1)

        # Matplotlib Figure embedded prep
        plt.style.use('dark_background')
        self.fig, self.ax = plt.subplots(figsize=(8, 6), facecolor="#111111")
        self.fig.tight_layout(pad=0)
        self.deadlock_cycle = [] # Stores cycle edges if deadlock is found

        # ================= LEFT PANEL (CONTROLS) =================
        self.left_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#212121")
        self.left_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.left_frame.grid_rowconfigure(6, weight=1)

        # Title formatting inside left panel
        self.app_title = ctk.CTkLabel(self.left_frame, text="RAG Visualizer", font=ctk.CTkFont(size=28, weight="bold", family="Helvetica"))
        self.app_title.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")
        self.app_subtitle = ctk.CTkLabel(self.left_frame, text="OS Simulation: Deadlock Detection & Resolution", font=ctk.CTkFont(size=14), text_color="#a4b0be")
        self.app_subtitle.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")

        # --- Card 1: Add Entities ---
        self.entity_frame = ctk.CTkFrame(self.left_frame, corner_radius=10, fg_color="#2b2b2b")
        self.entity_frame.grid(row=2, column=0, padx=20, pady=(0, 15), sticky="ew")
        
        ctk.CTkLabel(self.entity_frame, text="1. Define Entities", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=15, pady=(10, 5))
        
        # Process Input
        p_frame = ctk.CTkFrame(self.entity_frame, fg_color="transparent")
        p_frame.pack(fill="x", padx=10, pady=5)
        self.entry_process = ctk.CTkEntry(p_frame, placeholder_text="Process (e.g. P1)", width=150)
        self.entry_process.pack(side="left", padx=5)
        self.btn_add_p = ctk.CTkButton(p_frame, text="+ Process", width=100, fg_color="#0abde3", hover_color="#0097e6", text_color="black", font=ctk.CTkFont(weight="bold"), command=self.add_process)
        self.btn_add_p.pack(side="left", padx=5)

        # Resource Input
        r_frame = ctk.CTkFrame(self.entity_frame, fg_color="transparent")
        r_frame.pack(fill="x", padx=10, pady=(5, 15))
        self.entry_resource = ctk.CTkEntry(r_frame, placeholder_text="Resource (e.g. R1)", width=150)
        self.entry_resource.pack(side="left", padx=5)
        self.btn_add_r = ctk.CTkButton(r_frame, text="+ Resource", width=100, fg_color="#1dd1a1", hover_color="#10ac84", text_color="black", font=ctk.CTkFont(weight="bold"), command=self.add_resource)
        self.btn_add_r.pack(side="left", padx=5)

        # --- Card 2: Operations ---
        self.ops_frame = ctk.CTkFrame(self.left_frame, corner_radius=10, fg_color="#2b2b2b")
        self.ops_frame.grid(row=3, column=0, padx=20, pady=(0, 15), sticky="ew")
        
        ctk.CTkLabel(self.ops_frame, text="2. Add Graph Edges", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=15, pady=(10, 5))
        
        # Request (Process -> Resource)
        req_frame = ctk.CTkFrame(self.ops_frame, fg_color="transparent")
        req_frame.pack(fill="x", padx=10, pady=5)
        self.entry_req_p = ctk.CTkEntry(req_frame, placeholder_text="Process", width=70)
        self.entry_req_p.pack(side="left", padx=5)
        ctk.CTkLabel(req_frame, text="➔", font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        self.entry_req_r = ctk.CTkEntry(req_frame, placeholder_text="Resource", width=70)
        self.entry_req_r.pack(side="left", padx=5)
        self.btn_req = ctk.CTkButton(req_frame, text="Request", width=80, fg_color="#ff9f43", hover_color="#d35400", text_color="black", font=ctk.CTkFont(weight="bold"), command=self.add_request)
        self.btn_req.pack(side="left", padx=5)

        # Allocate (Resource -> Process)
        alloc_frame = ctk.CTkFrame(self.ops_frame, fg_color="transparent")
        alloc_frame.pack(fill="x", padx=10, pady=(5, 15))
        self.entry_alloc_r = ctk.CTkEntry(alloc_frame, placeholder_text="Resource", width=70)
        self.entry_alloc_r.pack(side="left", padx=5)
        ctk.CTkLabel(alloc_frame, text="➔", font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        self.entry_alloc_p = ctk.CTkEntry(alloc_frame, placeholder_text="Process", width=70)
        self.entry_alloc_p.pack(side="left", padx=5)
        self.btn_alloc = ctk.CTkButton(alloc_frame, text="Allocate", width=80, fg_color="#ff6b6b", hover_color="#c0392b", text_color="white", font=ctk.CTkFont(weight="bold"), command=self.add_allocation)
        self.btn_alloc.pack(side="left", padx=5)
        
        # --- Card 3: Resolve Deadlock ---
        self.delete_frame = ctk.CTkFrame(self.left_frame, corner_radius=10, fg_color="#2b2b2b")
        self.delete_frame.grid(row=4, column=0, padx=20, pady=(0, 15), sticky="ew")
        
        ctk.CTkLabel(self.delete_frame, text="3. Stop Process to Resolve Deadlock", font=ctk.CTkFont(size=14, weight="bold"), text_color="#d1d8e0").pack(anchor="w", padx=15, pady=(10, 5))
        d_frame = ctk.CTkFrame(self.delete_frame, fg_color="transparent")
        d_frame.pack(fill="x", padx=10, pady=(5, 15))
        self.entry_del = ctk.CTkEntry(d_frame, placeholder_text="Node (e.g. P1)", width=150)
        self.entry_del.pack(side="left", padx=5)
        self.btn_del = ctk.CTkButton(d_frame, text="Terminate", width=100, fg_color="#eb3b5a", hover_color="#b71540", font=ctk.CTkFont(weight="bold"), command=self.delete_node)
        self.btn_del.pack(side="left", padx=5)

        # Reset All 
        self.btn_clear = ctk.CTkButton(self.left_frame, text="Clear Graph & Reset System State", fg_color="#57606f", hover_color="#2f3542", font=ctk.CTkFont(weight="bold"), command=self.clear_all)
        self.btn_clear.grid(row=5, column=0, padx=20, pady=10, sticky="ew")
        
        # Log Output (Terminal)
        self.log_textbox = ctk.CTkTextbox(self.left_frame, height=130, fg_color="#0a0a0a", text_color="#00ffcc", font=ctk.CTkFont(family="Consolas", size=12))
        self.log_textbox.grid(row=6, column=0, padx=20, pady=(10, 20), sticky="nsew")
        self.log_textbox.insert("0.0", "System Engine Initialized.\nOS Boot Sequence Complete...\n")
        self.log_textbox.configure(state="disabled")

        # ================= RIGHT PANEL (LIVE GRAPH) =================
        self.right_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#111111")
        self.right_frame.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="nsew")
        self.right_frame.grid_rowconfigure(1, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

        # Graph Header & Status Banner
        self.status_banner = ctk.CTkFrame(self.right_frame, height=70, corner_radius=10, fg_color="#20bf6b")
        self.status_banner.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        self.status_label = ctk.CTkLabel(self.status_banner, text="✅ System State: SAFE (No Cyclic Dependencies)", font=ctk.CTkFont(size=20, weight="bold"), text_color="white")
        self.status_label.pack(pady=20)

        # Explanation logic
        self.note_label = ctk.CTkLabel(self.right_frame, text="Graph Rules: Processes are Circles 🔵. Resources are Squares 🟩. Arrow tail points from origin to destination.", text_color="gray")
        self.note_label.grid(row=2, column=0, pady=(0, 10))

        # Canvas for Matplotlib Live Embedded Render
        self.canvas_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        self.canvas_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="nsew")
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.canvas_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill="both", expand=True)

        self.update_graph()

    # --- LOGIC & SYSTEM HANDLERS ---
    def log(self, text):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", text + "\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def add_process(self):
        p = self.entry_process.get().strip()
        if not p: return
        # A Process is defined in OS graph conventionally as a circle
        G.add_node(p, type="process")
        self.log(f"[+] Instantiated Process: {p}")
        self.entry_process.delete(0, "end")
        self.update_graph()

    def add_resource(self):
        r = self.entry_resource.get().strip()
        if not r: return
        # A Resource is defined in OS graph conventionally as a square
        G.add_node(r, type="resource")
        self.log(f"[+] Initialized Resource System: {r}")
        self.entry_resource.delete(0, "end")
        self.update_graph()

    def add_request(self):
        p = self.entry_req_p.get().strip()
        r = self.entry_req_r.get().strip()
        if p not in G.nodes or r not in G.nodes:
            self.log("[!] Error: Either Process or Resource not declared.")
            return
        # P -> R denotes Request Edge
        G.add_edge(p, r, color="#ff9f43")
        self.log(f"[➔] Edge Added: {p} requested access to {r}")
        self.entry_req_p.delete(0, "end")
        self.entry_req_r.delete(0, "end")
        self.update_graph()

    def add_allocation(self):
        r = self.entry_alloc_r.get().strip()
        p = self.entry_alloc_p.get().strip()
        if p not in G.nodes or r not in G.nodes:
            self.log("[!] Error: Either Resource or Process not declared.")
            return
        # R -> P denotes Assignment/Allocation Edge
        G.add_edge(r, p, color="#ff6b6b")
        self.log(f"[✓] Edge Added: {r} is locked/allocated to {p}")
        self.entry_alloc_r.delete(0, "end")
        self.entry_alloc_p.delete(0, "end")
        self.update_graph()

    def delete_node(self):
        n = self.entry_del.get().strip()
        if n in G.nodes:
            G.remove_node(n)
            self.log(f"[-] Terminated Entity '{n}' & reclaimed connected edges.")
            self.entry_del.delete(0, "end")
            self.update_graph()
        else:
            self.log(f"[!] Error: '{n}' does not exist.")

    def clear_all(self):
        G.clear()
        self.log("\n[i] All Processes Terminated, RAM Cleared.")
        self.update_graph()

    def check_deadlock(self):
        if len(G.nodes) == 0:
            self.status_banner.configure(fg_color="#20bf6b")
            self.status_label.configure(text="✅ System State: Safe (No Entities)")
            self.deadlock_cycle = []
            return

        try:
            # Check for circular wait (Deadlock)
            cycle = nx.find_cycle(G, orientation='original')
            self.deadlock_cycle = [(u, v) for u, v, _ in cycle]
            cycle_str = " ➔ ".join([node for node, _, _ in cycle]) + f" ➔ {cycle[0][0]}"
            self.status_banner.configure(fg_color="#eb3b5a") # Hazard Red
            self.status_label.configure(text=f"⚠ CIRCULAR WAIT DETECTED (DEADLOCK) ⚠\nCycle: {cycle_str}")
            self.log(f"⚠ ERROR: System Halted globally! Circular dependency loop formed:\n   {cycle_str}")
        except nx.NetworkXNoCycle:
            self.deadlock_cycle = []
            self.status_banner.configure(fg_color="#20bf6b") # Safe Green
            self.status_label.configure(text="✅ System State: SAFE (No Circular Dependencies)")

    def update_graph(self):
        self.check_deadlock()

        self.ax.clear()
        self.ax.set_facecolor("#111111") # Canvas Background

        if len(G.nodes) > 0:
            # Layout logic: Circular is generally neat for cycle visualization
            try:
                pos = nx.circular_layout(G)
            except:
                pos = nx.spring_layout(G)
                
            p_nodes = [n for n, d in G.nodes(data=True) if d.get('type') == 'process']
            r_nodes = [n for n, d in G.nodes(data=True) if d.get('type') == 'resource']
            other_nodes = [n for n in G.nodes if n not in p_nodes and n not in r_nodes]

            # 1. Process Nodes -> Cyan Circles
            if p_nodes:
                nx.draw_networkx_nodes(G, pos, nodelist=p_nodes, ax=self.ax, 
                                       node_color="#0abde3", node_size=2500, 
                                       edgecolors="white", linewidths=1.5, node_shape="o")
            # 2. Resource Nodes -> Green Squares
            if r_nodes:
                nx.draw_networkx_nodes(G, pos, nodelist=r_nodes, ax=self.ax, 
                                       node_color="#1dd1a1", node_size=2500, 
                                       edgecolors="white", linewidths=1.5, node_shape="s")
            
            # 3. Fallback nodes
            if other_nodes:
                 nx.draw_networkx_nodes(G, pos, nodelist=other_nodes, ax=self.ax, 
                                       node_color="gray", node_size=2500, node_shape="o")

            # 4. Draw normal edges
            normal_edges = [e for e in G.edges if e not in self.deadlock_cycle]
            if normal_edges:
                edge_colors = [G[u][v].get('color', 'white') for u, v in normal_edges]
                nx.draw_networkx_edges(G, pos, edgelist=normal_edges, ax=self.ax,
                                       edge_color=edge_colors, width=2.5, arrowsize=25,
                                       connectionstyle="arc3,rad=0.15") # Curve edges
            
            # 5. Highlight Deadlock Edges with BOLD RED glow
            deadlock_edges = [e for e in G.edges if e in self.deadlock_cycle]
            if deadlock_edges:
                nx.draw_networkx_edges(G, pos, edgelist=deadlock_edges, ax=self.ax,
                                       edge_color="#eb3b5a", width=6, arrowsize=35,
                                       connectionstyle="arc3,rad=0.15")

            # 6. Draw Labels inside nodes
            labels = {n: n for n in G.nodes()}
            nx.draw_networkx_labels(G, pos, labels, font_size=13, font_weight="bold", font_family="sans-serif", font_color="black")
            
        self.fig.tight_layout(pad=0)
        self.canvas.draw()

if __name__ == "__main__":
    app = ResourceAllocationApp()
    app.mainloop()