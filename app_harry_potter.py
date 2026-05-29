import tkinter as tk                                    # Library standar Python untuk GUI
from tkinter import ttk, messagebox                     # Widget tambahan tkinter (Combobox, Notebook, dialog error)
import pandas as pd                                     # Untuk membaca file CSV dan manipulasi data tabular
import networkx as nx                                   # Untuk membuat graf dan menjalankan algoritma Dijkstra
import matplotlib.pyplot as plt                         # Untuk menggambar visualisasi graf
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # Menghubungkan matplotlib ke jendela tkinter


# =============================================================================
# KELAS UTAMA APLIKASI
# =============================================================================
class HarryPotterNetworkApp:
    """
    Kelas utama yang membangun seluruh aplikasi GUI jaringan sosial Harry Potter.

    Aplikasi terdiri dari 3 tab/menu utama:
      Tab 1 - Weighted Graph Network : Visualisasi graf berbobot seluruh tokoh
      Tab 2 - Simulasi Dijkstra      : Mencari & menampilkan lintasan terpendek
      Tab 3 - Menu Data Set          : Menampilkan tabel data CSV secara interaktif
    """

    def __init__(self, root):
        """
        Konstruktor — dijalankan pertama kali saat objek aplikasi dibuat.

        Parameter:
            root (tk.Tk): Jendela utama tkinter yang menjadi wadah semua widget.

        Alur kerja konstruktor:
          1. Menyimpan referensi ke jendela utama dan mengatur judulnya.
          2. Menginisialisasi variabel-variabel penyimpan data dan graf.
          3. Memuat data dari file CSV ke dalam graf networkx (load_data).
          4. Membangun header banner di bagian atas jendela.
          5. Mengatur gaya visual (tema, font, warna) untuk widget ttk.
          6. Membuat Notebook (tab container) dan menambahkan 3 tab.
          7. Membangun konten masing-masing tab.
        """
        # Simpan referensi jendela utama dan atur properti dasarnya
        self.root = root
        self.root.title("Implementasi Weighted Graph & Algoritma Dijkstra - Harry Potter")
        self.root.geometry("1350x850")          # Ukuran jendela: lebar x tinggi (piksel)
        self.root.configure(bg="#F7FAFC")       # Warna latar belakang jendela utama

        # --- Inisialisasi atribut data ---
        self.G = nx.Graph()         # Objek graf tak berarah (undirected) dari networkx
        self.nodes_list = []        # List nama semua tokoh (node dalam graf)
        self.pos = None             # Dictionary posisi koordinat setiap node untuk visualisasi
        self.df_dijkstra = None     # DataFrame berisi matriks bobot Dijkstra (dari CSV)
        self.df_weighted = None     # DataFrame berisi matriks frekuensi hubungan (dari CSV)

        # --- Jalankan setup awal ---
        self.load_data()            # Baca CSV dan bangun struktur graf
        self.build_header_banner()  # Bangun bagian header di atas layar
        self.setup_styles()         # Atur gaya visual ttk

        # --- Buat widget Notebook sebagai container tab ---
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # --- Buat frame (halaman) untuk masing-masing tab ---
        self.tab_graph    = ttk.Frame(self.notebook)   # Tab 1: Weighted Graph
        self.tab_dijkstra = ttk.Frame(self.notebook)   # Tab 2: Simulasi Dijkstra
        self.tab_dataset  = ttk.Frame(self.notebook)   # Tab 3: Dataset

        # --- Daftarkan frame ke dalam Notebook dengan label tab ---
        self.notebook.add(self.tab_graph,    text=" 📊 1. Weighted Graph Network ")
        self.notebook.add(self.tab_dijkstra, text=" ⚡ 2. Simulasi Dijkstra ")
        self.notebook.add(self.tab_dataset,  text=" 📋 3. Menu Data Set ")

        # --- Panggil builder untuk mengisi konten setiap tab ---
        self.build_tab_graph()      # Isi Tab 1
        self.build_tab_dijkstra()   # Isi Tab 2
        self.build_tab_dataset()    # Isi Tab 3


    # =========================================================================
    # BAGIAN: SETUP TAMPILAN AWAL
    # =========================================================================

    def build_header_banner(self):
        """
        Membangun banner header di bagian paling atas jendela aplikasi.

        Banner berisi:
          - Judul utama proyek (teks besar, tebal, warna putih di atas biru gelap)
          - Subjudul deskripsi konteks analisis (teks lebih kecil, miring)
        """
        # Frame biru gelap sebagai latar belakang header
        header_frame = tk.Frame(self.root, bg='#1A365D')
        header_frame.pack(side=tk.TOP, fill=tk.X)   # Memenuhi lebar penuh di bagian atas

        # Label judul utama
        title_label = tk.Label(
            header_frame,
            text="IMPLEMENTASI WEIGHTED GRAPH & ALGORITMA DIJKSTRA",
            font=('Segoe UI', 16, 'bold'), fg='#FFFFFF', bg='#1A365D'
        )
        title_label.pack(pady=(15, 2))

        # Label subjudul
        subtitle_label = tk.Label(
            header_frame,
            text="Analisis Jaringan Sosial Tokoh Harry Potter and The Order of the Phoenix",
            font=('Segoe UI', 11, 'italic'), fg='#E2E8F0', bg='#1A365D'
        )
        subtitle_label.pack(pady=(0, 15))

    def setup_styles(self):
        """
        Mengatur gaya visual (tema dan konfigurasi warna/font) untuk widget ttk.

        Menggunakan tema 'clam' dari ttk.Style agar tampilan lebih modern dan
        dapat dikustomisasi. Warna tab aktif diubah menjadi biru (#2B6CB0) dengan
        teks putih, sementara tab tidak aktif berwarna abu-abu muda.
        """
        style = ttk.Style()
        style.theme_use('clam')     # Gunakan tema 'clam' (lebih mudah dikustomisasi dari 'default')

        # Gaya untuk container notebook
        style.configure('TNotebook', background='#F7FAFC')

        # Gaya untuk tombol tab (tidak aktif)
        style.configure(
            'TNotebook.Tab',
            font=('Segoe UI', 11, 'bold'), padding=[25, 8],
            background='#E2E8F0', foreground='#4A5568'
        )

        # Gaya untuk tombol tab saat dipilih/aktif
        style.map('TNotebook.Tab',
                  background=[('selected', '#2B6CB0')],    # Biru saat aktif
                  foreground=[('selected', '#FFFFFF')])     # Teks putih saat aktif

        # Gaya font untuk Combobox
        style.configure('TCombobox', font=('Segoe UI', 11))


    # =========================================================================
    # BAGIAN: LOAD DATA & BANGUN GRAF
    # =========================================================================

    def load_data(self):
        """
        Membaca kedua file CSV dataset dan membangun struktur graf berbobot.

        KONSEP WEIGHTED GRAPH:
          - Node   : Setiap tokoh Harry Potter
          - Edge   : Hubungan/interaksi antara dua tokoh
          - Weight : Bobot hubungan antar tokoh
              * raw_weight : Frekuensi kemunculan bersama dalam adegan (dari WEIGHTED.csv)
              * weight     : Nilai invers untuk Dijkstra (dari DJIKSTRA.csv)
                             Formula: weight_dij = 1 / frekuensi
                             → Interaksi lebih sering = bobot lebih kecil = "jarak" lebih dekat

        LOGIKA PEMBANGUNAN GRAF:
          1. Setiap nama tokoh di kolom 'NAMA TOKOH' menjadi satu node.
          2. Data matriks dibaca secara simetris (i < j untuk hindari duplikasi).
          3. Edge hanya ditambahkan jika nilai tidak kosong, bukan '-', bukan '0'.
          4. Edge disimpan dengan dua atribut bobot: raw_weight dan weight (Dijkstra).

        PENANGANAN ERROR:
          Jika file CSV tidak ditemukan atau rusak, program menampilkan dialog
          error dan menutup jendela aplikasi secara otomatis.
        """
        try:
            # --- Baca kedua file CSV menggunakan pandas ---
            self.df_dijkstra = pd.read_csv("Dataset Film Harry Potter - DJIKSTRA.csv")
            self.df_weighted = pd.read_csv("Dataset Film Harry Potter - WEIGHTED.csv")

            # --- Bersihkan spasi di awal/akhir nama tokoh (antisipasi typo di CSV) ---
            self.df_dijkstra['NAMA TOKOH'] = self.df_dijkstra['NAMA TOKOH'].str.strip()
            self.df_weighted['NAMA TOKOH'] = self.df_weighted['NAMA TOKOH'].str.strip()

            # --- Ambil daftar nama tokoh dan faksi dari dataset WEIGHTED ---
            self.nodes_list = self.df_weighted['NAMA TOKOH'].tolist()
            factions = self.df_weighted['Faksi Jaringan Sosial'].tolist()

            # --- Tambahkan semua tokoh sebagai node ke dalam graf ---
            # Setiap node menyimpan atribut 'faction' (faksi/kelompok tokoh tersebut)
            for idx, node in enumerate(self.nodes_list):
                self.G.add_node(node, faction=factions[idx])

            # --- Tambahkan edge antar tokoh berdasarkan data matriks ---
            # Iterasi i < j untuk menghindari pemrosesan edge yang sama dua kali
            # (karena graf ini undirected/tak berarah, A→B sama dengan B→A)
            for i, u in enumerate(self.nodes_list):
                for j, v in enumerate(self.nodes_list):
                    if i < j:
                        # Kolom ke-(j+2) karena dua kolom pertama adalah nama & faksi
                        val_wg = str(self.df_weighted.iloc[i, j+2]).strip()   # Nilai frekuensi (WEIGHTED)
                        val_dj = str(self.df_dijkstra.iloc[i, j+2]).strip()   # Nilai bobot Dijkstra

                        # Lewati jika nilai tidak valid (tidak ada hubungan)
                        if val_wg not in ['-', 'nan', '', '0'] and val_dj not in ['-', 'nan', '', '0']:
                            try:
                                # Konversi string ke angka (ganti koma dengan titik untuk format desimal)
                                weight_raw = int(float(val_wg.replace(',', '.')))   # Frekuensi (bilangan bulat)
                                weight_dij = float(val_dj.replace(',', '.'))        # Bobot Dijkstra (desimal)

                                # Pastikan semua bobot > 0 (termasuk 1) ditambahkan ke dalam graf
                                if weight_raw > 0:
                                    self.G.add_edge(u, v, weight=weight_dij, raw_weight=weight_raw)
                            except ValueError:
                                # Abaikan nilai yang tidak bisa dikonversi ke angka
                                pass

            # --- Hitung posisi layout node untuk visualisasi ---
            # spring_layout: algoritma tata letak berbasis fisika (gaya tarik-tolak antar node)
            # seed=42      : angka acak tetap agar posisi konsisten setiap kali dijalankan
            # k=1.4        : jarak ideal antar node (semakin besar → node lebih tersebar)
            # iterations   : jumlah iterasi simulasi fisika untuk konvergensi posisi
            self.pos = nx.spring_layout(self.G, seed=42, k=1.4, iterations=100)

        except Exception as e:
            # Tampilkan pesan error dan tutup aplikasi jika data gagal dimuat
            messagebox.showerror("Error Data", f"Terjadi kesalahan pembacaan dataset:\n{e}")
            self.root.destroy()


    # =========================================================================
    # MENU 1: WEIGHTED GRAPH NETWORK
    # =========================================================================

    def build_tab_graph(self):
        """
        Membangun konten Tab 1: Visualisasi Weighted Graph Network.

        Layout tab ini terdiri dari:
          - Baris kontrol (atas): Dropdown untuk memilih/highlight satu tokoh
          - Area grafis (bawah) : Canvas matplotlib untuk menampilkan graf jaringan

        Fitur utama:
          - Tampilkan semua tokoh sekaligus dalam jaringan penuh
          - Highlight satu tokoh beserta semua tetangganya (tokoh yang terhubung langsung)
          - Tampilkan label bobot hanya pada edge yang di-highlight
        """
        # --- Frame kontrol di bagian atas tab ---
        control_frame = ttk.Frame(self.tab_graph, padding=15)
        control_frame.pack(side=tk.TOP, fill=tk.X)

        # Label instruksi
        lbl_select = tk.Label(
            control_frame, text="Fokus/Highlight Tokoh Jaringan:",
            font=('Segoe UI', 12, 'bold'), fg='#2B6CB0'
        )
        lbl_select.pack(side=tk.LEFT, padx=(5, 10))

        # Dropdown (Combobox) untuk memilih tokoh yang ingin difokuskan
        # Pilihan pertama adalah "-- Tampilkan Semua Tokoh --" (mode default/semua)
        self.cmb_focus = ttk.Combobox(
            control_frame,
            values=["-- Tampilkan Semua Tokoh --"] + self.nodes_list,
            state="readonly", width=35
        )
        self.cmb_focus.current(0)       # Set pilihan default ke index 0 (tampilkan semua)
        self.cmb_focus.pack(side=tk.LEFT, padx=5)
        self.cmb_focus.bind("<<ComboboxSelected>>", self.on_focus_change)  # Trigger saat pilihan berubah

        # --- Area kanvas matplotlib untuk menggambar graf ---
        self.fig_main, self.ax_main = plt.subplots(figsize=(11, 7))
        self.fig_main.patch.set_facecolor('#F7FAFC')    # Warna latar figure
        # FigureCanvasTkAgg: jembatan antara figure matplotlib dan widget tkinter
        self.canvas_main = FigureCanvasTkAgg(self.fig_main, master=self.tab_graph)
        self.canvas_main.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Gambar graf awal (menampilkan semua tokoh)
        self.draw_main_graph()

    def draw_main_graph(self, focus_node=None):
        """
        Menggambar ulang visualisasi graf berbobot di Tab 1.

        Parameter:
            focus_node (str, optional): Nama tokoh yang akan di-highlight.
                                        Jika None atau "-- Tampilkan Semua Tokoh --",
                                        semua tokoh ditampilkan dengan warna sama.

        LOGIKA VISUALISASI:
          MODE SEMUA TOKOH (focus_node = None):
            - Semua node berwarna biru (#4299E1) dengan opacity penuh.
            - Semua edge berwarna abu-abu dengan opacity 50%.
            - Label bobot tidak ditampilkan (agar tidak terlalu ramai).

          MODE HIGHLIGHT (focus_node = nama tokoh):
            - Node yang dipilih : warna kuning (#D69E2E)
            - Node tetangga     : warna teal (#319795), opacity penuh
            - Node lain         : abu-abu (#CBD5E0), opacity 20% (memudar)
            - Edge ke/dari tokoh yang dipilih : merah tebal (#E53E3E)
            - Edge lain         : abu-abu tipis, opacity 15%
            - Label bobot raw_weight hanya ditampilkan pada edge yang di-highlight
        """
        self.ax_main.clear()  # Hapus gambar sebelumnya agar tidak tertumpuk
        self.ax_main.set_title(
            "Peta Jaringan Sosial Berbobot (Weighted Graph) 21 Tokoh",
            fontsize=14, weight='bold', color='#1A365D'
        )

        if not self.pos:
            return  # Hentikan jika posisi node belum dihitung

        # --- Tentukan warna dan transparansi (alpha) setiap node ---
        node_colors, node_alphas = [], []
        highlight_nodes = set()     # Kumpulan node yang perlu di-highlight (tokoh fokus + tetangganya)

        if focus_node and focus_node != "-- Tampilkan Semua Tokoh --" and focus_node in self.G.nodes:
            highlight_nodes.add(focus_node)
            # Akan mendeteksi semua tetangga, termasuk yang bobotnya hanya 1
            highlight_nodes.update(self.G.neighbors(focus_node))

        for node in self.G.nodes():
            if focus_node and focus_node != "-- Tampilkan Semua Tokoh --":
                if node == focus_node:
                    # Tokoh yang dipilih: kuning emas, penuh
                    node_colors.append('#D69E2E'); node_alphas.append(1.0)
                elif node in highlight_nodes:
                    # Tetangga tokoh yang dipilih: teal, penuh
                    node_colors.append('#319795'); node_alphas.append(1.0)
                else:
                    # Tokoh lainnya: abu-abu, transparan (memudar)
                    node_colors.append('#CBD5E0'); node_alphas.append(0.2)
            else:
                # Mode tampilkan semua: semua node biru seragam
                node_colors.append('#4299E1'); node_alphas.append(1.0)

        # --- Gambar semua node (lingkaran tokoh) ---
        nx.draw_networkx_nodes(
            self.G, self.pos, ax=self.ax_main,
            node_color=node_colors, edgecolors='#4A5568',
            node_size=650, alpha=node_alphas
        )

        # --- Gambar edge (garis hubungan) ---
        edges = self.G.edges()
        edge_labels = nx.get_edge_attributes(self.G, 'raw_weight')  # Ambil label bobot frekuensi

        if focus_node and focus_node != "-- Tampilkan Semua Tokoh --":
            # Pisahkan edge menjadi dua kelompok: yang terhubung ke fokus dan yang tidak
            highlighted_edges = [(u, v) for u, v in edges if u == focus_node or v == focus_node]
            dimmed_edges = [(u, v) for u, v in edges if u != focus_node and v != focus_node]

            # Gambar edge highlight (tebal, merah)
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax_main,
                                   edgelist=highlighted_edges, edge_color='#E53E3E', width=2.5)
            # Gambar edge non-highlight (tipis, sangat transparan)
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax_main,
                                   edgelist=dimmed_edges, edge_color='#CBD5E0', alpha=0.15)

            # Tampilkan label bobot hanya pada edge yang di-highlight
            high_labels = {k: v for k, v in edge_labels.items()
                           if k[0] == focus_node or k[1] == focus_node}
            nx.draw_networkx_edge_labels(
                self.G, self.pos, edge_labels=high_labels, ax=self.ax_main,
                font_size=10, font_color='#E53E3E', font_weight='bold',
                bbox=dict(facecolor='white', edgecolor='none', alpha=0.8, pad=1)
            )
        else:
            # Mode tampilkan semua: edge abu-abu seragam
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax_main,
                                   edge_color='#718096', width=1.2, alpha=0.5)

        # --- Gambar label nama setiap node secara manual ---
        # Dilakukan manual (bukan nx.draw_networkx_labels) agar bisa mengatur
        # transparansi (alpha) per-node sesuai mode highlight
        for node, (x, y) in self.pos.items():
            is_visible = (
                not focus_node or
                focus_node == "-- Tampilkan Semua Tokoh --" or
                node in highlight_nodes
            )
            alpha_val = 1.0 if is_visible else 0.15      # Memudar jika bukan node highlight
            font_w = 'bold' if (focus_node and node == focus_node) else 'normal'  # Tebal untuk tokoh fokus
            self.ax_main.text(
                x, y + 0.06, s=node,
                horizontalalignment='center', fontsize=9,
                alpha=alpha_val, weight=font_w,
                bbox=dict(facecolor='white', alpha=alpha_val * 0.7, edgecolor='none', pad=1)
            )

        self.ax_main.axis('off')        # Sembunyikan sumbu x dan y
        self.canvas_main.draw()         # Render ulang canvas

    def on_focus_change(self, event=None):
        """
        Event handler yang dipanggil saat pengguna memilih tokoh di Combobox Tab 1.

        Mengambil nilai pilihan dari Combobox, lalu memanggil draw_main_graph
        dengan nama tokoh yang dipilih sebagai argumen focus_node.

        Parameter:
            event: Event tkinter (tidak digunakan secara langsung, tapi wajib ada
                   sebagai parameter karena tkinter selalu mengirimkannya).
        """
        self.draw_main_graph(self.cmb_focus.get())


    # =========================================================================
    # MENU 2: SIMULASI DIJKSTRA
    # =========================================================================

    def build_tab_dijkstra(self):
        """
        Membangun konten Tab 2: Simulasi Algoritma Dijkstra.

        ALGORITMA DIJKSTRA:
          Algoritma greedy untuk mencari lintasan terpendek (shortest path)
          dari satu sumber (source) ke satu tujuan (target) dalam graf berbobot.
          Catatan: Dijkstra hanya bisa digunakan jika semua bobot edge bernilai positif.

        Layout tab ini menggunakan PanedWindow horizontal (bisa digeser lebarnya):
          - Panel KIRI  : Visualisasi graf menampilkan jalur terpendek yang ditemukan
          - Panel KANAN : Kontrol input (pilih Source & Target) + area teks interpretasi hasil

        Alur penggunaan:
          1. Pengguna memilih tokoh sumber (source) dari Combobox pertama.
          2. Pengguna memilih tokoh tujuan (target) dari Combobox kedua.
          3. Sistem otomatis menjalankan Dijkstra dan menampilkan:
             - Visualisasi jalur terpendek di panel kiri
             - Narasi interpretasi hasil di panel kanan (teks)
        """
        # --- PanedWindow: layout dua panel yang bisa digeser pembatasnya ---
        pane = ttk.PanedWindow(self.tab_dijkstra, orient=tk.HORIZONTAL)
        pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # === Panel Kiri: Visualisasi Graf Dijkstra ===
        frame_left = ttk.Frame(pane, relief=tk.SOLID, borderwidth=1)
        pane.add(frame_left, weight=3)      # weight=3 → panel kiri lebih lebar

        # Canvas matplotlib khusus untuk Tab Dijkstra
        self.fig_dij, self.ax_dij = plt.subplots(figsize=(7, 7))
        self.fig_dij.patch.set_facecolor('#FFFFFF')
        self.canvas_dij = FigureCanvasTkAgg(self.fig_dij, master=frame_left)
        self.canvas_dij.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.ax_dij.axis('off')     # Awalnya kosong (sebelum user memilih source & target)

        # === Panel Kanan: Kontrol Input & Interpretasi ===
        frame_right = ttk.Frame(pane, padding=15)
        pane.add(frame_right, weight=2)     # weight=2 → panel kanan lebih sempit

        # Judul panel kanan
        lbl_param = tk.Label(frame_right, text="Parameter Navigasi Dijkstra",
                             font=('Segoe UI', 13, 'bold'), fg='#1A365D')
        lbl_param.pack(anchor='w', pady=(0, 10))

        # --- Dropdown Source (Tokoh Awal) ---
        tk.Label(frame_right, text="🚩 Pilih Tokoh Sumber (Source):",
                 font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(10, 2))
        self.cmb_source = ttk.Combobox(frame_right, values=self.nodes_list,
                                       state="readonly", width=35)
        self.cmb_source.pack(anchor='w', pady=5)
        self.cmb_source.bind("<<ComboboxSelected>>", self.on_dijkstra_change)  # Auto-run saat dipilih

        # --- Dropdown Target (Tokoh Tujuan) ---
        tk.Label(frame_right, text="🎯 Pilih Tokoh Tujuan (Target):",
                 font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(10, 2))
        self.cmb_target = ttk.Combobox(frame_right, values=self.nodes_list,
                                       state="readonly", width=35)
        self.cmb_target.pack(anchor='w', pady=5)
        self.cmb_target.bind("<<ComboboxSelected>>", self.on_dijkstra_change)  # Auto-run saat dipilih

        # --- Garis pemisah horizontal ---
        ttk.Separator(frame_right, orient='horizontal').pack(fill='x', pady=20)

        # --- Area Teks Interpretasi Hasil Dijkstra ---
        tk.Label(frame_right, text="📝 Kolom Interpretasi Jalur Terpendek:",
                 font=('Segoe UI', 11, 'bold'), fg='#2B6CB0').pack(anchor='w', pady=(0, 5))

        # Widget Text untuk menampilkan narasi hasil (read-only setelah diisi)
        self.txt_interpretasi = tk.Text(
            frame_right, height=18, width=45,
            font=('Segoe UI', 11), bg="#EDF2F7", fg="#2D3748",
            wrap=tk.WORD, relief=tk.FLAT, padx=10, pady=10
        )
        self.txt_interpretasi.pack(fill=tk.BOTH, expand=True)
        self.txt_interpretasi.insert(tk.END,
            "Silakan tentukan Tokoh Sumber dan Tokoh Tujuan untuk memicu visualisasi "
            "dan kalkulasi logika Dijkstra secara otomatis.")
        self.txt_interpretasi.config(state=tk.DISABLED)     # Kunci agar tidak bisa diedit user

    def on_dijkstra_change(self, event=None):
        """
        Event handler yang dijalankan setiap kali pengguna memilih source atau target.

        ALUR KERJA METODE INI:
          1. Ambil nilai source dan target dari masing-masing Combobox.
          2. Bersihkan visualisasi dan teks interpretasi sebelumnya.
          3. Jika salah satu belum dipilih → tampilkan pesan menunggu, lalu keluar.
          4. Jika source == target → tampilkan pesan error khusus, lalu keluar.
          5. Jalankan algoritma Dijkstra via networkx:
             a. nx.dijkstra_path()        → mengembalikan urutan node dalam jalur terpendek
             b. nx.dijkstra_path_length() → mengembalikan total bobot minimum jalur tersebut
          6. Kategorikan hubungan berdasarkan total bobot:
             - ≤ 0.1000 : DEKAT  (interaksi sering, bobot kecil)
             - >  0.1000 : JAUH   (interaksi jarang, bobot besar)
          7. Visualisasikan subgraf jalur terpendek di panel kiri.
          8. Tampilkan narasi hasil di area teks panel kanan.
          9. Tangani kasus NetworkXNoPath jika dua tokoh tidak terhubung sama sekali.

        Parameter:
            event: Event tkinter (tidak digunakan langsung, selalu dikirim oleh tkinter).
        """
        source = self.cmb_source.get()  # Nama tokoh sumber yang dipilih
        target = self.cmb_target.get()  # Nama tokoh tujuan yang dipilih

        # --- Reset tampilan sebelum menggambar yang baru ---
        self.ax_dij.clear()
        self.ax_dij.axis('off')
        self.txt_interpretasi.config(state=tk.NORMAL)   # Buka kunci text widget
        self.txt_interpretasi.delete('1.0', tk.END)     # Hapus teks lama

        # --- Guard: jika belum memilih kedua tokoh ---
        if not source or not target:
            self.txt_interpretasi.insert(tk.END, "Menunggu kelengkapan data input...")
            self.txt_interpretasi.config(state=tk.DISABLED)
            self.canvas_dij.draw()
            return

        # --- Judul grafik (selalu diset meskipun ada error) ---
        self.ax_dij.set_title(
            f"Visualisasi Lintasan Terdekat:\n{source} ➔ {target}",
            fontsize=12, weight='bold', color='#E53E3E'
        )

        # --- Guard: source dan target tidak boleh sama ---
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
            self.ax_dij.text(0.5, 0.5, "ERROR: Tokoh Sumber & Tujuan Sama",
                             horizontalalignment='center', color='#E53E3E',
                             weight='bold', fontsize=11)
            self.canvas_dij.draw()
            return

        # --- Jalankan Algoritma Dijkstra ---
        try:
            # nx.dijkstra_path: mengembalikan list node membentuk jalur terpendek
            # weight='weight' menginstruksikan networkx menggunakan atribut 'weight' pada edge
            path = nx.dijkstra_path(self.G, source, target, weight='weight')

            # nx.dijkstra_path_length: mengembalikan total bobot minimum sepanjang jalur
            path_length = nx.dijkstra_path_length(self.G, source, target, weight='weight')

            # --- Kategorisasi hasil berdasarkan total bobot Dijkstra ---
            # REVISI: Teks interval dihilangkan, namun logika (<=0.100 DEKAT, >0.100 JAUH) tetap dipertahankan
            # Logika: bobot dijkstra = 1/frekuensi, sehingga bobot kecil = sering bertemu = DEKAT
            if round(path_length, 4) <= 0.100:
                kategori = "DEKAT"
                penjelasan_interval = (
                    f"Berdasarkan total akumulasi bobot minimum yang dihitung menggunakan algoritma Dijkstra "
                    f"(yaitu {path_length:.4f}), tingkat hubungan antar tokoh ini dikategorikan DEKAT. "
                    f"Mereka sering berinteraksi atau berada dalam adegan yang sama."
                )
            else:
                kategori = "JAUH"
                penjelasan_interval = (
                    f"Berdasarkan total akumulasi bobot minimum yang dihitung menggunakan algoritma Dijkstra "
                    f"(yaitu {path_length:.4f}), tingkat hubungan antar tokoh ini dikategorikan JAUH. "
                    f"Intensitas interaksi mereka secara langsung maupun lewat perantara tergolong jarang."
                )

            # String representasi jalur: "A ➔ B ➔ C ➔ D"
            path_visual_string = " ➔ ".join(path)

            # --- Susun narasi hasil yang informatif ---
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

            # --- Visualisasi subgraf jalur terpendek ---
            # Ambil subgraf yang hanya berisi node-node dalam jalur
            path_subgraph = self.G.subgraph(path)
            pos_subgraph = {node: self.pos[node] for node in path}   # Posisi hanya untuk node jalur

            # Gambar node jalur (warna teal)
            nx.draw_networkx_nodes(path_subgraph, pos_subgraph, ax=self.ax_dij,
                                   node_color='#319795', node_size=850,
                                   edgecolors='#234E52', linewidths=2)

            # Buat list edge dari jalur: [(A,B), (B,C), (C,D), ...]
            path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]

            # Gambar edge jalur (merah tebal)
            nx.draw_networkx_edges(path_subgraph, pos_subgraph, ax=self.ax_dij,
                                   edgelist=path_edges, edge_color='#E53E3E', width=4.0)

            # --- Buat label edge yang menampilkan dua nilai bobot ---
            # W: bobot frekuensi mentah (raw_weight) dari dataset WEIGHTED
            # D: bobot Dijkstra (weight) dari dataset DJIKSTRA
            path_edge_labels = {}
            for u, v in path_edges:
                w_raw = self.G[u][v]['raw_weight']  # Frekuensi kemunculan bersama
                w_dj = self.G[u][v]['weight']       # Bobot Dijkstra (1/frekuensi)
                path_edge_labels[(u, v)] = f"W: {w_raw}\n(D: {w_dj:.3f})"

            nx.draw_networkx_edge_labels(path_subgraph, pos_subgraph,
                                         edge_labels=path_edge_labels, ax=self.ax_dij,
                                         font_size=10, font_color='#1A202C', font_weight='bold')

            # Gambar label nama node pada visualisasi jalur
            nx.draw_networkx_labels(path_subgraph, pos_subgraph, ax=self.ax_dij,
                                    font_size=11, font_weight='bold')

        except nx.NetworkXNoPath:
            # --- Kasus: Tidak ada jalur yang menghubungkan source ke target ---
            # Terjadi jika kedua tokoh berada di komponen graf yang terpisah
            # (tidak ada rangkaian edge yang menghubungkan mereka)
            narasi_terputus = (
                f"❌ LINTASAN TIDAK TERHUBUNG (-)\n"
                f"--------------------------------------------------\n"
                f"Status Jarak: Tak Terhingga (Infinity)\n\n"
                f"INTERPRETASI:\n"
                f"Kedua tokoh tersebut ({source} dan {target}) tidak terhubung. "
                f"Mereka tidak memiliki irisan adegan yang sama sepanjang jalan cerita."
            )
            self.txt_interpretasi.insert(tk.END, narasi_terputus)
            self.ax_dij.text(0.5, 0.5, "TIDAK ADA JALUR HUBUNGAN\n(Jarak = Infinity)",
                             horizontalalignment='center', color='gray',
                             weight='bold', fontsize=12)

        # --- Kunci kembali text widget dan render ulang canvas ---
        self.txt_interpretasi.config(state=tk.DISABLED)
        self.canvas_dij.draw()


    # =========================================================================
    # MENU 3: DATA SET
    # =========================================================================

    def build_tab_dataset(self):
        """
        Membangun konten Tab 3: Menu Dataset.

        Tab ini menampilkan data CSV mentah dalam bentuk tabel interaktif
        menggunakan widget Treeview dari tkinter.

        Struktur tab menggunakan nested Notebook (notebook di dalam notebook):
          - Sub-tab 1: Dataset WEIGHTED  → Matriks frekuensi hubungan antar tokoh
          - Sub-tab 2: Dataset DIJKSTRA  → Matriks bobot invers untuk kalkulasi Dijkstra

        Tujuan: Memungkinkan pengguna melihat dan memverifikasi data mentah
                yang menjadi dasar pembangunan graf dan perhitungan Dijkstra.
        """
        # --- Inner Notebook: tab bersarang di dalam Tab 3 ---
        inner_notebook = ttk.Notebook(self.tab_dataset)
        inner_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Frame untuk masing-masing sub-tab
        tab_inner_weighted  = ttk.Frame(inner_notebook)
        tab_inner_dijkstra  = ttk.Frame(inner_notebook)

        inner_notebook.add(tab_inner_weighted,  text=" 📊 Dataset 1: Weighted (Frekuensi Hubungan) ")
        inner_notebook.add(tab_inner_dijkstra,  text=" ⚡ Dataset 2: Dijkstra (Jarak Lintasan) ")

        # Isi masing-masing sub-tab dengan tabel data
        self.create_table_view(tab_inner_weighted,  self.df_weighted,
                               "Matriks Frekuensi Kedekatan Tokoh (Dataset WEIGHTED)")
        self.create_table_view(tab_inner_dijkstra,  self.df_dijkstra,
                               "Matriks Jarak Konversi Lintasan Terpendek (Dataset DIJKSTRA)")

    def create_table_view(self, parent_frame, df, title_text):
        """
        Membuat dan menampilkan tabel interaktif dari sebuah DataFrame pandas.

        Parameter:
            parent_frame (ttk.Frame) : Frame tkinter tempat tabel akan ditempatkan.
            df (pd.DataFrame)        : Data yang akan ditampilkan dalam tabel.
            title_text (str)         : Teks judul yang ditampilkan di atas tabel.

        KOMPONEN TABEL:
          - ttk.Treeview  : Widget tabel utama, mendukung scrollbar dua arah
          - ttk.Scrollbar : Scrollbar vertikal (kanan) dan horizontal (bawah)
          - Baris berganti warna (alternating row color) untuk keterbacaan

        ATURAN LEBAR KOLOM:
          - Kolom 'NAMA TOKOH' dan 'Faksi Jaringan Sosial': lebar 160 piksel
          - Kolom data (nama tokoh lain): lebar 95 piksel
        """
        # --- Frame pembungkus tabel ---
        frame = ttk.Frame(parent_frame, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        # --- Label judul di atas tabel ---
        lbl_info = tk.Label(frame, text=title_text,
                            font=('Segoe UI', 12, 'bold'), fg='#2B6CB0')
        lbl_info.pack(anchor='w', pady=(0, 10))

        if df is not None:
            columns = list(df.columns)  # Ambil nama semua kolom dari DataFrame

            # --- Buat widget Treeview sebagai tabel ---
            # show="headings": hanya tampilkan header kolom, sembunyikan kolom pohon default
            tree = ttk.Treeview(frame, columns=columns, show="headings", height=18)

            # --- Konfigurasi warna baris ganjil/genap (zebra striping) ---
            tree.tag_configure('oddrow',  background='#F7FAFC')   # Baris ganjil: biru sangat muda
            tree.tag_configure('evenrow', background='#FFFFFF')   # Baris genap: putih

            # --- Set header dan lebar setiap kolom ---
            for col in columns:
                tree.heading(col, text=col)
                # Kolom nama dan faksi lebih lebar; kolom data angka lebih sempit
                width_size = 160 if col in ['NAMA TOKOH', 'Faksi Jaringan Sosial'] else 95
                tree.column(col, width=width_size, anchor=tk.CENTER)

            # --- Isi tabel dengan data dari DataFrame ---
            for idx, row in df.iterrows():
                tag_type = 'evenrow' if idx % 2 == 0 else 'oddrow'
                row_string_values = [str(item) for item in row]  # Konversi semua nilai ke string
                tree.insert("", tk.END, values=row_string_values, tags=(tag_type,))

            # --- Tambahkan scrollbar vertikal dan horizontal ---
            scrollbar_v = ttk.Scrollbar(frame, orient="vertical",   command=tree.yview)
            scrollbar_h = ttk.Scrollbar(frame, orient="horizontal",  command=tree.xview)
            tree.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)

            # Tata letak: scrollbar kanan (vertikal) & bawah (horizontal)
            scrollbar_v.pack(side=tk.RIGHT,  fill=tk.Y)
            scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


# =============================================================================
# ENTRY POINT PROGRAM
# =============================================================================
if __name__ == "__main__":
    """
    Blok ini hanya dijalankan jika file ini dieksekusi langsung (bukan di-import).
    
    Alur eksekusi:
      1. tk.Tk()  → Buat jendela utama (root window) tkinter
      2. HarryPotterNetworkApp(root) → Buat instance aplikasi, ini memanggil __init__
                                       yang membangun seluruh GUI
      3. root.mainloop() → Masuk ke event loop tkinter:
                           Program terus berjalan dan menunggu input dari pengguna
                           (klik, pilih dropdown, dsb.) hingga jendela ditutup.
    """
    root = tk.Tk()                          # Inisialisasi jendela utama tkinter
    app = HarryPotterNetworkApp(root)       # Bangun seluruh aplikasi GUI
    root.mainloop()                         # Jalankan event loop (program aktif)
