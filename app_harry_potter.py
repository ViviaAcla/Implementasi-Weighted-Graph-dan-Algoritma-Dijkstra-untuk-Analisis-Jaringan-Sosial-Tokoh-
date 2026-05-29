import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class HarryPotterNetworkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Implementasi Weighted Graph & Algoritma Dijkstra - Harry Potter")
        self.root.geometry("1350x850")
        self.root.configure(bg="#F7FAFC")
        
        self.G = nx.Graph()
        self.nodes_list = []
        self.pos = None
        self.df_dijkstra = None
        self.df_weighted = None
        
        self.load_data()
        self.build_header_banner()
        self.setup_styles()
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        self.tab_graph = ttk.Frame(self.notebook)
        self.tab_dijkstra = ttk.Frame(self.notebook)
        self.tab_dataset = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab_graph, text=" 📊 1. Weighted Graph Network ")
        self.notebook.add(self.tab_dijkstra, text=" ⚡ 2. Simulasi Dijkstra ")
        self.notebook.add(self.tab_dataset, text=" 📋 3. Menu Data Set ")
        
        self.build_tab_graph()
        self.build_tab_dijkstra()
        self.build_tab_dataset()
        
    def build_header_banner(self):
        header_frame = tk.Frame(self.root, bg='#1A365D')
        header_frame.pack(side=tk.TOP, fill=tk.X)
        
        title_label = tk.Label(header_frame, 
                               text="IMPLEMENTASI WEIGHTED GRAPH & ALGORITMA DIJKSTRA", 
                               font=('Segoe UI', 16, 'bold'), fg='#FFFFFF', bg='#1A365D')
        title_label.pack(pady=(15, 2))
        
        subtitle_label = tk.Label(header_frame, 
                                  text="Analisis Jaringan Sosial Tokoh Harry Potter and The Order of the Phoenix", 
                                  font=('Segoe UI', 11, 'italic'), fg='#E2E8F0', bg='#1A365D')
        subtitle_label.pack(pady=(0, 15))

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background='#F7FAFC')
        style.configure('TNotebook.Tab', font=('Segoe UI', 11, 'bold'), padding=[25, 8], background='#E2E8F0', foreground='#4A5568')
        style.map('TNotebook.Tab', 
                  background=[('selected', '#2B6CB0')],
                  foreground=[('selected', '#FFFFFF')])
        style.configure('TCombobox', font=('Segoe UI', 11))

    def load_data(self):
        try:
            self.df_dijkstra = pd.read_csv("Dataset Film Harry Potter - DJIKSTRA.csv")
            self.df_weighted = pd.read_csv("Dataset Film Harry Potter - WEIGHTED.csv")
            
            self.df_dijkstra['NAMA TOKOH'] = self.df_dijkstra['NAMA TOKOH'].str.strip()
            self.df_weighted['NAMA TOKOH'] = self.df_weighted['NAMA TOKOH'].str.strip()
            
            self.nodes_list = self.df_weighted['NAMA TOKOH'].tolist()
            factions = self.df_weighted['Faksi Jaringan Sosial'].tolist()
            
            for idx, node in enumerate(self.nodes_list):
                self.G.add_node(node, faction=factions[idx])
                
            for i, u in enumerate(self.nodes_list):
                for j, v in enumerate(self.nodes_list):
                    if i < j:
                        val_wg = str(self.df_weighted.iloc[i, j+2]).strip()
                        val_dj = str(self.df_dijkstra.iloc[i, j+2]).strip()
                        
                        if val_wg not in ['-', 'nan', '', '0'] and val_dj not in ['-', 'nan', '', '0']:
                            try:
                                weight_raw = int(float(val_wg.replace(',', '.')))
                                weight_dij = float(val_dj.replace(',', '.'))
                                
                                # Pastikan semua bobot > 0 (termasuk 1) ditambahkan ke dalam graf
                                if weight_raw > 0:
                                    self.G.add_edge(u, v, weight=weight_dij, raw_weight=weight_raw)
                            except ValueError:
                                pass
            
            self.pos = nx.spring_layout(self.G, seed=42, k=1.4, iterations=100)
            
        except Exception as e:
            messagebox.showerror("Error Data", f"Terjadi kesalahan pembacaan dataset:\n{e}")
            self.root.destroy()

    # =========================================================================
    # MENU 1: WEIGHTED GRAPH NETWORK
    # =========================================================================
    def build_tab_graph(self):
        control_frame = ttk.Frame(self.tab_graph, padding=15)
        control_frame.pack(side=tk.TOP, fill=tk.X)
        
        lbl_select = tk.Label(control_frame, text="Fokus/Highlight Tokoh Jaringan:", font=('Segoe UI', 12, 'bold'), fg='#2B6CB0')
        lbl_select.pack(side=tk.LEFT, padx=(5, 10))
        
        self.cmb_focus = ttk.Combobox(control_frame, values=["-- Tampilkan Semua Tokoh --"] + self.nodes_list, state="readonly", width=35)
        self.cmb_focus.current(0)
        self.cmb_focus.pack(side=tk.LEFT, padx=5)
        self.cmb_focus.bind("<<ComboboxSelected>>", self.on_focus_change)
        
        self.fig_main, self.ax_main = plt.subplots(figsize=(11, 7))
        self.fig_main.patch.set_facecolor('#F7FAFC')
        self.canvas_main = FigureCanvasTkAgg(self.fig_main, master=self.tab_graph)
        self.canvas_main.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.draw_main_graph()

    def draw_main_graph(self, focus_node=None):
        self.ax_main.clear()
        self.ax_main.set_title("Peta Jaringan Sosial Berbobot (Weighted Graph) 21 Tokoh", fontsize=14, weight='bold', color='#1A365D')
        
        if not self.pos: return
            
        node_colors, node_alphas = [], []
        highlight_nodes = set()
        
        if focus_node and focus_node != "-- Tampilkan Semua Tokoh --" and focus_node in self.G.nodes:
            highlight_nodes.add(focus_node)
            # Akan mendeteksi semua tetangga, termasuk yang bobotnya hanya 1
            highlight_nodes.update(self.G.neighbors(focus_node))

        for node in self.G.nodes():
            if focus_node and focus_node != "-- Tampilkan Semua Tokoh --":
                if node == focus_node:
                    node_colors.append('#D69E2E'); node_alphas.append(1.0)
                elif node in highlight_nodes:
                    node_colors.append('#319795'); node_alphas.append(1.0)
                else:
                    node_colors.append('#CBD5E0'); node_alphas.append(0.2)
            else:
                node_colors.append('#4299E1'); node_alphas.append(1.0)

        nx.draw_networkx_nodes(self.G, self.pos, ax=self.ax_main, node_color=node_colors, edgecolors='#4A5568', node_size=650, alpha=node_alphas)
        
        edges = self.G.edges()
        edge_labels = nx.get_edge_attributes(self.G, 'raw_weight')
        
        if focus_node and focus_node != "-- Tampilkan Semua Tokoh --":
            highlighted_edges = [(u, v) for u, v in edges if u == focus_node or v == focus_node]
            dimmed_edges = [(u, v) for u, v in edges if u != focus_node and v != focus_node]
            
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax_main, edgelist=highlighted_edges, edge_color='#E53E3E', width=2.5)
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax_main, edgelist=dimmed_edges, edge_color='#CBD5E0', alpha=0.15)
            
            high_labels = {k: v for k, v in edge_labels.items() if k[0] == focus_node or k[1] == focus_node}
            
            nx.draw_networkx_edge_labels(self.G, self.pos, edge_labels=high_labels, ax=self.ax_main, font_size=10, font_color='#E53E3E', font_weight='bold', bbox=dict(facecolor='white', edgecolor='none', alpha=0.8, pad=1))
        else:
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax_main, edge_color='#718096', width=1.2, alpha=0.5)

        for node, (x, y) in self.pos.items():
            is_visible = not focus_node or focus_node == "-- Tampilkan Semua Tokoh --" or node in highlight_nodes
            alpha_val = 1.0 if is_visible else 0.15
            font_w = 'bold' if (focus_node and node == focus_node) else 'normal'
            self.ax_main.text(x, y + 0.06, s=node, horizontalalignment='center', fontsize=9, alpha=alpha_val, weight=font_w, bbox=dict(facecolor='white', alpha=alpha_val*0.7, edgecolor='none', pad=1))

        self.ax_main.axis('off')
        self.canvas_main.draw()

    def on_focus_change(self, event=None):
        self.draw_main_graph(self.cmb_focus.get())

    # =========================================================================
    # MENU 2: SIMULASI DIJKSTRA
    # =========================================================================
    def build_tab_dijkstra(self):
        pane = ttk.PanedWindow(self.tab_dijkstra, orient=tk.HORIZONTAL)
        pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        frame_left = ttk.Frame(pane, relief=tk.SOLID, borderwidth=1)
        pane.add(frame_left, weight=3)
        
        self.fig_dij, self.ax_dij = plt.subplots(figsize=(7, 7))
        self.fig_dij.patch.set_facecolor('#FFFFFF')
        self.canvas_dij = FigureCanvasTkAgg(self.fig_dij, master=frame_left)
        self.canvas_dij.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.ax_dij.axis('off')
        
        frame_right = ttk.Frame(pane, padding=15)
        pane.add(frame_right, weight=2)
        
        lbl_param = tk.Label(frame_right, text="Parameter Navigasi Dijkstra", font=('Segoe UI', 13, 'bold'), fg='#1A365D')
        lbl_param.pack(anchor='w', pady=(0, 10))
        
        tk.Label(frame_right, text="🚩 Pilih Tokoh Sumber (Source):", font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(10, 2))
        self.cmb_source = ttk.Combobox(frame_right, values=self.nodes_list, state="readonly", width=35)
        self.cmb_source.pack(anchor='w', pady=5)
        self.cmb_source.bind("<<ComboboxSelected>>", self.on_dijkstra_change)
        
        tk.Label(frame_right, text="🎯 Pilih Tokoh Tujuan (Target):", font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(10, 2))
        self.cmb_target = ttk.Combobox(frame_right, values=self.nodes_list, state="readonly", width=35)
        self.cmb_target.pack(anchor='w', pady=5)
        self.cmb_target.bind("<<ComboboxSelected>>", self.on_dijkstra_change)
        
        ttk.Separator(frame_right, orient='horizontal').pack(fill='x', pady=20)
        
        tk.Label(frame_right, text="📝 Kolom Interpretasi Jalur Terpendek:", font=('Segoe UI', 11, 'bold'), fg='#2B6CB0').pack(anchor='w', pady=(0, 5))
        
        self.txt_interpretasi = tk.Text(frame_right, height=18, width=45, font=('Segoe UI', 11), bg="#EDF2F7", fg="#2D3748", wrap=tk.WORD, relief=tk.FLAT, padx=10, pady=10)
        self.txt_interpretasi.pack(fill=tk.BOTH, expand=True)
        self.txt_interpretasi.insert(tk.END, "Silakan tentukan Tokoh Sumber dan Tokoh Tujuan untuk memicu visualisasi dan kalkulasi logika Dijkstra secara otomatis.")
        self.txt_interpretasi.config(state=tk.DISABLED)

    def on_dijkstra_change(self, event=None):
        source = self.cmb_source.get()
        target = self.cmb_target.get()
        
        self.ax_dij.clear()
        self.ax_dij.axis('off')
        self.txt_interpretasi.config(state=tk.NORMAL)
        self.txt_interpretasi.delete('1.0', tk.END)
        
        if not source or not target:
            self.txt_interpretasi.insert(tk.END, "Menunggu kelengkapan data input...")
            self.txt_interpretasi.config(state=tk.DISABLED)
            self.canvas_dij.draw()
            return

        self.ax_dij.set_title(f"Visualisasi Lintasan Terdekat:\n{source} ➔ {target}", fontsize=12, weight='bold', color='#E53E3E')

        if source == target:
            narasi_error = (
                f"INTERPRETASI HASIL:\n"
                f"--------------------------------------------------\n"
                f"Status: TIDAK TERDEFINISI\n\n"
                f"Penjelasan: Sistem mendeteksi tokoh Sumber dan Tujuan adalah entitas yang sama. "
                f"Perhitungan lintasan Dijkstra tidak dapat didefinisikan karena tokoh berinteraksi dengan dirinya sendiri."
            )
            self.txt_interpretasi.insert(tk.END, narasi_error)
            self.txt_interpretasi.config(state=tk.DISABLED)
            self.ax_dij.text(0.5, 0.5, "ERROR: Tokoh Sumber & Tujuan Sama", horizontalalignment='center', color='#E53E3E', weight='bold', fontsize=11)
            self.canvas_dij.draw()
            return
            
        try:
            path = nx.dijkstra_path(self.G, source, target, weight='weight')
            path_length = nx.dijkstra_path_length(self.G, source, target, weight='weight')
            
            # REVISI: Teks interval dihilangkan, namun logika (<=0.100 DEKAT, >0.100 JAUH) tetap dipertahankan
            if round(path_length, 4) <= 0.100:
                kategori = "DEKAT"
                penjelasan_interval = f"Berdasarkan total akumulasi bobot minimum yang dihitung menggunakan algoritma Dijkstra (yaitu {path_length:.4f}), tingkat hubungan antar tokoh ini dikategorikan DEKAT. Mereka sering berinteraksi atau berada dalam adegan yang sama."
            else:
                kategori = "JAUH"
                penjelasan_interval = f"Berdasarkan total akumulasi bobot minimum yang dihitung menggunakan algoritma Dijkstra (yaitu {path_length:.4f}), tingkat hubungan antar tokoh ini dikategorikan JAUH. Intensitas interaksi mereka secara langsung maupun lewat perantara tergolong jarang."

            path_visual_string = " ➔ ".join(path)
            
            narasi_sukses = (
                f"✅ LINTASAN DIJKSTRA DITEMUKAN!\n"
                f"--------------------------------------------------\n"
                f"Rute Lintasan:\n{path_visual_string}\n\n"
                f"Total Jarak Minimum: {path_length:.4f}\n"
                f"Kategori Hubungan: {kategori}\n\n"
                f"ANALISIS INTERPRETASI:\n"
                f"{penjelasan_interval}"
            )
            self.txt_interpretasi.insert(tk.END, narasi_sukses)
            
            path_subgraph = self.G.subgraph(path)
            pos_subgraph = {node: self.pos[node] for node in path}
            
            nx.draw_networkx_nodes(path_subgraph, pos_subgraph, ax=self.ax_dij, node_color='#319795', node_size=850, edgecolors='#234E52', linewidths=2)
            path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]
            nx.draw_networkx_edges(path_subgraph, pos_subgraph, ax=self.ax_dij, edgelist=path_edges, edge_color='#E53E3E', width=4.0)
            
            path_edge_labels = {}
            for u, v in path_edges:
                w_raw = self.G[u][v]['raw_weight']
                w_dj = self.G[u][v]['weight']
                path_edge_labels[(u, v)] = f"W: {w_raw}\n(D: {w_dj:.3f})"
                
            nx.draw_networkx_edge_labels(path_subgraph, pos_subgraph, edge_labels=path_edge_labels, ax=self.ax_dij, font_size=10, font_color='#1A202C', font_weight='bold')
            nx.draw_networkx_labels(path_subgraph, pos_subgraph, ax=self.ax_dij, font_size=11, font_weight='bold')
            
        except nx.NetworkXNoPath:
            narasi_terputus = (
                f"❌ LINTASAN TIDAK TERHUBUNG (-)\n"
                f"--------------------------------------------------\n"
                f"Status Jarak: Tak Terhingga (Infinity)\n\n"
                f"INTERPRETASI:\n"
                f"Kedua tokoh tersebut ({source} dan {target}) tidak terhubung. Mereka tidak memiliki irisan adegan yang sama sepanjang jalan cerita."
            )
            self.txt_interpretasi.insert(tk.END, narasi_terputus)
            self.ax_dij.text(0.5, 0.5, "TIDAK ADA JALUR HUBUNGAN\n(Jarak = Infinity)", horizontalalignment='center', color='gray', weight='bold', fontsize=12)
            
        self.txt_interpretasi.config(state=tk.DISABLED)
        self.canvas_dij.draw()

    # =========================================================================
    # MENU 3: DATA SET
    # =========================================================================
    def build_tab_dataset(self):
        inner_notebook = ttk.Notebook(self.tab_dataset)
        inner_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tab_inner_weighted = ttk.Frame(inner_notebook)
        tab_inner_dijkstra = ttk.Frame(inner_notebook)
        
        inner_notebook.add(tab_inner_weighted, text=" 📊 Dataset 1: Weighted (Frekuensi Hubungan) ")
        inner_notebook.add(tab_inner_dijkstra, text=" ⚡ Dataset 2: Dijkstra (Jarak Lintasan) ")
        
        self.create_table_view(tab_inner_weighted, self.df_weighted, "Matriks Frekuensi Kedekatan Tokoh (Dataset WEIGHTED)")
        self.create_table_view(tab_inner_dijkstra, self.df_dijkstra, "Matriks Jarak Konversi Lintasan Terpendek (Dataset DIJKSTRA)")

    def create_table_view(self, parent_frame, df, title_text):
        frame = ttk.Frame(parent_frame, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        lbl_info = tk.Label(frame, text=title_text, font=('Segoe UI', 12, 'bold'), fg='#2B6CB0')
        lbl_info.pack(anchor='w', pady=(0, 10))
        
        if df is not None:
            columns = list(df.columns)
            tree = ttk.Treeview(frame, columns=columns, show="headings", height=18)
            
            tree.tag_configure('oddrow', background='#F7FAFC')
            tree.tag_configure('evenrow', background='#FFFFFF')
            
            for col in columns:
                tree.heading(col, text=col)
                width_size = 160 if col in ['NAMA TOKOH', 'Faksi Jaringan Sosial'] else 95
                tree.column(col, width=width_size, anchor=tk.CENTER)
            
            for idx, row in df.iterrows():
                tag_type = 'evenrow' if idx % 2 == 0 else 'oddrow'
                row_string_values = [str(item) for item in row]
                tree.insert("", tk.END, values=row_string_values, tags=(tag_type,))
                
            scrollbar_v = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
            scrollbar_h = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
            tree.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)
            
            scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
            scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

if __name__ == "__main__":
    root = tk.Tk()
    app = HarryPotterNetworkApp(root)
    root.mainloop()